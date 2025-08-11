"""
自定义异常类
"""


class XHSScraperException(Exception):
    """基础异常类"""
    pass


class NetworkError(XHSScraperException):
    """网络错误"""
    pass


class ElementNotFoundError(XHSScraperException):
    """元素未找到错误"""
    pass


class CaptchaDetectedError(XHSScraperException):
    """验证码检测错误"""
    pass


class RateLimitError(XHSScraperException):
    """访问频率限制错误"""
    pass


class LoginFailedError(XHSScraperException):
    """登录失败错误"""
    pass


class PageLoadTimeoutError(XHSScraperException):
    """页面加载超时错误"""
    pass


class ConfigurationError(XHSScraperException):
    """配置错误"""
    pass


class DataExtractionError(XHSScraperException):
    """数据提取错误"""
    pass


class AppiumConnectionError(XHSScraperException):
    """Appium连接错误"""
    pass


class NavigationError(XHSScraperException):
    """页面导航错误"""
    pass