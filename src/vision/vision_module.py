import cv2
import numpy as np
from typing import List, Tuple, Optional
from PIL import Image
from loguru import logger

from ..data.models import PageType, BoundingBox
from ..utils.config import config_manager


class VisionModule:
    def __init__(self):
        self.vision_config = config_manager.get_vision_config()
        self.template_matching_threshold = self.vision_config.get('template_matching_threshold', 0.8)
        self.resize_factor = self.vision_config.get('resize_factor', 1.0)

        # 预定义的页面特征模板
        self.page_templates = {
            PageType.SHOP: [
                "关注", "粉丝", "获赞", "笔记", "商品", "店铺"
            ],
            PageType.PRODUCT_LIST: [
                "商品", "价格", "销量", "月销"
            ],
            PageType.CONTENT_LIST: [
                "笔记", "点赞", "收藏", "评论"
            ],
            PageType.LOGIN: [
                "登录", "注册", "手机号", "验证码", "密码"
            ],
            PageType.CAPTCHA: [
                "验证码", "滑动", "拼图", "点击"
            ]
        }

    def detect_page_type(self, screenshot: Image.Image) -> PageType:
        """识别当前页面类型"""
        try:
            # 转换为OpenCV格式
            cv_image = self._pil_to_cv2(screenshot)
            
            # 使用OCR提取文本内容
            from ..vision.ocr_module import OCRModule
            ocr = OCRModule()
            extracted_text = ocr.extract_text(screenshot)
            
            if not extracted_text:
                logger.warning("未能提取到文本内容")
                return PageType.UNKNOWN

            # 根据文本内容判断页面类型
            extracted_text = extracted_text.lower()
            
            # 统计各页面类型的匹配分数
            scores = {}
            for page_type, keywords in self.page_templates.items():
                score = 0
                for keyword in keywords:
                    if keyword.lower() in extracted_text:
                        score += 1
                scores[page_type] = score / len(keywords)

            # 找出得分最高的页面类型
            if scores:
                best_match = max(scores.items(), key=lambda x: x[1])
                if best_match[1] > 0.3:  # 阈值可调整
                    logger.info(f"识别页面类型: {best_match[0].value}, 置信度: {best_match[1]:.2f}")
                    return best_match[0]

            # 如果基于文本的识别失败，尝试视觉特征识别
            return self._detect_by_visual_features(cv_image)

        except Exception as e:
            logger.error(f"页面类型识别失败: {e}")
            return PageType.UNKNOWN

    def _detect_by_visual_features(self, cv_image: np.ndarray) -> PageType:
        """基于视觉特征识别页面类型"""
        try:
            height, width = cv_image.shape[:2]
            
            # 检测是否有顶部导航栏（可能是主页面）
            top_region = cv_image[0:int(height*0.1), :]
            if self._has_navigation_elements(top_region):
                # 进一步区分是店铺页还是商品页
                if self._detect_shop_elements(cv_image):
                    return PageType.SHOP
                elif self._detect_product_elements(cv_image):
                    return PageType.PRODUCT_LIST

            # 检测登录相关元素
            if self._detect_login_elements(cv_image):
                return PageType.LOGIN

            # 检测验证码
            if self._detect_captcha_elements(cv_image):
                return PageType.CAPTCHA

            return PageType.UNKNOWN

        except Exception as e:
            logger.error(f"视觉特征识别失败: {e}")
            return PageType.UNKNOWN

    def _has_navigation_elements(self, image_region: np.ndarray) -> bool:
        """检测是否有导航元素"""
        # 简单的边缘检测来识别导航栏
        edges = cv2.Canny(image_region, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=50, minLineLength=100, maxLineGap=10)
        return lines is not None and len(lines) > 3

    def _detect_shop_elements(self, cv_image: np.ndarray) -> bool:
        """检测店铺页面特征"""
        # 检测是否有圆形头像（店铺头像通常是圆形）
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 50, param1=200, param2=30, minRadius=20, maxRadius=100)
        return circles is not None

    def _detect_product_elements(self, cv_image: np.ndarray) -> bool:
        """检测商品列表特征"""
        # 检测网格布局（商品通常以网格形式展示）
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # 检测水平和垂直线条
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1))
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 25))
        
        horizontal_lines = cv2.morphologyEx(edges, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
        vertical_lines = cv2.morphologyEx(edges, cv2.MORPH_OPEN, vertical_kernel, iterations=2)
        
        return np.sum(horizontal_lines) > 10000 and np.sum(vertical_lines) > 10000

    def _detect_login_elements(self, cv_image: np.ndarray) -> bool:
        """检测登录页面特征"""
        # 检测输入框（通常有矩形边框）
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 统计矩形轮廓数量
        rect_count = 0
        for contour in contours:
            # 近似轮廓
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            if len(approx) == 4:  # 矩形有4个顶点
                rect_count += 1
        
        return rect_count >= 2  # 至少有两个输入框

    def _detect_captcha_elements(self, cv_image: np.ndarray) -> bool:
        """检测验证码特征"""
        # 检测是否有拼图验证码的特征
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # 使用模板匹配检测拼图块
        # 这里简化处理，实际可以准备拼图块的模板
        edges = cv2.Canny(gray, 100, 200)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 寻找特殊形状（拼图块通常有不规则边缘）
        for contour in contours:
            area = cv2.contourArea(contour)
            if 1000 < area < 10000:  # 中等大小的区域
                # 检查轮廓复杂度
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    complexity = area / (perimeter ** 2)
                    if 0.01 < complexity < 0.1:  # 复杂的不规则形状
                        return True
        
        return False

    def find_elements(self, screenshot: Image.Image, element_type: str) -> List[BoundingBox]:
        """查找页面元素位置"""
        try:
            cv_image = self._pil_to_cv2(screenshot)
            elements = []

            if element_type == "button":
                elements = self._find_buttons(cv_image)
            elif element_type == "text_input":
                elements = self._find_text_inputs(cv_image)
            elif element_type == "product_item":
                elements = self._find_product_items(cv_image)
            elif element_type == "content_item":
                elements = self._find_content_items(cv_image)
            else:
                logger.warning(f"不支持的元素类型: {element_type}")

            logger.info(f"找到 {len(elements)} 个 {element_type} 元素")
            return elements

        except Exception as e:
            logger.error(f"查找元素失败: {e}")
            return []

    def _find_buttons(self, cv_image: np.ndarray) -> List[BoundingBox]:
        """查找按钮元素"""
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # 使用形态学操作检测矩形按钮
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        
        # 边缘检测
        edges = cv2.Canny(morph, 50, 150)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        buttons = []
        for contour in contours:
            # 获取边界矩形
            x, y, w, h = cv2.boundingRect(contour)
            
            # 过滤条件：合适的宽高比和面积
            area = w * h
            aspect_ratio = w / h if h > 0 else 0
            
            if (1000 < area < 50000 and 
                1.5 < aspect_ratio < 8 and 
                h > 20 and w > 50):
                buttons.append(BoundingBox(x, y, w, h))
        
        return buttons

    def _find_text_inputs(self, cv_image: np.ndarray) -> List[BoundingBox]:
        """查找文本输入框"""
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # 检测水平线条（输入框通常有下划线或边框）
        edges = cv2.Canny(gray, 50, 150)
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
        horizontal_lines = cv2.morphologyEx(edges, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
        
        # 查找轮廓
        contours, _ = cv2.findContours(horizontal_lines, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        inputs = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # 文本输入框通常较宽但不太高
            if w > 100 and h < 80 and w / h > 3:
                # 扩展边界框以包含整个输入区域
                inputs.append(BoundingBox(x, max(0, y-20), w, h+40))
        
        return inputs

    def _find_product_items(self, cv_image: np.ndarray) -> List[BoundingBox]:
        """查找商品项目"""
        # 使用轮廓检测找到商品卡片
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # 高斯模糊减少噪声
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # 自适应阈值
        thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        
        # 查找轮廓
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        products = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            area = w * h
            aspect_ratio = w / h if h > 0 else 0
            
            # 商品卡片通常是正方形或竖直矩形
            if (5000 < area < 100000 and 
                0.5 < aspect_ratio < 2 and 
                w > 50 and h > 50):
                products.append(BoundingBox(x, y, w, h))
        
        return products

    def _find_content_items(self, cv_image: np.ndarray) -> List[BoundingBox]:
        """查找内容项目（笔记、视频等）"""
        # 类似商品项目，但可能有不同的长宽比
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # 边缘检测
        edges = cv2.Canny(gray, 30, 100)
        
        # 轮廓查找
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        contents = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            area = w * h
            
            # 内容项目通常较大
            if (10000 < area < 200000 and 
                w > 100 and h > 100):
                contents.append(BoundingBox(x, y, w, h))
        
        return contents

    def verify_page_loaded(self, screenshot: Image.Image) -> bool:
        """验证页面是否完全加载"""
        try:
            cv_image = self._pil_to_cv2(screenshot)
            
            # 检查是否有加载动画或空白区域
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # 计算图像的方差，低方差可能表示页面未完全加载
            variance = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # 检查是否有足够的内容
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges) / (edges.shape[0] * edges.shape[1])
            
            # 页面加载完成的判断标准
            is_loaded = variance > 100 and edge_density > 0.01
            
            logger.debug(f"页面加载检查: 方差={variance:.2f}, 边缘密度={edge_density:.4f}, 已加载={is_loaded}")
            return is_loaded

        except Exception as e:
            logger.error(f"页面加载验证失败: {e}")
            return True  # 默认认为已加载

    def find_template_in_image(self, screenshot: Image.Image, template_path: str, threshold: float = None) -> List[BoundingBox]:
        """在图像中查找模板匹配"""
        try:
            if threshold is None:
                threshold = self.template_matching_threshold

            # 加载模板图像
            template = cv2.imread(template_path)
            if template is None:
                logger.error(f"无法加载模板图像: {template_path}")
                return []

            # 转换为灰度图
            cv_image = self._pil_to_cv2(screenshot)
            gray_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)

            # 模板匹配
            result = cv2.matchTemplate(gray_image, gray_template, cv2.TM_CCOEFF_NORMED)
            
            # 查找匹配位置
            locations = np.where(result >= threshold)
            matches = []
            
            template_h, template_w = gray_template.shape[:2]
            
            for pt in zip(*locations[::-1]):
                matches.append(BoundingBox(pt[0], pt[1], template_w, template_h))
            
            logger.info(f"找到 {len(matches)} 个模板匹配")
            return matches

        except Exception as e:
            logger.error(f"模板匹配失败: {e}")
            return []

    def _pil_to_cv2(self, pil_image: Image.Image) -> np.ndarray:
        """将PIL图像转换为OpenCV格式"""
        # 确保图像是RGB格式
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        
        # 转换为numpy数组并调整颜色通道顺序（RGB -> BGR）
        cv_image = np.array(pil_image)
        cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGB2BGR)
        
        return cv_image

    def crop_region(self, screenshot: Image.Image, bounding_box: BoundingBox) -> Image.Image:
        """裁剪图像区域"""
        try:
            left = bounding_box.x
            top = bounding_box.y
            right = left + bounding_box.width
            bottom = top + bounding_box.height
            
            # 确保裁剪范围在图像边界内
            width, height = screenshot.size
            left = max(0, min(left, width))
            top = max(0, min(top, height))
            right = max(0, min(right, width))
            bottom = max(0, min(bottom, height))
            
            cropped = screenshot.crop((left, top, right, bottom))
            return cropped

        except Exception as e:
            logger.error(f"图像裁剪失败: {e}")
            return screenshot