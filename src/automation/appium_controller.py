import time
import random
from typing import Optional, Tuple, List
from PIL import Image
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from loguru import logger

from ..data.models import DeviceConfig, BoundingBox
from ..utils.config import config_manager


class AppiumController:
    def __init__(self, device_config: DeviceConfig = None):
        self.device_config = device_config or config_manager.get_device_config()
        self.appium_config = config_manager.get_appium_config()
        self.anti_detection_config = config_manager.get_anti_detection_config()
        
        self.driver: Optional[webdriver.Remote] = None
        self.is_connected = False
        
        # 坐标缓存机制
        self._coordinate_cache = {}
        self._cache_timestamp = {}
        self._cache_timeout = 300  # 缓存5分钟过期

    def _get_capabilities(self) -> dict:
        capabilities = {
            'platformName': self.device_config.platform,
            'deviceName': self.device_config.device_name,
            'appPackage': self.device_config.app_package,
            'appActivity': self.device_config.app_activity,
            'automationName': self.device_config.automation_name,
            'noReset': self.device_config.no_reset,
            'fullReset': self.device_config.full_reset,
            'newCommandTimeout': self.appium_config['command_timeout'],
            'unicodeKeyboard': True,
            'resetKeyboard': True
        }
        return capabilities

    def connect(self) -> bool:
        try:
            capabilities = self._get_capabilities()
            self.driver = webdriver.Remote(
                self.appium_config['server_url'],
                capabilities
            )
            self.driver.implicitly_wait(self.appium_config['implicit_wait'])
            self.is_connected = True
            logger.info("成功连接到Appium服务器")
            return True
        except Exception as e:
            logger.error(f"连接Appium服务器失败: {e}")
            self.is_connected = False
            return False

    def disconnect(self):
        if self.driver:
            try:
                self.driver.quit()
                logger.info("已断开Appium连接")
            except Exception as e:
                logger.error(f"断开连接时出错: {e}")
            finally:
                self.driver = None
                self.is_connected = False
    
    def reconnect_if_needed(self) -> bool:
        """检查会话状态，如果需要则自动重连
        
        Returns:
            bool: 重连是否成功
        """
        try:
            # 如果当前会话是健康的，直接返回成功
            if self.is_session_alive():
                logger.debug("✅ 会话健康，无需重连")
                return True
            
            logger.info("🔄 检测到会话失效，尝试自动重连...")
            
            # 清理当前状态
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass  # 忽略清理过程中的错误
                finally:
                    self.driver = None
                    self.is_connected = False
            
            # 尝试重新建立连接
            max_retries = 3
            for attempt in range(max_retries):
                logger.info(f"🔄 重连尝试 {attempt + 1}/{max_retries}...")
                
                if self.connect():
                    # 验证重连后的会话健康状态
                    if self.is_session_alive():
                        logger.info("✅ 会话重连成功")
                        return True
                    else:
                        logger.warning("⚠️ 重连成功但会话不健康")
                
                # 如果不是最后一次尝试，等待一下再重试
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # 指数退避：2, 4, 8秒
                    logger.info(f"⏳ 等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
            
            logger.error("❌ 所有重连尝试都失败了")
            return False
            
        except Exception as e:
            logger.error(f"❌ 自动重连过程异常: {e}")
            return False

    def set_existing_driver(self, driver):
        """使用现有的 Appium driver
        
        Args:
            driver: 已经建立连接的 Appium webdriver 实例
        """
        self.driver = driver
        self.is_connected = True if driver else False
        if driver:
            logger.info("✅ AppiumController 已复用现有 driver 连接")
        else:
            logger.warning("⚠️ AppiumController 设置了空的 driver")

    def launch_app(self) -> bool:
        if not self.is_connected:
            if not self.connect():
                return False
        
        try:
            self.driver.activate_app(self.device_config.app_package)
            self._random_delay()
            logger.info("小红书应用启动成功")
            return True
        except Exception as e:
            logger.error(f"启动应用失败: {e}")
            return False

    def login(self, username: str, password: str) -> bool:
        try:
            # 查找登录相关元素
            login_elements = self._find_login_elements()
            if not login_elements:
                logger.warning("未找到登录界面元素")
                return False

            # 输入用户名
            username_field = login_elements.get('username')
            if username_field:
                username_field.clear()
                self._human_type(username_field, username)
                self._random_delay(1, 2)

            # 输入密码
            password_field = login_elements.get('password')
            if password_field:
                password_field.clear()
                self._human_type(password_field, password)
                self._random_delay(1, 2)

            # 点击登录按钮
            login_button = login_elements.get('login_button')
            if login_button:
                self._human_click(login_button)
                self._random_delay(3, 5)

            # 验证登录结果
            if self._is_login_successful():
                logger.info("登录成功")
                return True
            else:
                logger.warning("登录可能失败或需要验证")
                return False

        except Exception as e:
            logger.error(f"登录过程中出错: {e}")
            return False

    def _find_login_elements(self) -> dict:
        elements = {}
        
        # 常见的登录元素选择器
        username_selectors = [
            "//android.widget.EditText[@content-desc='用户名' or @text='用户名' or @hint='用户名']",
            "//android.widget.EditText[contains(@text, '手机') or contains(@hint, '手机')]",
            "//android.widget.EditText[1]"
        ]
        
        password_selectors = [
            "//android.widget.EditText[@content-desc='密码' or @text='密码' or @hint='密码']",
            "//android.widget.EditText[@password='true']",
            "//android.widget.EditText[2]"
        ]
        
        login_button_selectors = [
            "//android.widget.Button[contains(@text, '登录') or contains(@content-desc, '登录')]",
            "//android.view.View[contains(@text, '登录')]"
        ]

        # 查找用户名输入框
        for selector in username_selectors:
            try:
                element = self.driver.find_element(AppiumBy.XPATH, selector)
                elements['username'] = element
                break
            except NoSuchElementException:
                continue

        # 查找密码输入框
        for selector in password_selectors:
            try:
                element = self.driver.find_element(AppiumBy.XPATH, selector)
                elements['password'] = element
                break
            except NoSuchElementException:
                continue

        # 查找登录按钮
        for selector in login_button_selectors:
            try:
                element = self.driver.find_element(AppiumBy.XPATH, selector)
                elements['login_button'] = element
                break
            except NoSuchElementException:
                continue

        return elements

    def _is_login_successful(self) -> bool:
        # 检查是否进入主界面
        success_indicators = [
            "//android.widget.TextView[contains(@text, '首页')]",
            "//android.widget.TextView[contains(@text, '发现')]",
            "//android.widget.TextView[contains(@text, '我')]",
        ]
        
        for indicator in success_indicators:
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((AppiumBy.XPATH, indicator))
                )
                return True
            except TimeoutException:
                continue
        
        return False

    def navigate_to_shop(self, shop_id: str) -> bool:
        try:
            # 搜索店铺的实现逻辑
            # 1. 点击搜索框
            search_selectors = [
                "//android.widget.EditText[contains(@hint, '搜索')]",
                "//android.view.View[contains(@content-desc, '搜索')]",
                "//*[contains(@text, '搜索')]"
            ]
            
            search_element = None
            for selector in search_selectors:
                try:
                    search_element = self.driver.find_element(AppiumBy.XPATH, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not search_element:
                logger.error("未找到搜索框")
                return False

            self._human_click(search_element)
            self._random_delay(1, 2)

            # 2. 输入店铺ID或名称
            self._human_type(search_element, shop_id)
            self._random_delay(1, 2)

            # 3. 点击搜索或回车
            self.driver.press_keycode(66)  # Enter键
            self._random_delay(3, 5)

            # 4. 点击店铺结果
            shop_result_selectors = [
                f"//android.view.View[contains(@text, '{shop_id}')]",
                "//android.view.View[contains(@content-desc, '店铺')]",
                "(//android.view.View[contains(@clickable, 'true')])[1]"
            ]
            
            for selector in shop_result_selectors:
                try:
                    shop_element = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((AppiumBy.XPATH, selector))
                    )
                    self._human_click(shop_element)
                    self._random_delay(3, 5)
                    logger.info(f"成功导航到店铺: {shop_id}")
                    return True
                except TimeoutException:
                    continue

            logger.warning(f"未找到店铺: {shop_id}")
            return False

        except Exception as e:
            logger.error(f"导航到店铺失败: {e}")
            return False

    def scroll_page(self, direction: str = "down", distance: int = None) -> bool:
        if not self.driver:
            return False

        try:
            size = self.driver.get_window_size()
            width = size['width']
            height = size['height']

            # 计算滑动起点和终点
            if direction.lower() == "down":
                start_x = width // 2
                start_y = int(height * 0.8)
                end_x = start_x
                end_y = int(height * 0.2)
            elif direction.lower() == "up":
                start_x = width // 2
                start_y = int(height * 0.2)
                end_x = start_x
                end_y = int(height * 0.8)
            elif direction.lower() == "left":
                start_x = int(width * 0.8)
                start_y = height // 2
                end_x = int(width * 0.2)
                end_y = start_y
            elif direction.lower() == "right":
                start_x = int(width * 0.2)
                start_y = height // 2
                end_x = int(width * 0.8)
                end_y = start_y
            else:
                logger.error(f"不支持的滑动方向: {direction}")
                return False

            # 添加随机变化
            if self.anti_detection_config.get('random_scroll', True):
                variation = self.anti_detection_config.get('swipe_variation', 0.2)
                start_x += random.randint(-int(width * variation), int(width * variation))
                end_x += random.randint(-int(width * variation), int(width * variation))

            # 执行滑动
            duration = random.randint(800, 1500)  # 随机滑动时长
            self.driver.swipe(start_x, start_y, end_x, end_y, duration)
            
            # 随机延迟
            self._random_delay(0.5, 2)
            
            return True

        except Exception as e:
            logger.error(f"页面滑动失败: {e}")
            return False

    def take_screenshot(self) -> Optional[Image.Image]:
        """使用ADB直接截图，避免Appium会话问题"""
        try:
            from PIL import Image
            import subprocess
            import tempfile
            import os
            from ..utils.config import config_manager
            
            # 使用临时文件存储截图
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                temp_path = tmp_file.name
            
            try:
                # 执行ADB截图命令
                adb_paths = [
                    "/Users/xiashishi/Library/Android/sdk/platform-tools/adb",
                    "/opt/homebrew/bin/adb", 
                    "adb"  # 系统PATH中的adb
                ]
                
                adb_cmd = None
                for adb_path in adb_paths:
                    try:
                        # 测试adb路径是否可用
                        test_result = subprocess.run(
                            f"{adb_path} --version", 
                            shell=True, 
                            capture_output=True, 
                            text=True,
                            timeout=5
                        )
                        if test_result.returncode == 0:
                            # 从配置获取设备ID
                            device_udid = config_manager.config.get('device', {}).get('udid', '')
                            if device_udid:
                                adb_cmd = f"{adb_path} -s {device_udid} exec-out screencap -p > {temp_path}"
                            else:
                                adb_cmd = f"{adb_path} exec-out screencap -p > {temp_path}"
                            break
                    except:
                        continue
                
                if not adb_cmd:
                    logger.error("找不到可用的ADB命令")
                    return None
                
                result = subprocess.run(
                    adb_cmd, 
                    shell=True, 
                    capture_output=True, 
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0 and os.path.exists(temp_path) and os.path.getsize(temp_path) > 1000:
                    # 将文件转换为PIL Image
                    image = Image.open(temp_path)
                    # 创建副本，这样可以安全删除临时文件
                    image_copy = image.copy()
                    image.close()
                    
                    logger.debug("✅ ADB截图成功")
                    return image_copy
                else:
                    logger.error(f"ADB截图命令失败: {result.stderr}")
                    return None
                    
            finally:
                # 清理临时文件
                try:
                    if os.path.exists(temp_path):
                        os.unlink(temp_path)
                except:
                    pass
                    
        except Exception as e:
            logger.error(f"ADB截图失败: {e}")
            return None

    def click_element(self, element_selector: str, by_type: str = "xpath") -> bool:
        try:
            if by_type.lower() == "xpath":
                element = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((AppiumBy.XPATH, element_selector))
                )
            elif by_type.lower() == "id":
                element = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((AppiumBy.ID, element_selector))
                )
            else:
                logger.error(f"不支持的定位方式: {by_type}")
                return False

            self._human_click(element)
            return True

        except TimeoutException:
            logger.error(f"元素未找到或不可点击: {element_selector}")
            return False
        except Exception as e:
            logger.error(f"点击元素失败: {e}")
            return False

    def _human_click(self, element):
        """模拟人类点击行为"""
        if self.anti_detection_config.get('human_behavior', True):
            # 获取元素位置和大小
            location = element.location
            size = element.size
            
            # 在元素范围内随机选择点击位置
            click_variation = self.anti_detection_config.get('click_variation', 5)
            x = location['x'] + size['width'] // 2 + random.randint(-click_variation, click_variation)
            y = location['y'] + size['height'] // 2 + random.randint(-click_variation, click_variation)
            
            # 执行点击
            self.driver.tap([(x, y)])
        else:
            element.click()

    def _human_type(self, element, text: str):
        """模拟人类输入行为"""
        if self.anti_detection_config.get('human_behavior', True):
            # 逐字符输入，添加随机延迟
            for char in text:
                element.send_keys(char)
                time.sleep(random.uniform(0.05, 0.15))
        else:
            element.send_keys(text)

    def _random_delay(self, min_seconds: float = None, max_seconds: float = None):
        """随机延迟"""
        if min_seconds is None or max_seconds is None:
            delay_range = config_manager.get_collection_config().get('delay_range', [2, 8])
            min_seconds, max_seconds = delay_range

        if self.anti_detection_config.get('random_pause', True):
            delay = random.uniform(min_seconds, max_seconds)
            time.sleep(delay)

    def get_page_source(self) -> str:
        """获取页面源码"""
        if not self.driver:
            return ""
        
        try:
            return self.driver.page_source
        except Exception as e:
            logger.error(f"获取页面源码失败: {e}")
            return ""

    def is_element_present(self, element_selector: str, by_type: str = "xpath") -> bool:
        """检查元素是否存在"""
        try:
            if by_type.lower() == "xpath":
                self.driver.find_element(AppiumBy.XPATH, element_selector)
            elif by_type.lower() == "id":
                self.driver.find_element(AppiumBy.ID, element_selector)
            else:
                return False
            return True
        except NoSuchElementException:
            return False
        except Exception as e:
            logger.error(f"检查元素存在性时出错: {e}")
            return False

    def find_element_by_text(self, text: str, timeout: int = 10) -> Optional:
        """通过文本内容查找元素 (UiSelector方式，带超时保护)"""
        if not self.driver:
            logger.error("Appium driver 未初始化")
            return None
            
        try:
            logger.info(f"🔍 开始查找文本元素: '{text}' (超时{timeout}秒)")
            
            # 检查UiAutomator2服务健康状态
            if not self._check_uiautomator_health(quick_check=True, timeout=2.0):
                logger.warning("⚠️ UiAutomator2服务异常，尝试恢复...")
                if not self._recover_uiautomator_service():
                    logger.error("❌ UiAutomator2服务恢复失败")
                    return None
            
            # 使用线程化的元素查找，避免卡死
            return self._find_element_with_timeout_protection(text, timeout)
                
        except Exception as e:
            logger.error(f"❌ 查找文本元素失败: {e}")
            return None

    def click_element_by_text(self, text: str, timeout: int = 10) -> bool:
        """通过文本内容点击元素"""
        try:
            element = self.find_element_by_text(text, timeout)
            if element:
                # 添加人类行为模拟
                self._random_delay(0.5, 1.5)
                self._human_click(element)
                logger.info(f"✅ 点击文本元素成功: {text}")
                return True
            else:
                logger.warning(f"⚠️ 未找到可点击的文本元素: {text}")
                return False
        except Exception as e:
            logger.error(f"❌ 点击文本元素失败: {e}")
            return False

    def find_element_by_xpath(self, xpath: str, timeout: int = 10) -> Optional:
        """通过XPath查找元素（带超时保护）"""
        if not self.driver:
            logger.error("Appium driver 未初始化")
            return None
            
        try:
            # 检查UiAutomator2服务健康状态
            if not self._check_uiautomator_health(quick_check=True, timeout=2.0):
                logger.warning("⚠️ UiAutomator2服务异常，尝试恢复...")
                if not self._recover_uiautomator_service():
                    logger.error("❌ UiAutomator2服务恢复失败")
                    return None
            
            # 使用线程化的XPath查找
            return self._find_element_by_xpath_with_timeout(xpath, timeout)
            
        except Exception as e:
            logger.error(f"❌ 查找XPath元素失败: {e}")
            return None

    def click_element_by_xpath(self, xpath: str, timeout: int = 10) -> bool:
        """通过XPath点击元素"""
        try:
            element = self.find_element_by_xpath(xpath, timeout)
            if element:
                # 添加人类行为模拟
                self._random_delay(0.5, 1.5)
                self._human_click(element)
                logger.info(f"✅ 点击XPath元素成功")
                return True
            else:
                logger.warning(f"⚠️ 未找到可点击的XPath元素")
                return False
        except Exception as e:
            logger.error(f"❌ 点击XPath元素失败: {e}")
            return False

    def tap_coordinate(self, x: int, y: int, timeout: float = 10.0, retry_count: int = 2, progressive_retry: bool = True) -> bool:
        """使用 Appium 进行坐标点击（增强版本，支持超时和渐进式重试）
        
        Args:
            x: X坐标
            y: Y坐标
            timeout: 操作超时时间（秒）
            retry_count: 失败重试次数
            progressive_retry: 是否使用渐进式重试策略
            
        Returns:
            bool: 点击是否成功
        """
        if not self.driver:
            logger.error("Appium driver 未初始化")
            return False
            
        for attempt in range(retry_count + 1):
            try:
                attempt_suffix = f" (尝试 {attempt + 1}/{retry_count + 1})" if attempt > 0 else ""
                logger.info(f"🎯 Appium坐标点击: ({x}, {y}){attempt_suffix}")
                logger.debug(f"📱 Driver状态: is_connected={self.is_connected}")
                
                # 检查 UiAutomator2 服务健康状态（快速检查）
                health_timeout = 3.0 if attempt == 0 else 1.5  # 重试时更快的检查
                if not self._check_uiautomator_health(quick_check=True, timeout=health_timeout):
                    logger.warning("⚠️ UiAutomator2 服务异常，尝试恢复...")
                    
                    # 如果这不是第一次尝试，说明之前的操作可能损坏了会话
                    force_reset = (attempt > 0)
                    
                    if force_reset:
                        logger.warning("🔄 检测到重试中的服务异常，快速重置会话...")
                        if not self._force_reset_session_fast():
                            logger.error("❌ 快速重置会话失败")
                            if attempt < retry_count:
                                continue
                            return False
                    else:
                        if not self._recover_uiautomator_service():
                            logger.error("❌ UiAutomator2 服务恢复失败")
                            if attempt < retry_count:
                                continue
                            return False
                
                # 添加人类行为模拟延迟
                logger.debug("⏱️ 开始人类行为延迟...")
                self._random_delay(0.5, 1.5)
                logger.debug("⏱️ 延迟完成，准备点击...")
                
                # 执行坐标点击（添加可配置超时保护）
                logger.debug(f"📍 调用 driver.tap() 超时设置: {timeout}s")
                
                success = self._execute_tap_with_timeout(x, y, timeout)
                if success:
                    logger.info(f"✅ Appium坐标点击成功: ({x}, {y})")
                    return True
                else:
                    logger.warning(f"⚠️ 第{attempt + 1}次点击失败")
                    
                    # 超时失败后检测会话是否损坏
                    logger.debug("🔍 检测超时后的会话状态...")
                    if not self._check_uiautomator_health(quick_check=True, timeout=3.0):
                        logger.warning("🚨 超时后检测到会话损坏，标记需要重置")
                        # 下次重试时会触发强制重置
                    
                    if attempt < retry_count:
                        # 渐进式重试策略
                        if progressive_retry:
                            retry_delay = self._get_progressive_retry_delay(attempt)
                            retry_timeout = self._get_progressive_retry_timeout(timeout, attempt)
                            logger.info(f"🔄 渐进式重试 - 延迟: {retry_delay}s, 超时: {retry_timeout}s")
                            time.sleep(retry_delay)
                            timeout = retry_timeout  # 下次使用调整后的超时时间
                        else:
                            logger.info(f"🔄 等待后重试...")
                            time.sleep(2)  # 重试前等待
                        continue
                    
            except Exception as e:
                logger.error(f"❌ 第{attempt + 1}次点击异常: {e}")
                logger.debug(f"🔍 异常详情: {type(e).__name__}: {str(e)}")
                if attempt < retry_count:
                    logger.info(f"🔄 异常后重试...")
                    time.sleep(2)
                    continue
        
        # 生成详细的失败诊断报告
        self._generate_failure_diagnosis_report(x, y, retry_count + 1)
        logger.error(f"❌ Appium坐标点击最终失败: ({x}, {y}) - 已尝试{retry_count + 1}次")
        return False

    def swipe_coordinate(self, start_x: int, start_y: int, end_x: int, end_y: int, duration: int = 1000) -> bool:
        """使用 Appium 进行坐标滑动
        
        Args:
            start_x: 起始X坐标
            start_y: 起始Y坐标  
            end_x: 结束X坐标
            end_y: 结束Y坐标
            duration: 滑动持续时间（毫秒）
            
        Returns:
            bool: 滑动是否成功
        """
        if not self.driver:
            logger.error("Appium driver 未初始化")
            return False
            
        try:
            logger.info(f"📜 Appium坐标滑动: ({start_x}, {start_y}) → ({end_x}, {end_y})")
            
            # 添加人类行为模拟延迟
            self._random_delay(0.2, 0.5)
            
            # 执行滑动
            self.driver.swipe(start_x, start_y, end_x, end_y, duration)
            
            logger.info(f"✅ Appium坐标滑动成功")
            return True
            
        except Exception as e:
            logger.error(f"❌ Appium坐标滑动失败: {e}")
            return False

    def _execute_tap_with_timeout(self, x: int, y: int, timeout: float) -> bool:
        """使用超时保护执行 tap 操作
        
        Args:
            x: X坐标
            y: Y坐标
            timeout: 超时时间（秒）
            
        Returns:
            bool: 操作是否成功
        """
        import threading
        import queue
        
        result_queue = queue.Queue()
        exception_queue = queue.Queue()
        
        def tap_worker():
            """在单独线程中执行tap操作"""
            try:
                logger.debug(f"📍 开始执行 driver.tap([(x={x}, y={y})])")
                self.driver.tap([(x, y)])
                result_queue.put(True)
                logger.debug("📍 driver.tap() 执行完成")
            except Exception as e:
                exception_queue.put(e)
                logger.debug(f"📍 driver.tap() 执行异常: {e}")
        
        # 启动工作线程
        worker_thread = threading.Thread(target=tap_worker, daemon=True)
        worker_thread.start()
        
        # 等待结果或超时
        worker_thread.join(timeout=timeout)
        
        if worker_thread.is_alive():
            # 超时了
            logger.error(f"⏰ tap操作超时 ({timeout}s)")
            # 注意：线程仍在运行，但我们放弃等待
            return False
        
        # 检查结果
        if not exception_queue.empty():
            e = exception_queue.get()
            logger.error(f"❌ tap操作异常: {e}")
            return False
        
        if not result_queue.empty():
            result_queue.get()  # 清空队列
            return True
        
        logger.error("❌ tap操作未返回结果")
        return False
    
    def _check_uiautomator_health(self, quick_check: bool = False, timeout: float = 5.0) -> bool:
        """检查 UiAutomator2 服务健康状态
        
        Args:
            quick_check: 是否使用快速检查模式（更短的超时时间）
            timeout: 检查超时时间
            
        Returns:
            bool: 服务是否健康
        """
        check_timeout = 2.0 if quick_check else timeout
        
        try:
            logger.debug(f"🔍 检查 UiAutomator2 服务健康状态{'(快速模式)' if quick_check else ''}...")
            
            # 使用线程化的健康检查，避免卡死
            import threading
            import queue
            
            result_queue = queue.Queue()
            
            def health_check_worker():
                try:
                    current_package = self.driver.current_package
                    result_queue.put(('success', current_package))
                except Exception as e:
                    result_queue.put(('error', str(e)))
            
            # 启动检查线程
            worker_thread = threading.Thread(target=health_check_worker, daemon=True)
            worker_thread.start()
            worker_thread.join(timeout=check_timeout)
            
            if worker_thread.is_alive():
                logger.warning(f"⚠️ 健康检查超时 ({check_timeout}s) - 服务可能卡死")
                return False
            
            # 检查结果
            if not result_queue.empty():
                result_type, result_data = result_queue.get()
                if result_type == 'success' and result_data:
                    logger.debug(f"✅ UiAutomator2 服务正常 - 当前应用: {result_data}")
                    return True
                elif result_type == 'error':
                    logger.warning(f"⚠️ UiAutomator2 服务健康检查异常: {result_data}")
                    return False
            
            logger.warning("⚠️ UiAutomator2 服务异常 - 无法获取状态")
            return False
                
        except Exception as e:
            logger.warning(f"⚠️ UiAutomator2 服务健康检查失败: {e}")
            return False
    
    def _recover_uiautomator_service(self) -> bool:
        """恢复 UiAutomator2 服务（增强版本）
        
        Returns:
            bool: 恢复是否成功
        """
        try:
            logger.info("🔧 尝试恢复 UiAutomator2 服务...")
            
            # 方法1: 轻量级恢复 - 重新激活应用
            try:
                logger.debug("🔧 方法1: 重新激活应用...")
                self.driver.activate_app("com.xingin.xhs")
                time.sleep(2)
                
                if self._check_uiautomator_health(quick_check=True):
                    logger.info("✅ 方法1成功恢复服务")
                    return True
            except Exception as e:
                logger.debug(f"方法1失败: {e}")
            
            # 方法2: 中等强度恢复 - 重置驱动参数
            try:
                logger.debug("🔧 方法2: 重置驱动参数...")
                self.driver.implicitly_wait(self.appium_config['implicit_wait'])
                time.sleep(2)
                
                if self._check_uiautomator_health(quick_check=True):
                    logger.info("✅ 方法2成功恢复服务")
                    return True
            except Exception as e:
                logger.debug(f"方法2失败: {e}")
            
            # 方法3: 强制重置会话状态
            logger.warning("🔧 轻量级恢复失败，尝试强制重置会话...")
            if self._force_reset_session():
                logger.info("✅ 强制重置会话成功")
                return True
            
            logger.error("❌ 所有恢复方法都失败，服务可能需要完全重启")
            return False
            
        except Exception as e:
            logger.error(f"❌ 服务恢复过程异常: {e}")
            return False
    
    def _force_reset_session(self) -> bool:
        """强制重置 WebDriver 会话状态
        
        Returns:
            bool: 重置是否成功
        """
        try:
            logger.info("🔄 开始强制重置 WebDriver 会话...")
            
            # 保存当前配置
            old_driver = self.driver
            old_is_connected = self.is_connected
            
            try:
                # 步骤1: 尝试快速关闭当前会话（带超时）
                logger.debug("🔄 步骤1: 尝试快速关闭当前会话...")
                if old_driver:
                    try:
                        # 使用线程化的会话关闭，避免长时间卡死
                        close_success = self._close_driver_with_timeout(old_driver, timeout=30)
                        if close_success:
                            logger.debug("✅ 当前会话已关闭")
                        else:
                            logger.warning("⚠️ 会话关闭超时，强制继续")
                    except Exception as e:
                        logger.debug(f"当前会话关闭失败: {e}")
                else:
                    logger.debug("无需关闭会话")
                
                # 清理状态
                self.driver = None
                self.is_connected = False
                
                # 短暂等待，让服务端清理资源
                time.sleep(2)
                
                # 步骤2: 重新建立连接
                logger.debug("🔄 步骤2: 重新建立 Appium 连接...")
                if self.connect():
                    logger.info("✅ WebDriver 会话重置成功")
                    
                    # 验证新会话是否正常工作
                    if self._check_uiautomator_health(quick_check=True):
                        logger.info("✅ 新会话健康检查通过")
                        return True
                    else:
                        logger.warning("⚠️ 新会话健康检查失败")
                        return False
                else:
                    logger.error("❌ 重新连接失败")
                    return False
                    
            except Exception as e:
                logger.error(f"强制重置过程异常: {e}")
                # 尝试恢复原状态
                self.driver = old_driver
                self.is_connected = old_is_connected
                return False
                
        except Exception as e:
            logger.error(f"❌ 强制重置会话失败: {e}")
            return False
    
    def is_session_alive(self) -> bool:
        """检查当前 WebDriver 会话是否存活
        
        Returns:
            bool: 会话是否存活
        """
        if not self.driver or not self.is_connected:
            logger.debug("🔍 会话检查: driver或连接状态为空")
            return False
        
        try:
            # 首先尝试快速的session检查
            session_id = self.driver.session_id
            if not session_id:
                logger.debug("🔍 会话检查: session_id为空")
                return False
            
            # 使用快速健康检查
            health_status = self._check_uiautomator_health(quick_check=True, timeout=3.0)
            if not health_status:
                logger.warning("⚠️ 会话检查: UiAutomator2健康检查失败")
                return False
                
            logger.debug("✅ 会话检查: 会话存活且健康")
            return True
            
        except Exception as e:
            error_msg = str(e).lower()
            if "session is either terminated or not started" in error_msg:
                logger.warning("⚠️ 会话检查: 检测到会话已终止")
            elif "invalid session id" in error_msg:
                logger.warning("⚠️ 会话检查: 会话ID无效")
            elif "no such session" in error_msg:
                logger.warning("⚠️ 会话检查: 会话不存在")
            else:
                logger.warning(f"⚠️ 会话检查异常: {e}")
            return False
    
    def diagnose_session_state(self) -> dict:
        """诊断会话状态，提供详细信息
        
        Returns:
            dict: 诊断结果
        """
        diagnosis = {
            "timestamp": time.time(),
            "controller_connected": self.is_connected,
            "driver_exists": self.driver is not None,
            "session_id": None,
            "session_alive": False,
            "current_package": None,
            "uiautomator_health": False,
            "error_details": [],
            "recommendations": []
        }
        
        try:
            # 检查driver和连接状态
            if not self.driver:
                diagnosis["error_details"].append("WebDriver实例不存在")
                diagnosis["recommendations"].append("调用connect()方法建立连接")
                return diagnosis
            
            if not self.is_connected:
                diagnosis["error_details"].append("AppiumController标记为未连接状态")
                diagnosis["recommendations"].append("检查is_connected标志状态")
            
            # 获取会话ID
            try:
                diagnosis["session_id"] = self.driver.session_id
            except Exception as e:
                diagnosis["error_details"].append(f"无法获取session_id: {e}")
            
            # 检查会话存活状态
            diagnosis["session_alive"] = self.is_session_alive()
            
            # 尝试获取当前包名
            try:
                diagnosis["current_package"] = self.driver.current_package
            except Exception as e:
                diagnosis["error_details"].append(f"无法获取current_package: {e}")
            
            # 检查UiAutomator2健康状态
            try:
                diagnosis["uiautomator_health"] = self._check_uiautomator_health(quick_check=True, timeout=2.0)
            except Exception as e:
                diagnosis["error_details"].append(f"UiAutomator2健康检查异常: {e}")
            
            # 生成建议
            if not diagnosis["session_alive"]:
                diagnosis["recommendations"].append("会话已失效，建议调用reconnect_if_needed()")
            
            if diagnosis["current_package"] and diagnosis["current_package"] != "com.xingin.xhs":
                diagnosis["recommendations"].append(f"当前不在小红书应用({diagnosis['current_package']})，建议启动小红书")
            
            if not diagnosis["uiautomator_health"]:
                diagnosis["recommendations"].append("UiAutomator2服务异常，建议重启Appium会话")
            
        except Exception as e:
            diagnosis["error_details"].append(f"诊断过程异常: {e}")
            diagnosis["recommendations"].append("建议完全重启Appium连接")
        
        return diagnosis
    
    def print_session_diagnosis(self):
        """打印会话诊断信息"""
        diagnosis = self.diagnose_session_state()
        
        logger.info("🔍 === Appium会话状态诊断 ===")
        logger.info(f"📊 Controller连接状态: {'✅' if diagnosis['controller_connected'] else '❌'}")
        logger.info(f"📊 WebDriver实例: {'✅' if diagnosis['driver_exists'] else '❌'}")
        logger.info(f"📊 会话ID: {diagnosis['session_id'] or 'N/A'}")
        logger.info(f"📊 会话存活: {'✅' if diagnosis['session_alive'] else '❌'}")
        logger.info(f"📊 当前包名: {diagnosis['current_package'] or 'N/A'}")
        logger.info(f"📊 UiAutomator2健康: {'✅' if diagnosis['uiautomator_health'] else '❌'}")
        
        if diagnosis["error_details"]:
            logger.warning("⚠️ 发现的问题:")
            for error in diagnosis["error_details"]:
                logger.warning(f"  • {error}")
        
        if diagnosis["recommendations"]:
            logger.info("💡 建议操作:")
            for rec in diagnosis["recommendations"]:
                logger.info(f"  • {rec}")
        
        logger.info("🔍 === 诊断完成 ===")
    
    def _get_progressive_retry_delay(self, attempt: int) -> float:
        """获取渐进式重试延迟时间（指数退避）
        
        Args:
            attempt: 当前重试次数（从0开始）
            
        Returns:
            float: 延迟时间（秒）
        """
        # 指数退避：2^attempt * base_delay，但有上限
        base_delay = 1.5
        max_delay = 8.0
        
        delay = min(base_delay * (2 ** attempt), max_delay)
        return delay
    
    def _get_progressive_retry_timeout(self, original_timeout: float, attempt: int) -> float:
        """获取渐进式重试的超时时间
        
        Args:
            original_timeout: 原始超时时间
            attempt: 当前重试次数（从0开始）
            
        Returns:
            float: 调整后的超时时间
        """
        # 第一次重试使用更长的超时时间
        if attempt == 0:  # 第二次尝试
            return original_timeout * 1.5
        elif attempt == 1:  # 第三次尝试
            return original_timeout * 2.0
        else:
            return original_timeout * 2.5
    
    def _generate_failure_diagnosis_report(self, x: int, y: int, attempts: int):
        """生成详细的失败诊断报告
        
        Args:
            x: X坐标
            y: Y坐标
            attempts: 尝试次数
        """
        try:
            logger.info("📊 生成失败诊断报告...")
            
            report = []
            report.append(f"🚨 坐标点击失败诊断报告")
            report.append(f"坐标: ({x}, {y})")
            report.append(f"尝试次数: {attempts}")
            report.append(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            report.append("=" * 50)
            
            # 基础状态检查
            report.append("📱 基础状态:")
            report.append(f"  - Controller连接: {self.is_connected}")
            report.append(f"  - Driver存在: {self.driver is not None}")
            
            # WebDriver会话状态
            try:
                current_package = self.driver.current_package if self.driver else None
                report.append(f"  - 当前应用: {current_package or 'N/A'}")
            except Exception as e:
                report.append(f"  - 当前应用: 获取失败 - {str(e)[:50]}...")
            
            # UiAutomator2服务状态
            session_alive = self.is_session_alive()
            report.append(f"  - 会话存活: {session_alive}")
            
            # 系统资源状态
            try:
                import psutil
                cpu_percent = psutil.cpu_percent(interval=1)
                memory_percent = psutil.virtual_memory().percent
                report.append(f"  - CPU使用率: {cpu_percent}%")
                report.append(f"  - 内存使用率: {memory_percent}%")
            except ImportError:
                report.append("  - 系统资源: psutil未安装")
            except Exception as e:
                report.append(f"  - 系统资源: 获取失败 - {str(e)[:30]}...")
            
            # 可能的解决方案
            report.append("\n💡 建议的解决方案:")
            if not session_alive:
                report.append("  1. 执行强制会话重置: controller._force_reset_session()")
                report.append("  2. 重启Appium服务")
            
            report.append("  3. 使用ADB降级模式")
            report.append("  4. 检查设备连接状态")
            report.append("  5. 重启小红书应用")
            
            # 输出报告
            full_report = "\n".join(report)
            logger.info(f"\n{full_report}")
            
        except Exception as e:
            logger.warning(f"⚠️ 生成诊断报告失败: {e}")
    
    def get_health_score(self) -> float:
        """获取WebDriver会话健康度评分
        
        Returns:
            float: 健康度评分 (0.0-1.0)，1.0表示完全健康
        """
        try:
            score = 0.0
            max_score = 100.0
            
            # 基础连接状态 (30分)
            if self.driver and self.is_connected:
                score += 30.0
            
            # 会话响应性 (40分)
            try:
                start_time = time.time()
                current_package = self.driver.current_package
                response_time = time.time() - start_time
                
                if current_package:
                    if response_time < 1.0:
                        score += 40.0  # 响应很快
                    elif response_time < 3.0:
                        score += 25.0  # 响应一般
                    else:
                        score += 10.0  # 响应较慢
                
            except Exception:
                score += 0.0  # 无响应
            
            # 服务稳定性 (30分)
            if self._check_uiautomator_health(quick_check=True):
                score += 30.0
            
            return min(score / max_score, 1.0)
            
        except Exception as e:
            logger.debug(f"健康度评分失败: {e}")
            return 0.0
    
    def _close_driver_with_timeout(self, driver, timeout: float = 30) -> bool:
        """使用超时保护关闭 WebDriver
        
        Args:
            driver: 要关闭的驱动实例
            timeout: 超时时间（秒）
            
        Returns:
            bool: 是否成功关闭
        """
        import threading
        import queue
        
        result_queue = queue.Queue()
        
        def close_worker():
            """在单独线程中关闭驱动"""
            try:
                driver.quit()
                result_queue.put(('success', None))
            except Exception as e:
                result_queue.put(('error', str(e)))
        
        # 启动关闭线程
        worker_thread = threading.Thread(target=close_worker, daemon=True)
        worker_thread.start()
        worker_thread.join(timeout=timeout)
        
        if worker_thread.is_alive():
            logger.warning(f"⚠️ 驱动关闭超时 ({timeout}s)，强制放弃")
            # 线程仍在运行，但我们不再等待
            return False
        
        # 检查结果
        if not result_queue.empty():
            result_type, result_data = result_queue.get()
            if result_type == 'success':
                return True
            else:
                logger.debug(f"驱动关闭异常: {result_data}")
                return False
        
        return False
    
    def _force_reset_session_fast(self) -> bool:
        """快速强制重置 WebDriver 会话状态（优化版本）
        
        Returns:
            bool: 重置是否成功
        """
        try:
            logger.info("🔄 开始快速重置 WebDriver 会话...")
            
            # 保存当前配置
            old_driver = self.driver
            
            try:
                # 清理状态（不等待旧会话关闭）
                self.driver = None
                self.is_connected = False
                
                # 步骤1: 快速关闭旧会话（更短超时）
                if old_driver:
                    logger.debug("🔄 步骤1: 快速关闭旧会话...")
                    close_success = self._close_driver_with_timeout(old_driver, timeout=15)
                    if not close_success:
                        logger.warning("⚠️ 旧会话关闭超时，直接继续")
                
                # 步骤2: 短暂等待后重新连接
                logger.debug("🔄 步骤2: 快速重新连接...")
                time.sleep(1)  # 减少等待时间
                
                if self.connect():
                    logger.info("✅ 快速重置成功")
                    
                    # 快速验证新会话
                    if self._check_uiautomator_health(quick_check=True, timeout=2.0):
                        logger.info("✅ 新会话验证通过")
                        return True
                    else:
                        logger.warning("⚠️ 新会话验证失败，但连接成功")
                        return True  # 连接成功就认为重置成功
                else:
                    logger.error("❌ 快速重新连接失败")
                    return False
                    
            except Exception as e:
                logger.error(f"快速重置过程异常: {e}")
                return False
                
        except Exception as e:
            logger.error(f"❌ 快速重置会话失败: {e}")
            return False
    
    def get_element_coordinate_by_text(self, text: str, timeout: int = 5) -> tuple:
        """通过文本获取元素的精确坐标
        
        Args:
            text: 要查找的文本内容
            timeout: 查找超时时间
            
        Returns:
            tuple: (x, y) 坐标，如果未找到返回 (None, None)
        """
        try:
            logger.debug(f"🎯 通过文本获取坐标: '{text}'")
            
            # 使用现有的 find_element_by_text 方法
            element = self.find_element_by_text(text, timeout)
            if element:
                # 获取元素的位置和大小
                location = element.location
                size = element.size
                
                # 计算元素中心点坐标
                center_x = location['x'] + size['width'] // 2
                center_y = location['y'] + size['height'] // 2
                
                logger.info(f"✅ 获取到精确坐标: '{text}' -> ({center_x}, {center_y})")
                logger.debug(f"📏 元素信息: 位置{location}, 大小{size}")
                
                return (center_x, center_y)
            else:
                logger.warning(f"⚠️ 未找到文本元素: '{text}'")
                return (None, None)
                
        except Exception as e:
            logger.error(f"❌ 通过文本获取坐标失败: {e}")
            return (None, None)
    
    def get_element_coordinate_by_xpath(self, xpath: str, timeout: int = 5) -> tuple:
        """通过XPath获取元素的精确坐标
        
        Args:
            xpath: XPath选择器
            timeout: 查找超时时间
            
        Returns:
            tuple: (x, y) 坐标，如果未找到返回 (None, None)
        """
        try:
            logger.debug(f"🎯 通过XPath获取坐标: {xpath}")
            
            element = self.find_element_by_xpath(xpath, timeout)
            if element:
                # 获取元素的位置和大小
                location = element.location
                size = element.size
                
                # 计算元素中心点坐标
                center_x = location['x'] + size['width'] // 2
                center_y = location['y'] + size['height'] // 2
                
                logger.info(f"✅ 获取到XPath精确坐标: ({center_x}, {center_y})")
                logger.debug(f"📏 元素信息: 位置{location}, 大小{size}")
                
                return (center_x, center_y)
            else:
                logger.warning(f"⚠️ 未找到XPath元素")
                return (None, None)
                
        except Exception as e:
            logger.error(f"❌ 通过XPath获取坐标失败: {e}")
            return (None, None)
    
    def get_element_bounds_by_text(self, text: str, timeout: int = 5) -> dict:
        """通过文本获取元素的完整边界信息
        
        Args:
            text: 要查找的文本内容
            timeout: 查找超时时间
            
        Returns:
            dict: 包含坐标和尺寸信息的字典
        """
        try:
            element = self.find_element_by_text(text, timeout)
            if element:
                location = element.location
                size = element.size
                
                bounds_info = {
                    "found": True,
                    "location": location,
                    "size": size,
                    "center": (location['x'] + size['width'] // 2, location['y'] + size['height'] // 2),
                    "top_left": (location['x'], location['y']),
                    "bottom_right": (location['x'] + size['width'], location['y'] + size['height'])
                }
                
                logger.info(f"✅ 获取元素边界: '{text}' -> 中心{bounds_info['center']}")
                return bounds_info
            else:
                return {"found": False}
                
        except Exception as e:
            logger.error(f"❌ 获取元素边界失败: {e}")
            return {"found": False}
    
    def _get_cached_coordinate(self, cache_key: str) -> tuple:
        """从缓存获取坐标
        
        Args:
            cache_key: 缓存键
            
        Returns:
            tuple: (x, y) 坐标，如果未找到或过期返回 (None, None)
        """
        try:
            current_time = time.time()
            
            if cache_key in self._coordinate_cache:
                cached_time = self._cache_timestamp.get(cache_key, 0)
                
                # 检查缓存是否过期
                if current_time - cached_time < self._cache_timeout:
                    coords = self._coordinate_cache[cache_key]
                    logger.debug(f"📦 使用缓存坐标: {cache_key} -> {coords}")
                    return coords
                else:
                    logger.debug(f"⏰ 缓存已过期: {cache_key}")
                    # 清理过期缓存
                    del self._coordinate_cache[cache_key]
                    del self._cache_timestamp[cache_key]
            
            return (None, None)
            
        except Exception as e:
            logger.debug(f"获取缓存坐标失败: {e}")
            return (None, None)
    
    def _set_cached_coordinate(self, cache_key: str, x: int, y: int):
        """设置坐标缓存
        
        Args:
            cache_key: 缓存键
            x: X坐标
            y: Y坐标
        """
        try:
            self._coordinate_cache[cache_key] = (x, y)
            self._cache_timestamp[cache_key] = time.time()
            logger.debug(f"💾 缓存坐标: {cache_key} -> ({x}, {y})")
        except Exception as e:
            logger.debug(f"设置坐标缓存失败: {e}")
    
    def clear_coordinate_cache(self):
        """清理所有坐标缓存（页面切换后调用）"""
        try:
            cache_count = len(self._coordinate_cache)
            self._coordinate_cache.clear()
            self._cache_timestamp.clear()
            if cache_count > 0:
                logger.debug(f"🗑️ 已清理 {cache_count} 个坐标缓存")
        except Exception as e:
            logger.debug(f"清理缓存失败: {e}")
    
    def get_smart_coordinate(self, text: str, xpath: str = None, fallback_coords: tuple = None, cache_key: str = None) -> tuple:
        """智能获取坐标（缓存优先 -> UI定位 -> 回退坐标）
        
        Args:
            text: 要查找的文本
            xpath: 备用XPath选择器
            fallback_coords: 回退坐标 (x, y)
            cache_key: 缓存键，如果不提供则使用text作为键
            
        Returns:
            tuple: (x, y) 坐标
        """
        try:
            # 使用text作为默认缓存键
            if not cache_key:
                cache_key = f"text:{text}"
            
            logger.debug(f"🧠 智能获取坐标: '{text}'")
            
            # 1. 尝试从缓存获取
            cached_coords = self._get_cached_coordinate(cache_key)
            if cached_coords != (None, None):
                return cached_coords
            
            # 2. 尝试通过文本定位获取
            logger.debug(f"🎯 通过文本定位获取坐标...")
            text_coords = self.get_element_coordinate_by_text(text, timeout=3)
            if text_coords != (None, None):
                # 缓存坐标
                self._set_cached_coordinate(cache_key, text_coords[0], text_coords[1])
                return text_coords
            
            # 3. 如果提供了XPath，尝试XPath定位
            if xpath:
                logger.debug(f"🎯 通过XPath定位获取坐标...")
                xpath_coords = self.get_element_coordinate_by_xpath(xpath, timeout=3)
                if xpath_coords != (None, None):
                    # 缓存坐标
                    self._set_cached_coordinate(cache_key, xpath_coords[0], xpath_coords[1])
                    return xpath_coords
            
            # 4. 使用回退坐标
            if fallback_coords:
                logger.info(f"📍 使用回退坐标: {fallback_coords}")
                return fallback_coords
            
            logger.warning(f"⚠️ 所有坐标获取方式都失败: '{text}'")
            return (None, None)
            
        except Exception as e:
            logger.error(f"❌ 智能坐标获取失败: {e}")
            return fallback_coords or (None, None)
    
    def _find_element_with_timeout_protection(self, text: str, timeout: int) -> Optional:
        """使用超时保护查找元素
        
        Args:
            text: 要查找的文本
            timeout: 超时时间（秒）
            
        Returns:
            Optional: 找到的元素，失败返回None
        """
        import threading
        import queue
        
        result_queue = queue.Queue()
        exception_queue = queue.Queue()
        
        def find_worker():
            """在单独线程中查找元素"""
            try:
                # 先尝试精确匹配 - 使用更短的超时避免卡死
                uiautomator_selector = f'new UiSelector().text("{text}")'
                logger.debug(f"使用选择器: {uiautomator_selector}")
                
                # 尝试直接查找，不使用WebDriverWait
                try:
                    element = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, uiautomator_selector)
                    if element:
                        result_queue.put(('success', element))
                        logger.debug(f"找到精确匹配元素: {text}")
                        return
                except Exception:
                    pass  # 继续尝试包含匹配
                
                logger.debug(f"精确匹配失败，尝试包含匹配: {text}")
                # 尝试包含匹配
                try:
                    uiautomator_selector = f'new UiSelector().textContains("{text}")'
                    logger.debug(f"使用包含选择器: {uiautomator_selector}")
                    element = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, uiautomator_selector)
                    if element:
                        result_queue.put(('success', element))
                        logger.debug(f"通过包含匹配找到元素: {text}")
                        return
                except Exception:
                    pass  # 都失败了
                
                # 都失败了
                result_queue.put(('timeout', None))
                logger.debug(f"所有匹配方式都未找到元素: {text}")
                
            except Exception as e:
                exception_queue.put(e)
                logger.debug(f"查找过程异常: {e}")
        
        # 启动工作线程
        worker_thread = threading.Thread(target=find_worker, daemon=True)
        worker_thread.start()
        
        # 等待结果或超时（使用较短的实际超时时间）
        thread_timeout = max(timeout, 5)  # 最少5秒，最多使用传入的timeout
        worker_thread.join(timeout=thread_timeout)
        
        if worker_thread.is_alive():
            # 线程超时了
            logger.error(f"⏰ 元素查找超时 ({thread_timeout}s) - UiAutomator2服务可能卡死")
            
            # 检查会话状态并尝试恢复
            logger.warning("🔍 检查会话状态...")
            if not self._check_uiautomator_health(quick_check=True, timeout=2.0):
                logger.warning("🚨 检测到会话损坏，尝试快速重置...")
                self._force_reset_session_fast()
            
            return None
        
        # 检查异常
        if not exception_queue.empty():
            e = exception_queue.get()
            logger.error(f"❌ 元素查找异常: {e}")
            return None
        
        # 检查结果
        if not result_queue.empty():
            result_type, element = result_queue.get()
            if result_type == 'success' and element:
                logger.info(f"✅ 找到文本元素: {text}")
                return element
            elif result_type == 'timeout':
                logger.warning(f"⚠️ 未找到文本元素: {text}")
                return None
        
        logger.error("❌ 元素查找未返回结果")
        return None
    
    def _find_element_by_xpath_with_timeout(self, xpath: str, timeout: int) -> Optional:
        """使用超时保护查找XPath元素
        
        Args:
            xpath: XPath选择器
            timeout: 超时时间（秒）
            
        Returns:
            Optional: 找到的元素，失败返回None
        """
        import threading
        import queue
        
        result_queue = queue.Queue()
        exception_queue = queue.Queue()
        
        def find_worker():
            """在单独线程中查找XPath元素"""
            try:
                # 直接查找，不使用WebDriverWait避免卡死
                element = self.driver.find_element(AppiumBy.XPATH, xpath)
                if element:
                    result_queue.put(('success', element))
                    logger.debug(f"找到XPath元素")
                    return
                else:
                    result_queue.put(('timeout', None))
                    logger.debug(f"XPath元素不存在")
            except Exception as e:
                if "no such element" in str(e).lower():
                    result_queue.put(('timeout', None))
                    logger.debug(f"XPath查找未找到元素")
                else:
                    exception_queue.put(e)
                    logger.debug(f"XPath查找异常: {e}")
        
        # 启动工作线程
        worker_thread = threading.Thread(target=find_worker, daemon=True)
        worker_thread.start()
        
        # 等待结果或超时
        thread_timeout = max(timeout, 5)  # 最少5秒
        worker_thread.join(timeout=thread_timeout)
        
        if worker_thread.is_alive():
            # 线程超时
            logger.error(f"⏰ XPath查找超时 ({thread_timeout}s) - UiAutomator2服务可能卡死")
            
            # 检查并恢复会话
            if not self._check_uiautomator_health(quick_check=True, timeout=2.0):
                logger.warning("🚨 检测到会话损坏，尝试快速重置...")
                self._force_reset_session_fast()
            
            return None
        
        # 检查异常
        if not exception_queue.empty():
            e = exception_queue.get()
            logger.error(f"❌ XPath查找异常: {e}")
            return None
        
        # 检查结果
        if not result_queue.empty():
            result_type, element = result_queue.get()
            if result_type == 'success' and element:
                logger.info(f"✅ 找到XPath元素")
                return element
            elif result_type == 'timeout':
                logger.warning(f"⚠️ 未找到XPath元素 (超时 {timeout}s)")
                return None
        
        logger.error("❌ XPath查找未返回结果")
        return None