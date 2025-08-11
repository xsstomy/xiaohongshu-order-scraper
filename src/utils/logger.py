import sys
from pathlib import Path
from loguru import logger

from .config import config_manager


def setup_logger():
    """设置日志系统"""
    # 移除默认的日志处理器
    logger.remove()
    
    # 获取日志配置
    log_config = config_manager.get_logging_config()
    
    # 确保日志目录存在
    log_file_path = Path(log_config['file_path'])
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 添加控制台输出
    logger.add(
        sys.stdout,
        level=log_config['level'],
        format=log_config['format'],
        colorize=True
    )
    
    # 添加文件输出
    logger.add(
        log_file_path,
        level=log_config['level'],
        format=log_config['format'],
        rotation=log_config['max_file_size'],
        retention=log_config['backup_count'],
        encoding='utf-8'
    )
    
    logger.info("日志系统初始化完成")


# 初始化日志系统
setup_logger()