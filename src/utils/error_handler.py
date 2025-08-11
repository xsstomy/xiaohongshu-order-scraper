import time
import random
from typing import Optional, Callable
from loguru import logger

from .exceptions import *
from .config import config_manager


class ErrorHandler:
    def __init__(self):
        self.collection_config = config_manager.get_collection_config()
        self.retry_count = self.collection_config.get('retry_count', 3)
        self.delay_range = self.collection_config.get('delay_range', [2, 8])

    def handle_network_error(self, error: NetworkError) -> bool:
        """处理网络错误，实现重试机制"""
        logger.warning(f"网络错误: {error}")
        
        # 等待随机时间后重试
        delay = random.uniform(self.delay_range[0] * 2, self.delay_range[1] * 2)
        logger.info(f"网络错误，等待 {delay:.1f} 秒后重试...")
        time.sleep(delay)
        
        return True  # 可以重试

    def handle_element_not_found(self, error: ElementNotFoundError) -> bool:
        """处理元素未找到错误，使用OCR备用方案"""
        logger.warning(f"元素未找到: {error}")
        
        # 尝试刷新页面或滚动
        logger.info("尝试刷新页面或滚动...")
        time.sleep(2)
        
        return True  # 可以重试

    def handle_captcha_detected(self, error: CaptchaDetectedError) -> bool:
        """处理验证码，暂停并通知"""
        logger.error(f"检测到验证码: {error}")
        logger.error("需要人工处理验证码，程序暂停执行")
        
        # 发送通知（如果配置了）
        self._send_notification("检测到验证码", str(error))
        
        # 暂停执行，等待人工处理
        input("请手动处理验证码后按回车继续...")
        
        return True  # 可以重试

    def handle_rate_limit(self, error: RateLimitError) -> bool:
        """处理限流，调整执行频率"""
        logger.warning(f"访问被限流: {error}")
        
        # 增加等待时间
        extended_delay = random.uniform(60, 300)  # 1-5分钟
        logger.info(f"检测到限流，延长等待时间至 {extended_delay/60:.1f} 分钟...")
        
        time.sleep(extended_delay)
        
        return True  # 可以重试

    def handle_login_failed(self, error: LoginFailedError) -> bool:
        """处理登录失败"""
        logger.error(f"登录失败: {error}")
        
        # 检查是否需要更换账号
        logger.warning("登录失败，可能需要检查账号状态或更换账号")
        
        return False  # 不建议自动重试

    def handle_page_load_timeout(self, error: PageLoadTimeoutError) -> bool:
        """处理页面加载超时"""
        logger.warning(f"页面加载超时: {error}")
        
        # 等待后重试
        delay = random.uniform(5, 15)
        logger.info(f"页面加载超时，等待 {delay:.1f} 秒后重试...")
        time.sleep(delay)
        
        return True  # 可以重试

    def handle_appium_connection_error(self, error: AppiumConnectionError) -> bool:
        """处理Appium连接错误"""
        logger.error(f"Appium连接错误: {error}")
        
        # 尝试重新连接
        logger.info("尝试重新建立Appium连接...")
        time.sleep(5)
        
        return True  # 可以重试

    def should_retry(self, exception: Exception, attempt: int) -> bool:
        """判断是否应该重试"""
        if attempt >= self.retry_count:
            return False
        
        # 根据异常类型决定是否重试
        if isinstance(exception, (NetworkError, ElementNotFoundError, PageLoadTimeoutError, AppiumConnectionError)):
            return True
        elif isinstance(exception, RateLimitError):
            return attempt < 2  # 限流最多重试1次
        elif isinstance(exception, CaptchaDetectedError):
            return False  # 验证码需要人工处理，不自动重试
        elif isinstance(exception, LoginFailedError):
            return False  # 登录失败不自动重试
        else:
            return attempt < 1  # 其他异常最多重试1次

    def execute_with_retry(self, func: Callable, *args, **kwargs):
        """带重试机制的函数执行"""
        last_exception = None
        
        for attempt in range(self.retry_count + 1):
            try:
                return func(*args, **kwargs)
                
            except Exception as e:
                last_exception = e
                logger.warning(f"执行失败 (尝试 {attempt + 1}/{self.retry_count + 1}): {e}")
                
                # 检查是否应该重试
                if not self.should_retry(e, attempt):
                    break
                
                # 根据异常类型处理
                should_continue = True
                
                if isinstance(e, NetworkError):
                    should_continue = self.handle_network_error(e)
                elif isinstance(e, ElementNotFoundError):
                    should_continue = self.handle_element_not_found(e)
                elif isinstance(e, CaptchaDetectedError):
                    should_continue = self.handle_captcha_detected(e)
                elif isinstance(e, RateLimitError):
                    should_continue = self.handle_rate_limit(e)
                elif isinstance(e, LoginFailedError):
                    should_continue = self.handle_login_failed(e)
                elif isinstance(e, PageLoadTimeoutError):
                    should_continue = self.handle_page_load_timeout(e)
                elif isinstance(e, AppiumConnectionError):
                    should_continue = self.handle_appium_connection_error(e)
                
                if not should_continue:
                    break
                
                # 如果是最后一次尝试，直接退出
                if attempt == self.retry_count:
                    break
        
        # 所有重试都失败，抛出最后的异常
        if last_exception:
            raise last_exception

    def _send_notification(self, title: str, message: str):
        """发送通知"""
        try:
            notification_config = config_manager.get_notification_config()
            
            if not notification_config.get('enabled', False):
                return
            
            # 这里可以实现各种通知方式
            # 比如webhook、邮件等
            logger.info(f"通知: {title} - {message}")
            
        except Exception as e:
            logger.error(f"发送通知失败: {e}")

    def create_error_report(self, exception: Exception, context: dict = None) -> dict:
        """创建错误报告"""
        import traceback
        from datetime import datetime
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'exception_type': type(exception).__name__,
            'exception_message': str(exception),
            'traceback': traceback.format_exc(),
            'context': context or {}
        }
        
        return report


# 全局错误处理器实例
error_handler = ErrorHandler()