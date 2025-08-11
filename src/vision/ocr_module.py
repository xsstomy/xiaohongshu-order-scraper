import cv2
import re
import numpy as np
from typing import List, Optional, Dict, Tuple
from PIL import Image
import pytesseract
from loguru import logger

from ..data.models import BoundingBox, ShopMetrics
from ..utils.config import config_manager


class OCRModule:
    def __init__(self):
        self.ocr_config = config_manager.get_ocr_config()
        self.engine = self.ocr_config.get('engine', 'tesseract')
        self.language = self.ocr_config.get('language', 'chi_sim')
        self.confidence_threshold = self.ocr_config.get('confidence_threshold', 0.8)
        self.config = self.ocr_config.get('config', '--psm 6')
        
        # 设置Tesseract数据路径 - 解决中文语言包找不到的问题
        self.tessdata_dir = self._setup_tessdata_environment()
        
        # 验证OCR环境
        self._verify_ocr_environment()

        # 预编译正则表达式 - 针对小红书优化
        self.number_patterns = {
            'sales_count': re.compile(r'(\d+(?:\.\d+)?)[万千k]?[+]?[人]?[付款销售量已售]|(\d+(?:\.\d+)?)[万千k]?\s*人付款'),
            'price': re.compile(r'[¥￥$](\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)[¥￥$]'),
            'follower_count': re.compile(r'(\d+(?:\.\d+)?)[万千k]?[+]?\s*[粉丝关注者]'),
            'like_count': re.compile(r'(\d+(?:\.\d+)?)[万千k]?[+]?\s*[获]?[赞点赞]'),
            'note_count': re.compile(r'(\d+(?:\.\d+)?)[万千k]?[+]?\s*[笔记作品内容]'),
            'comment_count': re.compile(r'(\d+(?:\.\d+)?)[万千k]?[+]?\s*[评论]'),
            'collect_count': re.compile(r'(\d+(?:\.\d+)?)[万千k]?[+]?\s*[收藏]'),
            'view_count': re.compile(r'(\d+(?:\.\d+)?)[万千k]?[+]?\s*[播放观看浏览]'),
            # 小红书专用模式
            'xiaohongshu_price': re.compile(r'[¥￥]\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*元'),
            'xiaohongshu_sales': re.compile(r'(\d+(?:\.\d+)?)[万千k]?\s*人付款|已售\s*(\d+(?:\.\d+)?)[万千k]?')
        }

    def extract_text(self, image: Image.Image, region: BoundingBox = None) -> str:
        """从图像中提取文本"""
        try:
            # 如果指定了区域，先裁剪图像
            if region:
                image = self._crop_image(image, region)

            # 预处理图像
            processed_image = self._preprocess_image(image)

            # 使用Tesseract进行OCR
            if self.engine == 'tesseract':
                # 构建完整的config参数
                full_config = self.config
                if self.tessdata_dir:
                    full_config += f' --tessdata-dir {self.tessdata_dir}'
                
                text = pytesseract.image_to_string(
                    processed_image,
                    lang=self.language,
                    config=full_config
                )
            else:
                logger.error(f"不支持的OCR引擎: {self.engine}")
                return ""

            # 清理提取的文本
            cleaned_text = self._clean_text(text)
            
            if cleaned_text:
                logger.debug(f"提取文本: {cleaned_text[:100]}...")
            
            return cleaned_text

        except Exception as e:
            logger.error(f"文本提取失败: {e}")
            return ""

    def extract_text_with_confidence(self, image: Image.Image, region: BoundingBox = None) -> List[Tuple[str, float]]:
        """提取文本并返回置信度"""
        try:
            if region:
                image = self._crop_image(image, region)

            processed_image = self._preprocess_image(image)

            if self.engine == 'tesseract':
                # 构建完整的config参数
                full_config = self.config
                if self.tessdata_dir:
                    full_config += f' --tessdata-dir {self.tessdata_dir}'
                
                # 获取详细的OCR结果
                data = pytesseract.image_to_data(
                    processed_image,
                    lang=self.language,
                    config=full_config,
                    output_type=pytesseract.Output.DICT
                )

                results = []
                for i, confidence in enumerate(data['conf']):
                    if int(confidence) > 0:
                        text = data['text'][i].strip()
                        if text:
                            results.append((text, float(confidence) / 100.0))

                # 按置信度过滤
                filtered_results = [
                    (text, conf) for text, conf in results 
                    if conf >= self.confidence_threshold
                ]

                return filtered_results
            else:
                text = self.extract_text(image, region)
                return [(text, 1.0)] if text else []

        except Exception as e:
            logger.error(f"带置信度的文本提取失败: {e}")
            return []

    def extract_numbers(self, image: Image.Image, region: BoundingBox = None) -> List[int]:
        """提取数字信息"""
        try:
            text = self.extract_text(image, region)
            if not text:
                return []

            # 提取所有数字
            numbers = re.findall(r'\d+(?:\.\d+)?', text)
            
            # 转换为整数，处理小数和单位
            result_numbers = []
            for num_str in numbers:
                try:
                    # 处理小数
                    if '.' in num_str:
                        num = float(num_str)
                    else:
                        num = int(num_str)
                    
                    result_numbers.append(int(num))
                except ValueError:
                    continue

            logger.debug(f"提取数字: {result_numbers}")
            return result_numbers

        except Exception as e:
            logger.error(f"数字提取失败: {e}")
            return []

    def extract_shop_metrics(self, screenshot: Image.Image) -> ShopMetrics:
        """提取店铺指标数据"""
        try:
            from datetime import datetime
            
            # 提取完整文本
            full_text = self.extract_text(screenshot)
            
            # 提取各项指标
            follower_count = self._extract_metric_value(full_text, 'follower_count')
            like_count = self._extract_metric_value(full_text, 'like_count')
            note_count = self._extract_metric_value(full_text, 'note_count')

            metrics = ShopMetrics(
                follower_count=follower_count,
                like_count=like_count,
                note_count=note_count,
                collection_time=datetime.now()
            )

            logger.info(f"提取店铺指标: 粉丝={follower_count}, 获赞={like_count}, 笔记={note_count}")
            return metrics

        except Exception as e:
            logger.error(f"店铺指标提取失败: {e}")
            from datetime import datetime
            return ShopMetrics(
                follower_count=0,
                like_count=0,
                note_count=0,
                collection_time=datetime.now()
            )

    def extract_product_info(self, image: Image.Image) -> Dict[str, any]:
        """提取商品信息"""
        try:
            text = self.extract_text(image)
            if not text:
                return {}

            # 提取商品名称（通常在顶部）
            lines = text.split('\n')
            product_name = ""
            for line in lines:
                line = line.strip()
                if line and len(line) > 3 and not re.match(r'^\d+', line):
                    product_name = line
                    break

            # 提取价格
            price = self._extract_metric_value(text, 'price')
            
            # 提取销量
            sales_count = self._extract_metric_value(text, 'sales_count')
            
            # 提取点赞数
            like_count = self._extract_metric_value(text, 'like_count')
            
            # 提取评论数
            comment_count = self._extract_metric_value(text, 'comment_count')

            result = {
                'product_name': product_name,
                'price': float(price) if price > 0 else 0.0,
                'sales_count': sales_count,
                'like_count': like_count,
                'comment_count': comment_count
            }

            logger.debug(f"提取商品信息: {result}")
            return result

        except Exception as e:
            logger.error(f"商品信息提取失败: {e}")
            return {}

    def extract_content_info(self, image: Image.Image) -> Dict[str, any]:
        """提取内容信息（笔记、视频）"""
        try:
            text = self.extract_text(image)
            if not text:
                return {}

            # 提取标题
            lines = text.split('\n')
            title = ""
            for line in lines:
                line = line.strip()
                if line and len(line) > 5 and not re.match(r'^\d+', line):
                    title = line
                    break

            # 提取各项指标
            like_count = self._extract_metric_value(text, 'like_count')
            comment_count = self._extract_metric_value(text, 'comment_count')
            collect_count = self._extract_metric_value(text, 'collect_count')
            view_count = self._extract_metric_value(text, 'view_count')

            # 判断内容类型
            content_type = "note"
            if any(keyword in text.lower() for keyword in ['播放', '视频', '时长', '秒']):
                content_type = "video"

            result = {
                'title': title,
                'content_type': content_type,
                'like_count': like_count,
                'comment_count': comment_count,
                'collect_count': collect_count,
                'view_count': view_count
            }

            logger.debug(f"提取内容信息: {result}")
            return result

        except Exception as e:
            logger.error(f"内容信息提取失败: {e}")
            return {}

    def _extract_metric_value(self, text: str, metric_type: str) -> int:
        """从文本中提取特定指标的数值"""
        try:
            pattern = self.number_patterns.get(metric_type)
            if not pattern:
                return 0

            matches = pattern.findall(text)
            if not matches:
                return 0

            # 取第一个匹配的数字
            value_str = matches[0]
            
            # 处理单位
            if '万' in text:
                multiplier = 10000
            elif '千' in text or 'k' in text.lower():
                multiplier = 1000
            else:
                multiplier = 1

            # 转换数值
            try:
                if '.' in value_str:
                    value = float(value_str) * multiplier
                else:
                    value = int(value_str) * multiplier
                return int(value)
            except ValueError:
                return 0

        except Exception as e:
            logger.error(f"指标值提取失败 ({metric_type}): {e}")
            return 0

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """预处理图像以提高OCR准确性"""
        try:
            # 转换为OpenCV格式
            cv_image = np.array(image)
            if len(cv_image.shape) == 3:
                cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGB2BGR)
            
            # 转换为灰度图
            if len(cv_image.shape) == 3:
                gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            else:
                gray = cv_image

            # 降噪
            denoised = cv2.fastNlMeansDenoising(gray)

            # 自适应阈值处理
            thresh = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )

            # 形态学操作去除小噪点
            kernel = np.ones((1, 1), np.uint8)
            processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

            # 转换回PIL格式
            pil_image = Image.fromarray(processed)
            
            return pil_image

        except Exception as e:
            logger.error(f"图像预处理失败: {e}")
            return image

    def _crop_image(self, image: Image.Image, region: BoundingBox) -> Image.Image:
        """裁剪图像区域"""
        try:
            left = region.x
            top = region.y
            right = left + region.width
            bottom = top + region.height
            
            # 确保裁剪范围在图像边界内
            width, height = image.size
            left = max(0, min(left, width))
            top = max(0, min(top, height))
            right = max(left, min(right, width))
            bottom = max(top, min(bottom, height))
            
            cropped = image.crop((left, top, right, bottom))
            return cropped

        except Exception as e:
            logger.error(f"图像裁剪失败: {e}")
            return image

    def _clean_text(self, text: str) -> str:
        """清理提取的文本"""
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 移除特殊字符（保留中文、英文、数字、常用标点）
        text = re.sub(r'[^\u4e00-\u9fff\w\s.,!?¥￥$%()+-]', '', text)
        
        return text

    def detect_captcha(self, image: Image.Image) -> bool:
        """检测是否存在验证码"""
        try:
            text = self.extract_text(image).lower()
            
            # 验证码关键词
            captcha_keywords = [
                '验证码', '滑动', '拼图', '点击', '验证', 
                'captcha', 'verify', 'slide', 'puzzle'
            ]
            
            for keyword in captcha_keywords:
                if keyword in text:
                    logger.warning(f"检测到验证码相关文本: {keyword}")
                    return True
                    
            return False

        except Exception as e:
            logger.error(f"验证码检测失败: {e}")
            return False

    def extract_element_text(self, image: Image.Image, bounding_boxes: List[BoundingBox]) -> List[str]:
        """提取多个元素区域的文本"""
        results = []
        
        for bbox in bounding_boxes:
            try:
                text = self.extract_text(image, bbox)
                results.append(text)
            except Exception as e:
                logger.error(f"提取元素文本失败: {e}")
                results.append("")
        
        return results

    def find_text_locations(self, image: Image.Image, target_text: str) -> List[BoundingBox]:
        """查找特定文本在图像中的位置"""
        try:
            processed_image = self._preprocess_image(image)
            
            # 构建完整的config参数
            full_config = self.config
            if self.tessdata_dir:
                full_config += f' --tessdata-dir {self.tessdata_dir}'
            
            # 获取详细的OCR结果
            data = pytesseract.image_to_data(
                processed_image,
                lang=self.language,
                config=full_config,
                output_type=pytesseract.Output.DICT
            )

            locations = []
            for i, text in enumerate(data['text']):
                if target_text.lower() in text.lower() and int(data['conf'][i]) > 50:
                    x = data['left'][i]
                    y = data['top'][i]
                    w = data['width'][i]
                    h = data['height'][i]
                    locations.append(BoundingBox(x, y, w, h))

            logger.debug(f"找到文本 '{target_text}' 的 {len(locations)} 个位置")
            return locations

        except Exception as e:
            logger.error(f"文本位置查找失败: {e}")
            return []

    def detect_product_boundaries(self, image: Image.Image) -> List[BoundingBox]:
        """检测商品列表中每个商品条目的边界"""
        try:
            import os
            
            # 转换为OpenCV格式进行边界检测
            cv_image = np.array(image)
            if len(cv_image.shape) == 3:
                cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGB2BGR)
            
            # 转换为灰度图
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY) if len(cv_image.shape) == 3 else cv_image
            
            # 使用自适应阈值
            thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            
            # 查找轮廓
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # 过滤和排序轮廓
            product_boundaries = []
            image_height, image_width = gray.shape
            min_area = image_width * image_height * 0.05  # 最小面积阈值（图像面积的5%）
            max_area = image_width * image_height * 0.8   # 最大面积阈值（图像面积的80%）
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if min_area < area < max_area:
                    x, y, w, h = cv2.boundingRect(contour)
                    # 确保宽高比合理（商品条目通常是横向的）
                    aspect_ratio = w / h if h > 0 else 0
                    if 1.5 < aspect_ratio < 8 and w > image_width * 0.6:  # 宽度至少是图像宽度的60%
                        product_boundaries.append(BoundingBox(x, y, w, h))
            
            # 按Y坐标排序（从上到下）
            product_boundaries.sort(key=lambda bbox: bbox.y)
            
            logger.debug(f"检测到 {len(product_boundaries)} 个商品边界")
            return product_boundaries
            
        except Exception as e:
            logger.error(f"商品边界检测失败: {e}")
            return []

    def extract_product_list(self, image: Image.Image, save_icons: bool = True) -> List['ProductData']:
        """从商品列表页面提取多个商品的信息"""
        try:
            from datetime import datetime
            import uuid
            import os
            
            # 检测商品边界
            product_boundaries = self.detect_product_boundaries(image)
            
            if not product_boundaries:
                logger.warning("未检测到商品边界，尝试使用固定分割")
                product_boundaries = self._create_fixed_product_boundaries(image)
            
            products = []
            
            for i, bbox in enumerate(product_boundaries):
                try:
                    # 裁剪单个商品区域
                    product_image = self._crop_image(image, bbox)
                    
                    # 提取商品信息
                    product_info = self.extract_single_product_from_list(product_image, bbox)
                    
                    if product_info:
                        # 生成产品ID
                        product_id = str(uuid.uuid4())[:8]
                        
                        # 保存商品图标
                        icon_path = None
                        if save_icons:
                            icon_path = self.extract_product_icon(product_image, product_id)
                        
                        # 创建ProductData对象
                        from ..data.models import ProductData
                        product_data = ProductData(
                            product_id=product_id,
                            product_name=product_info.get('product_name', ''),
                            price=product_info.get('price', 0.0),
                            sales_count=product_info.get('sales_count', 0),
                            like_count=product_info.get('like_count', 0),
                            comment_count=product_info.get('comment_count', 0),
                            image_url=None,
                            product_url=None,
                            collection_time=datetime.now(),
                            icon_path=icon_path,
                            position_in_list=i + 1
                        )
                        
                        products.append(product_data)
                        logger.debug(f"提取商品 {i+1}: {product_info.get('product_name', 'Unknown')[:20]}...")
                        
                except Exception as e:
                    logger.error(f"提取第 {i+1} 个商品失败: {e}")
                    continue
            
            logger.info(f"成功提取 {len(products)} 个商品信息")
            return products
            
        except Exception as e:
            logger.error(f"商品列表提取失败: {e}")
            return []

    def extract_single_product_from_list(self, product_image: Image.Image, bbox: BoundingBox) -> Dict[str, any]:
        """从单个商品图像中提取信息（针对列表布局优化）"""
        try:
            # 获取完整文本
            full_text = self.extract_text(product_image)
            if not full_text:
                return {}
            
            # 分析文本布局 - 根据小红书商品列表的典型布局
            lines = [line.strip() for line in full_text.split('\n') if line.strip()]
            
            # 提取商品名称（通常在前几行，不包含价格和销量信息）
            product_name = self._extract_product_name_from_lines(lines)
            
            # 提取价格（优先使用小红书专用模式）
            price = self._extract_xiaohongshu_price(full_text)
            
            # 提取销量（优先使用小红书专用模式）
            sales_count = self._extract_xiaohongshu_sales(full_text)
            
            # 提取其他指标
            like_count = self._extract_metric_value(full_text, 'like_count')
            comment_count = self._extract_metric_value(full_text, 'comment_count')
            
            result = {
                'product_name': product_name,
                'price': price,
                'sales_count': sales_count,
                'like_count': like_count,
                'comment_count': comment_count
            }
            
            logger.debug(f"单品信息: {result}")
            return result
            
        except Exception as e:
            logger.error(f"单个商品信息提取失败: {e}")
            return {}

    def extract_product_icon(self, product_image: Image.Image, product_id: str) -> Optional[str]:
        """提取并保存商品图标"""
        try:
            import os
            from pathlib import Path
            
            # 创建图标保存目录
            icons_dir = Path("data/product_icons")
            icons_dir.mkdir(parents=True, exist_ok=True)
            
            # 假设商品图标在左侧区域（通常占商品条目的左侧1/4）
            width, height = product_image.size
            icon_bbox = BoundingBox(0, 0, min(width // 4, height), height)
            
            # 裁剪图标区域
            icon_image = self._crop_image(product_image, icon_bbox)
            
            # 保存图标
            icon_filename = f"product_{product_id}.png"
            icon_path = icons_dir / icon_filename
            
            icon_image.save(str(icon_path), "PNG")
            
            logger.debug(f"保存商品图标: {icon_path}")
            return str(icon_path)
            
        except Exception as e:
            logger.error(f"商品图标提取失败: {e}")
            return None

    def _create_fixed_product_boundaries(self, image: Image.Image) -> List[BoundingBox]:
        """当自动检测失败时，创建固定的商品边界分割"""
        try:
            width, height = image.size
            
            # 假设每个商品条目高度约为屏幕高度的1/6到1/8
            estimated_item_height = height // 6
            boundaries = []
            
            y = 0
            while y < height - estimated_item_height:
                boundaries.append(BoundingBox(0, y, width, estimated_item_height))
                y += estimated_item_height
            
            # 处理最后一个区域
            if y < height:
                boundaries.append(BoundingBox(0, y, width, height - y))
            
            logger.debug(f"创建 {len(boundaries)} 个固定商品边界")
            return boundaries
            
        except Exception as e:
            logger.error(f"固定边界创建失败: {e}")
            return []

    def _extract_product_name_from_lines(self, lines: List[str]) -> str:
        """从文本行中智能提取商品名称"""
        try:
            for line in lines:
                # 跳过价格行
                if any(char in line for char in ['¥', '￥', '元']) and any(char.isdigit() for char in line):
                    continue
                
                # 跳过销量行
                if '人付款' in line or '已售' in line:
                    continue
                    
                # 跳过纯数字行
                if re.match(r'^\d+$', line):
                    continue
                    
                # 商品名称通常较长且包含中文
                if len(line) > 5 and any('\u4e00' <= char <= '\u9fff' for char in line):
                    return line
                    
            # 如果没找到合适的，返回第一个非空行
            return lines[0] if lines else ""
            
        except Exception as e:
            logger.error(f"商品名称提取失败: {e}")
            return ""

    def _extract_xiaohongshu_price(self, text: str) -> float:
        """提取小红书格式的价格"""
        try:
            # 使用专门的小红书价格模式
            pattern = self.number_patterns.get('xiaohongshu_price')
            if pattern:
                matches = pattern.findall(text)
                if matches:
                    # matches可能是元组列表，取第一个非空值
                    for match in matches:
                        if isinstance(match, tuple):
                            for value in match:
                                if value:
                                    return float(value)
                        else:
                            return float(match)
            
            # 回退到通用价格模式
            return float(self._extract_metric_value(text, 'price'))
            
        except Exception as e:
            logger.error(f"小红书价格提取失败: {e}")
            return 0.0

    def _extract_xiaohongshu_sales(self, text: str) -> int:
        """提取小红书格式的销量"""
        try:
            # 使用专门的小红书销量模式
            pattern = self.number_patterns.get('xiaohongshu_sales')
            if pattern:
                matches = pattern.findall(text)
                if matches:
                    for match in matches:
                        if isinstance(match, tuple):
                            for value in match:
                                if value:
                                    return self._convert_number_with_unit(value, text)
                        else:
                            return self._convert_number_with_unit(match, text)
            
            # 回退到通用销量模式
            return self._extract_metric_value(text, 'sales_count')
            
        except Exception as e:
            logger.error(f"小红书销量提取失败: {e}")
            return 0

    def _convert_number_with_unit(self, value_str: str, context: str) -> int:
        """转换带单位的数字"""
        try:
            # 处理单位
            multiplier = 1
            if '万' in context:
                multiplier = 10000
            elif '千' in context or 'k' in context.lower():
                multiplier = 1000
            
            # 转换数值
            if '.' in value_str:
                value = float(value_str) * multiplier
            else:
                value = int(value_str) * multiplier
                
            return int(value)
            
        except ValueError:
            return 0

    def _setup_tessdata_environment(self) -> str:
        """设置Tesseract数据路径环境变量"""
        import os
        from pathlib import Path
        
        # 优先使用项目内的tessdata目录
        project_tessdata = Path(__file__).parent.parent.parent / "data" / "tessdata"
        
        if project_tessdata.exists():
            tessdata_dir = str(project_tessdata.absolute())
            # 设置环境变量
            os.environ['TESSDATA_PREFIX'] = tessdata_dir
            logger.info(f"使用项目内tessdata目录: {tessdata_dir}")
            
            # 检查中文语言包
            chi_sim_file = project_tessdata / "chi_sim.traineddata"
            if chi_sim_file.exists():
                logger.info("✓ 项目内中文语言包可用")
            else:
                logger.warning("⚠ 项目内中文语言包不存在")
                
            return tessdata_dir
        
        # 回退到系统路径
        system_paths = [
            "/opt/homebrew/share/tessdata",
            "/usr/local/share/tessdata", 
            "/usr/share/tessdata"
        ]
        
        for path in system_paths:
            if Path(path).exists():
                tessdata_dir = path
                os.environ['TESSDATA_PREFIX'] = tessdata_dir
                logger.info(f"使用系统tessdata目录: {tessdata_dir}")
                return tessdata_dir
        
        logger.error("未找到任何有效的tessdata目录")
        return ""

    def _verify_ocr_environment(self):
        """验证OCR环境配置"""
        try:
            # 检查Tesseract版本
            version = pytesseract.get_tesseract_version()
            logger.debug(f"Tesseract版本: {version}")
            
            # 检查可用语言
            langs = pytesseract.get_languages(config='')
            logger.debug(f"可用语言包: {langs}")
            
            # 检查目标语言是否可用
            target_langs = self.language.split('+')
            missing_langs = [lang for lang in target_langs if lang not in langs]
            
            if missing_langs:
                logger.warning(f"缺少语言包: {missing_langs}")
                logger.info("将回退到英文模式")
                self.language = 'eng'
            else:
                logger.info(f"OCR语言配置验证成功: {self.language}")
                
            # 测试OCR基本功能
            self._test_basic_ocr()
            
        except Exception as e:
            logger.error(f"OCR环境验证失败: {e}")
            logger.info("将使用默认英文配置")
            self.language = 'eng'

    def _test_basic_ocr(self):
        """测试基本OCR功能"""
        try:
            # 创建简单测试图像
            test_image = Image.new('RGB', (100, 50), color='white')
            
            # 构建完整的config参数
            full_config = self.config
            if self.tessdata_dir:
                full_config += f' --tessdata-dir {self.tessdata_dir}'
            
            # 尝试OCR识别
            text = pytesseract.image_to_string(
                test_image, 
                lang=self.language, 
                config=full_config
            )
            
            logger.debug("OCR基本功能测试通过")
            
        except Exception as e:
            logger.warning(f"OCR基本功能测试失败: {e}")
            # 如果中文失败，尝试回退到英文
            if 'chi' in self.language:
                logger.info("回退到英文OCR模式")
                self.language = 'eng'