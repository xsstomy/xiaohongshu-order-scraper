"""
数据采集引擎 - 小红书数据采集系统的核心组件
"""
import time
import random
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum
from loguru import logger

from ..automation.appium_controller import AppiumController
from ..vision.vision_module import VisionModule
from ..vision.ocr_module import OCRModule
from ..data.models import (
    ShopData, ProductData, ContentData, ContentType, PageType,
    CollectionResult, BoundingBox
)
from ..utils.config import config_manager
from ..utils.error_handler import error_handler
from ..utils.exceptions import *
from ..utils.helpers import wait_random, format_number, generate_task_id


class CollectionState(Enum):
    """采集状态枚举"""
    IDLE = "idle"
    INITIALIZING = "initializing" 
    NAVIGATING = "navigating"
    COLLECTING_SHOP = "collecting_shop"
    COLLECTING_PRODUCTS = "collecting_products"
    COLLECTING_CONTENT = "collecting_content"
    PROCESSING_DATA = "processing_data"
    COMPLETED = "completed"
    ERROR = "error"


class DataCollectionEngine:
    """数据采集引擎主类"""
    
    def __init__(self):
        """初始化数据采集引擎"""
        self.controller: Optional[AppiumController] = None
        self.vision: VisionModule = VisionModule()
        self.ocr: OCRModule = OCRModule()
        
        # 获取配置
        self.collection_config = config_manager.get_collection_config()
        self.anti_detection_config = config_manager.get_anti_detection_config()
        
        # 状态管理
        self.current_state = CollectionState.IDLE
        self.task_id: Optional[str] = None
        self.start_time: Optional[datetime] = None
        
        # 采集结果
        self.current_shop_data: Optional[ShopData] = None
        self.collection_errors: List[str] = []
        
        logger.info("数据采集引擎初始化完成")

    def initialize_session(self) -> bool:
        """初始化采集会话"""
        try:
            self.current_state = CollectionState.INITIALIZING
            self.task_id = generate_task_id()
            self.start_time = datetime.now()
            
            logger.info(f"开始初始化采集会话: {self.task_id}")
            
            # 1. 创建Appium控制器
            self.controller = AppiumController()
            
            # 2. 连接设备
            if not self.controller.connect():
                raise AppiumConnectionError("无法连接到Android设备")
            
            logger.info("✅ 设备连接成功")
            
            # 3. 启动小红书应用
            if not self.controller.launch_app():
                raise AppiumConnectionError("无法启动小红书应用")
            
            logger.info("✅ 小红书应用启动成功")
            
            # 4. 等待应用完全加载
            self._wait_for_app_ready()
            
            logger.info("✅ 采集会话初始化完成")
            self.current_state = CollectionState.IDLE
            return True
            
        except Exception as e:
            self.current_state = CollectionState.ERROR
            self.collection_errors.append(f"会话初始化失败: {e}")
            logger.error(f"采集会话初始化失败: {e}")
            return False

    def collect_shop_data(self, shop_id: str) -> CollectionResult:
        """采集单个店铺的完整数据"""
        start_time = datetime.now()
        
        try:
            logger.info(f"开始采集店铺数据: {shop_id}")
            
            # 初始化会话
            if not self.initialize_session():
                return CollectionResult(
                    task_id=self.task_id,
                    success=False,
                    data=None,
                    error_message="会话初始化失败",
                    collection_time=datetime.now(),
                    duration_seconds=0
                )
            
            # 1. 导航到店铺页面
            if not self._navigate_to_shop(shop_id):
                raise NavigationError(f"无法导航到店铺: {shop_id}")
            
            # 2. 采集店铺基本信息
            shop_data = self._collect_shop_basic_info(shop_id)
            
            # 3. 采集商品数据
            shop_data.products = self._collect_products_data()
            
            # 4. 采集内容数据
            shop_data.contents = self._collect_content_data()
            
            # 5. 数据验证和处理
            self._validate_shop_data(shop_data)
            
            # 计算采集时长
            duration = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"✅ 店铺数据采集完成: {shop_id}")
            logger.info(f"📊 采集统计: 商品{len(shop_data.products)}个, 内容{len(shop_data.contents)}个")
            
            return CollectionResult(
                task_id=self.task_id,
                success=True,
                data=shop_data,
                error_message=None,
                collection_time=datetime.now(),
                duration_seconds=duration
            )
            
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            error_msg = f"店铺数据采集失败: {e}"
            self.collection_errors.append(error_msg)
            logger.error(error_msg)
            
            return CollectionResult(
                task_id=self.task_id,
                success=False,
                data=None,
                error_message=error_msg,
                collection_time=datetime.now(),
                duration_seconds=duration
            )
            
        finally:
            self._cleanup_session()

    def _navigate_to_shop(self, shop_id: str) -> bool:
        """导航到指定店铺页面"""
        try:
            self.current_state = CollectionState.NAVIGATING
            logger.info(f"导航到店铺: {shop_id}")
            
            # 使用Appium控制器的导航功能
            if not self.controller.navigate_to_shop(shop_id):
                raise NavigationError(f"导航到店铺失败: {shop_id}")
            
            # 验证是否到达店铺页面
            for attempt in range(3):
                wait_random(2, 4)
                
                screenshot = self.controller.take_screenshot()
                if screenshot:
                    page_type = self.vision.detect_page_type(screenshot)
                    if page_type == PageType.SHOP:
                        logger.info("✅ 成功到达店铺页面")
                        return True
                
                logger.warning(f"第{attempt+1}次页面验证失败，重试中...")
            
            raise NavigationError("无法确认到达店铺页面")
            
        except Exception as e:
            logger.error(f"导航到店铺失败: {e}")
            return False

    def _collect_shop_basic_info(self, shop_id: str) -> ShopData:
        """采集店铺基本信息"""
        try:
            self.current_state = CollectionState.COLLECTING_SHOP
            logger.info("开始采集店铺基本信息")
            
            # 截取店铺页面
            screenshot = self.controller.take_screenshot()
            if not screenshot:
                raise DataExtractionError("无法获取店铺页面截图")
            
            # 使用OCR提取店铺指标
            shop_metrics = self.ocr.extract_shop_metrics(screenshot)
            
            # 提取店铺名称（通常在页面顶部）
            shop_name = self._extract_shop_name(screenshot)
            
            # 提取店铺描述
            shop_description = self._extract_shop_description(screenshot)
            
            # 创建店铺数据对象
            shop_data = ShopData(
                shop_id=shop_id,
                shop_name=shop_name,
                follower_count=shop_metrics.follower_count,
                like_count=shop_metrics.like_count,
                note_count=shop_metrics.note_count,
                description=shop_description,
                avatar_url=None,  # TODO: 如果需要可以后续添加头像提取
                collection_time=datetime.now(),
                products=[],
                contents=[]
            )
            
            logger.info(f"✅ 店铺基本信息采集完成: {shop_name}")
            logger.info(f"📊 店铺数据: 粉丝{shop_metrics.follower_count}, 获赞{shop_metrics.like_count}, 笔记{shop_metrics.note_count}")
            
            return shop_data
            
        except Exception as e:
            raise DataExtractionError(f"店铺基本信息采集失败: {e}")

    def _collect_products_data(self) -> List[ProductData]:
        """采集商品数据"""
        try:
            self.current_state = CollectionState.COLLECTING_PRODUCTS
            logger.info("开始采集商品数据")
            
            products = []
            
            # 导航到商品列表页面
            if not self._navigate_to_products_page():
                logger.warning("无法导航到商品页面，跳过商品采集")
                return products
            
            # 采集商品数据（支持分页/滚动加载）
            max_attempts = self.collection_config.get('max_scroll_attempts', 10)
            
            for attempt in range(max_attempts):
                # 截取当前页面
                screenshot = self.controller.take_screenshot()
                if not screenshot:
                    logger.warning(f"第{attempt+1}次截图失败，跳过")
                    continue
                
                # 查找商品元素
                product_elements = self.vision.find_elements(screenshot, "product_item")
                logger.info(f"第{attempt+1}页找到{len(product_elements)}个商品元素")
                
                # 提取每个商品的信息
                page_products = self._extract_products_from_elements(screenshot, product_elements)
                products.extend(page_products)
                
                # 检查是否还有更多商品（尝试滚动）
                if not self._scroll_to_load_more_products():
                    logger.info("没有更多商品，结束采集")
                    break
                
                wait_random(2, 4)
            
            logger.info(f"✅ 商品数据采集完成，共采集{len(products)}个商品")
            return products
            
        except Exception as e:
            logger.error(f"商品数据采集失败: {e}")
            return []

    def _collect_content_data(self) -> List[ContentData]:
        """采集内容数据（笔记、视频）"""
        try:
            self.current_state = CollectionState.COLLECTING_CONTENT
            logger.info("开始采集内容数据")
            
            contents = []
            
            # 导航到内容列表页面  
            if not self._navigate_to_content_page():
                logger.warning("无法导航到内容页面，跳过内容采集")
                return contents
            
            # 采集内容数据
            max_attempts = self.collection_config.get('max_scroll_attempts', 10)
            
            for attempt in range(max_attempts):
                screenshot = self.controller.take_screenshot()
                if not screenshot:
                    continue
                
                # 查找内容元素
                content_elements = self.vision.find_elements(screenshot, "content_item")
                logger.info(f"第{attempt+1}页找到{len(content_elements)}个内容元素")
                
                # 提取内容信息
                page_contents = self._extract_content_from_elements(screenshot, content_elements)
                contents.extend(page_contents)
                
                # 尝试加载更多内容
                if not self._scroll_to_load_more_content():
                    logger.info("没有更多内容，结束采集")
                    break
                
                wait_random(2, 4)
            
            logger.info(f"✅ 内容数据采集完成，共采集{len(contents)}个内容")
            return contents
            
        except Exception as e:
            logger.error(f"内容数据采集失败: {e}")
            return []

    def _wait_for_app_ready(self):
        """等待应用完全准备就绪"""
        logger.info("等待应用完全加载...")
        
        for attempt in range(5):
            wait_random(3, 5)
            
            screenshot = self.controller.take_screenshot()
            if screenshot:
                # 检查页面是否完全加载
                if self.vision.verify_page_loaded(screenshot):
                    logger.info("✅ 应用已完全加载")
                    return
                    
                # 检查是否遇到验证码或异常页面
                if self.ocr.detect_captcha(screenshot):
                    raise CaptchaDetectedError("检测到验证码页面")
            
            logger.info(f"第{attempt+1}次加载检查，继续等待...")
        
        logger.warning("应用加载状态检查超时，继续执行")

    def _extract_shop_name(self, screenshot) -> str:
        """提取店铺名称"""
        # 使用OCR在页面顶部区域提取店铺名称
        # 简化实现：在页面上半部分查找文本
        try:
            width, height = screenshot.size
            top_region = BoundingBox(0, 0, width, height // 4)
            
            text = self.ocr.extract_text(screenshot, top_region)
            lines = text.split('\n')
            
            # 通常店铺名称在前几行，过滤掉过短的文本
            for line in lines:
                line = line.strip()
                if len(line) > 2 and not line.isdigit():
                    return line
            
            return "未知店铺"
            
        except Exception as e:
            logger.warning(f"店铺名称提取失败: {e}")
            return "未知店铺"

    def _extract_shop_description(self, screenshot) -> str:
        """提取店铺描述"""
        try:
            # 在页面中部查找描述文本
            width, height = screenshot.size
            middle_region = BoundingBox(0, height // 4, width, height // 2)
            
            text = self.ocr.extract_text(screenshot, middle_region)
            
            # 简单的描述提取逻辑
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            # 查找较长的描述性文本
            for line in lines:
                if len(line) > 10 and not line.isdigit():
                    return line
            
            return ""
            
        except Exception as e:
            logger.warning(f"店铺描述提取失败: {e}")
            return ""

    def _validate_shop_data(self, shop_data: ShopData):
        """验证店铺数据的完整性和合理性"""
        self.current_state = CollectionState.PROCESSING_DATA
        
        issues = []
        
        # 基本字段验证
        if not shop_data.shop_name or shop_data.shop_name == "未知店铺":
            issues.append("店铺名称缺失或无效")
        
        if shop_data.follower_count < 0:
            issues.append("粉丝数数据异常")
            
        if shop_data.like_count < 0:
            issues.append("获赞数数据异常")
        
        if len(shop_data.products) == 0 and len(shop_data.contents) == 0:
            issues.append("未采集到任何商品或内容数据")
        
        # 记录验证结果
        if issues:
            logger.warning(f"数据验证发现问题: {'; '.join(issues)}")
            self.collection_errors.extend(issues)
        else:
            logger.info("✅ 数据验证通过")

    def _cleanup_session(self):
        """清理采集会话资源"""
        try:
            if self.controller:
                self.controller.disconnect()
                self.controller = None
            
            self.current_state = CollectionState.COMPLETED
            logger.info("✅ 采集会话清理完成")
            
        except Exception as e:
            logger.error(f"清理会话时出错: {e}")

    def _navigate_to_products_page(self) -> bool:
        """导航到商品列表页面"""
        try:
            logger.info("尝试导航到商品页面")
            
            # 常见的商品页面入口按钮文本
            product_keywords = ["商品", "好物", "橱窗", "product"]
            
            screenshot = self.controller.take_screenshot()
            if not screenshot:
                return False
            
            # 查找商品相关的按钮或链接
            for keyword in product_keywords:
                locations = self.ocr.find_text_locations(screenshot, keyword)
                if locations:
                    # 点击第一个找到的商品入口
                    location = locations[0]
                    center_x = location.x + location.width // 2
                    center_y = location.y + location.height // 2
                    
                    # 模拟人类点击
                    self.controller.driver.tap([(center_x, center_y)])
                    wait_random(2, 4)
                    
                    # 验证是否成功进入商品页面
                    new_screenshot = self.controller.take_screenshot()
                    if new_screenshot:
                        page_type = self.vision.detect_page_type(new_screenshot)
                        if page_type == PageType.PRODUCT_LIST:
                            logger.info("✅ 成功进入商品页面")
                            return True
            
            # 如果找不到商品入口，尝试滑动查找
            logger.info("未找到商品入口，尝试滑动查找")
            for _ in range(3):
                self.controller.scroll_page("down")
                wait_random(1, 2)
                
                screenshot = self.controller.take_screenshot()
                if screenshot:
                    for keyword in product_keywords:
                        if keyword in self.ocr.extract_text(screenshot):
                            locations = self.ocr.find_text_locations(screenshot, keyword)
                            if locations:
                                location = locations[0]
                                center_x = location.x + location.width // 2
                                center_y = location.y + location.height // 2
                                self.controller.driver.tap([(center_x, center_y)])
                                wait_random(2, 4)
                                return True
            
            logger.warning("无法找到商品页面入口")
            return False
            
        except Exception as e:
            logger.error(f"导航到商品页面失败: {e}")
            return False

    def _navigate_to_content_page(self) -> bool:
        """导航到内容列表页面"""
        try:
            logger.info("尝试导航到内容页面")
            
            # 常见的内容页面入口
            content_keywords = ["笔记", "作品", "动态", "内容", "note"]
            
            screenshot = self.controller.take_screenshot()
            if not screenshot:
                return False
            
            # 查找内容相关按钮
            for keyword in content_keywords:
                locations = self.ocr.find_text_locations(screenshot, keyword)
                if locations:
                    location = locations[0]
                    center_x = location.x + location.width // 2
                    center_y = location.y + location.height // 2
                    
                    self.controller.driver.tap([(center_x, center_y)])
                    wait_random(2, 4)
                    
                    # 验证页面跳转
                    new_screenshot = self.controller.take_screenshot()
                    if new_screenshot:
                        page_type = self.vision.detect_page_type(new_screenshot)
                        if page_type == PageType.CONTENT_LIST:
                            logger.info("✅ 成功进入内容页面")
                            return True
            
            logger.warning("无法找到内容页面入口")
            return False
            
        except Exception as e:
            logger.error(f"导航到内容页面失败: {e}")
            return False

    def _extract_products_from_elements(self, screenshot, elements) -> List[ProductData]:
        """从页面元素中提取商品数据"""
        products = []
        
        try:
            for i, element in enumerate(elements):
                try:
                    # 裁剪商品区域
                    product_image = self.vision.crop_region(screenshot, element)
                    
                    # 提取商品信息
                    product_info = self.ocr.extract_product_info(product_image)
                    
                    if product_info and product_info.get('product_name'):
                        product = ProductData(
                            product_id=f"product_{i}_{int(time.time())}",
                            product_name=product_info['product_name'],
                            price=product_info.get('price', 0.0),
                            sales_count=product_info.get('sales_count', 0),
                            like_count=product_info.get('like_count', 0),
                            comment_count=product_info.get('comment_count', 0),
                            image_url=None,
                            product_url=None,
                            collection_time=datetime.now()
                        )
                        products.append(product)
                        
                        logger.debug(f"提取商品: {product.product_name}, 价格: {product.price}")
                
                except Exception as e:
                    logger.warning(f"提取第{i}个商品失败: {e}")
                    continue
            
            logger.info(f"从{len(elements)}个元素中成功提取{len(products)}个商品")
            return products
            
        except Exception as e:
            logger.error(f"商品数据提取失败: {e}")
            return []

    def _extract_content_from_elements(self, screenshot, elements) -> List[ContentData]:
        """从页面元素中提取内容数据"""
        contents = []
        
        try:
            for i, element in enumerate(elements):
                try:
                    # 裁剪内容区域
                    content_image = self.vision.crop_region(screenshot, element)
                    
                    # 提取内容信息
                    content_info = self.ocr.extract_content_info(content_image)
                    
                    if content_info and content_info.get('title'):
                        # 判断内容类型
                        content_type = ContentType.VIDEO if content_info.get('content_type') == 'video' else ContentType.NOTE
                        
                        content = ContentData(
                            content_id=f"content_{i}_{int(time.time())}",
                            title=content_info['title'],
                            content_type=content_type,
                            publish_time=None,  # TODO: 可以尝试从文本中解析时间
                            like_count=content_info.get('like_count', 0),
                            comment_count=content_info.get('comment_count', 0),
                            collect_count=content_info.get('collect_count', 0),
                            view_count=content_info.get('view_count', 0),
                            is_pinned=False,  # TODO: 可以根据视觉特征判断
                            linked_products=[],  # TODO: 如果需要可以后续添加
                            collection_time=datetime.now()
                        )
                        contents.append(content)
                        
                        logger.debug(f"提取内容: {content.title}, 类型: {content.content_type.value}")
                
                except Exception as e:
                    logger.warning(f"提取第{i}个内容失败: {e}")
                    continue
            
            logger.info(f"从{len(elements)}个元素中成功提取{len(contents)}个内容")
            return contents
            
        except Exception as e:
            logger.error(f"内容数据提取失败: {e}")
            return []

    def _scroll_to_load_more_products(self) -> bool:
        """滚动加载更多商品"""
        try:
            # 记录滚动前的页面状态
            before_screenshot = self.controller.take_screenshot()
            if not before_screenshot:
                return False
            
            before_elements = self.vision.find_elements(before_screenshot, "product_item")
            before_count = len(before_elements)
            
            # 执行滚动
            if not self.controller.scroll_page("down"):
                return False
            
            wait_random(2, 3)
            
            # 检查是否有新内容加载
            after_screenshot = self.controller.take_screenshot()
            if not after_screenshot:
                return False
            
            after_elements = self.vision.find_elements(after_screenshot, "product_item")
            after_count = len(after_elements)
            
            # 判断是否有新商品加载
            has_new_content = after_count > before_count
            
            logger.debug(f"滚动加载商品: 之前{before_count}个, 之后{after_count}个, 有新内容: {has_new_content}")
            return has_new_content
            
        except Exception as e:
            logger.error(f"滚动加载商品失败: {e}")
            return False

    def _scroll_to_load_more_content(self) -> bool:
        """滚动加载更多内容"""
        try:
            # 记录滚动前状态
            before_screenshot = self.controller.take_screenshot()
            if not before_screenshot:
                return False
            
            before_elements = self.vision.find_elements(before_screenshot, "content_item")
            before_count = len(before_elements)
            
            # 执行滚动
            if not self.controller.scroll_page("down"):
                return False
            
            wait_random(2, 3)
            
            # 检查新内容
            after_screenshot = self.controller.take_screenshot()
            if not after_screenshot:
                return False
            
            after_elements = self.vision.find_elements(after_screenshot, "content_item")
            after_count = len(after_elements)
            
            has_new_content = after_count > before_count
            
            logger.debug(f"滚动加载内容: 之前{before_count}个, 之后{after_count}个, 有新内容: {has_new_content}")
            return has_new_content
            
        except Exception as e:
            logger.error(f"滚动加载内容失败: {e}")
            return False