import time
import random
from datetime import datetime
from typing import Optional


def wait_random(min_seconds: float = None, max_seconds: float = None):
    """随机等待
    
    Args:
        min_seconds: 最小等待时间，如果不指定则使用配置默认值
        max_seconds: 最大等待时间，如果不指定则使用配置默认值
    """
    # 如果没有指定参数，尝试从配置文件获取默认值
    if min_seconds is None or max_seconds is None:
        try:
            from .config import config_manager
            delay_range = config_manager.config.get('collection', {}).get('delay_range', [3, 6])
            default_min, default_max = delay_range[0], delay_range[1]
        except:
            # 如果无法获取配置，使用更长的默认值
            default_min, default_max = 3, 6
        
        min_seconds = min_seconds if min_seconds is not None else default_min
        max_seconds = max_seconds if max_seconds is not None else default_max
    
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)


def wait_short(min_seconds: float = 2, max_seconds: float = 4):
    """短等待 - 用于简单操作如按钮点击"""
    wait_random(min_seconds, max_seconds)


def wait_medium(min_seconds: float = 3, max_seconds: float = 6):
    """中等等待 - 用于文本输入、页面跳转等"""
    wait_random(min_seconds, max_seconds)


def wait_long(min_seconds: float = 5, max_seconds: float = 8):
    """长等待 - 用于页面加载、搜索结果等"""
    wait_random(min_seconds, max_seconds)


def wait_extra_long(min_seconds: float = 6, max_seconds: float = 10):
    """超长等待 - 用于关键操作如进入店铺、销量排序"""
    wait_random(min_seconds, max_seconds)


def format_number(value: str) -> int:
    """格式化数字字符串，处理中文单位"""
    if not value:
        return 0
    
    # 移除空格和特殊字符
    value = value.replace(' ', '').replace(',', '')
    
    # 提取数字部分
    number_part = ''
    multiplier = 1
    
    for char in value:
        if char.isdigit() or char == '.':
            number_part += char
        elif char == '万':
            multiplier = 10000
        elif char == '千':
            multiplier = 1000
        elif char.lower() == 'k':
            multiplier = 1000
    
    try:
        if '.' in number_part:
            return int(float(number_part) * multiplier)
        else:
            return int(number_part) * multiplier
    except (ValueError, TypeError):
        return 0


def generate_task_id() -> str:
    """生成任务ID"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_suffix = random.randint(1000, 9999)
    return f"task_{timestamp}_{random_suffix}"


def safe_filename(filename: str) -> str:
    """生成安全的文件名"""
    # 移除或替换不安全的字符
    unsafe_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    safe_name = filename
    
    for char in unsafe_chars:
        safe_name = safe_name.replace(char, '_')
    
    return safe_name


def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """重试装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        time.sleep(delay * (attempt + 1))  # 递增延迟
                        continue
                    break
            
            # 如果所有重试都失败，抛出最后的异常
            if last_exception:
                raise last_exception
        
        return wrapper
    return decorator


def validate_shop_id(shop_id: str) -> bool:
    """验证店铺ID格式"""
    if not shop_id or len(shop_id) < 3:
        return False
    
    # 简单的格式验证
    # 实际使用时根据小红书的店铺ID规则调整
    return True


def parse_datetime(datetime_str: str) -> Optional[datetime]:
    """解析日期时间字符串"""
    if not datetime_str:
        return None
    
    # 常见的日期时间格式
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y/%m/%d %H:%M:%S",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%m-%d %H:%M",
        "%m/%d %H:%M"
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(datetime_str, fmt)
        except ValueError:
            continue
    
    return None


def calculate_success_rate(successful: int, total: int) -> float:
    """计算成功率"""
    if total == 0:
        return 0.0
    return (successful / total) * 100


def is_network_error(exception: Exception) -> bool:
    """判断是否为网络错误"""
    network_error_types = [
        'ConnectionError',
        'TimeoutError', 
        'URLError',
        'HTTPError',
        'RequestException'
    ]
    
    exception_name = type(exception).__name__
    return any(error_type in exception_name for error_type in network_error_types)


def truncate_text(text: str, max_length: int = 100) -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def extract_shop_id_from_url(url: str) -> Optional[str]:
    """从URL中提取店铺ID"""
    # 这里需要根据小红书的实际URL格式来实现
    # 示例实现
    import re
    
    patterns = [
        r'/shop/([^/?]+)',
        r'shop_id=([^&]+)',
        r'/user/([^/?]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    return None