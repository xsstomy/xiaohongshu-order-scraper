import yaml
import os
from typing import Dict, Any
from pathlib import Path
from dotenv import load_dotenv

from ..data.models import DeviceConfig


class ConfigManager:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        # 加载环境变量
        env_path = Path(__file__).parent.parent.parent / ".env"
        if env_path.exists():
            load_dotenv(env_path)

    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            raise FileNotFoundError(f"配置文件不存在: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        return config

    def get_device_config(self) -> DeviceConfig:
        device_config = self.config.get('device', {})
        
        # 从环境变量获取覆盖配置
        device_id = os.getenv('ANDROID_DEVICE_ID')
        platform_version = os.getenv('ANDROID_PLATFORM_VERSION')
        
        return DeviceConfig(
            platform=device_config.get('platform', 'Android'),
            device_name=device_config.get('device_name', 'Android Emulator'),
            app_package=device_config.get('app_package', 'com.xingin.xhs'),
            app_activity=device_config.get('app_activity', '.index.v2.IndexActivityV2'),
            automation_name=device_config.get('automation_name', 'UiAutomator2'),
            no_reset=device_config.get('no_reset', False),
            full_reset=device_config.get('full_reset', False)
        )

    def get_appium_config(self) -> Dict[str, Any]:
        appium_config = self.config.get('appium', {})
        
        # 从环境变量获取覆盖配置
        server_url = os.getenv('APPIUM_SERVER_URL', appium_config.get('server_url', 'http://localhost:4723'))
        
        return {
            'server_url': server_url,
            'implicit_wait': appium_config.get('implicit_wait', 10),
            'command_timeout': appium_config.get('command_timeout', 300)
        }

    def get_ocr_config(self) -> Dict[str, Any]:
        return self.config.get('ocr', {
            'engine': 'tesseract',
            'language': 'chi_sim',
            'confidence_threshold': 0.8,
            'config': '--psm 6'
        })

    def get_vision_config(self) -> Dict[str, Any]:
        return self.config.get('vision', {
            'screenshot_format': 'PNG',
            'template_matching_threshold': 0.8,
            'resize_factor': 1.0
        })

    def get_collection_config(self) -> Dict[str, Any]:
        return self.config.get('collection', {
            'delay_range': [2, 8],
            'retry_count': 3,
            'batch_size': 10,
            'max_scroll_attempts': 10,
            'page_load_timeout': 30
        })

    def get_anti_detection_config(self) -> Dict[str, Any]:
        return self.config.get('anti_detection', {
            'human_behavior': True,
            'random_scroll': True,
            'random_pause': True,
            'swipe_variation': 0.2,
            'click_variation': 5
        })

    def get_storage_config(self) -> Dict[str, Any]:
        storage_config = self.config.get('storage', {})
        
        # 从环境变量获取数据库URL
        database_url = os.getenv('DATABASE_URL', storage_config.get('database_url', 'sqlite:///xiaohongshu_data.db'))
        
        return {
            'database_url': database_url,
            'backup_enabled': storage_config.get('backup_enabled', True),
            'backup_interval': storage_config.get('backup_interval', 86400),
            'data_retention_days': storage_config.get('data_retention_days', 90)
        }

    def get_logging_config(self) -> Dict[str, Any]:
        logging_config = self.config.get('logging', {})
        
        # 从环境变量获取日志级别
        log_level = os.getenv('LOG_LEVEL', logging_config.get('level', 'INFO'))
        
        return {
            'level': log_level,
            'file_path': logging_config.get('file_path', 'logs/collector.log'),
            'max_file_size': logging_config.get('max_file_size', '10MB'),
            'backup_count': logging_config.get('backup_count', 5),
            'format': logging_config.get('format', '{time:YYYY-MM-DD HH:mm:ss} | {level} | {name} | {message}')
        }

    def get_scheduler_config(self) -> Dict[str, Any]:
        return self.config.get('scheduler', {
            'default_interval': 3600,
            'max_concurrent_tasks': 3,
            'task_timeout': 1800
        })

    def get_notification_config(self) -> Dict[str, Any]:
        notification_config = self.config.get('notification', {})
        
        # 从环境变量获取通知配置
        webhook_url = os.getenv('WEBHOOK_URL', notification_config.get('webhook_url', ''))
        
        return {
            'enabled': notification_config.get('enabled', False),
            'webhook_url': webhook_url,
            'email_config': notification_config.get('email_config', {})
        }

    def get_credentials(self) -> Dict[str, str]:
        return {
            'username': os.getenv('XHS_USERNAME', ''),
            'password': os.getenv('XHS_PASSWORD', '')
        }

    def reload_config(self):
        self.config = self._load_config()

    def get_coordinates_config(self) -> Dict[str, Any]:
        """获取坐标配置"""
        return self.config.get('coordinates', {})
    
    def get_debug_config(self) -> Dict[str, Any]:
        """获取调试模式配置"""
        coords_config = self.get_coordinates_config()
        return coords_config.get('debug', {
            'enabled': False,
            'mark_duration': 2,
            'mark_color': 'red',
            'mark_size': 20,
            'screenshot_after_click': True,
            'save_marked_screenshots': True
        })
    
    def get_coordinate(self, path: str) -> tuple:
        """获取指定路径的坐标
        
        Args:
            path: 坐标路径，如 'search_flow.search_button'
            
        Returns:
            tuple: (x, y) 坐标
        """
        coords_config = self.get_coordinates_config()
        
        # 按路径导航到指定坐标
        keys = path.split('.')
        current = coords_config
        
        for key in keys:
            if key in current:
                current = current[key]
            else:
                raise KeyError(f"坐标路径不存在: {path}")
        
        # 返回主坐标
        if 'primary' in current:
            return tuple(current['primary'])
        else:
            raise KeyError(f"坐标配置中缺少primary字段: {path}")
    
    def get_coordinate_backup(self, path: str) -> tuple:
        """获取指定路径的备用坐标
        
        Args:
            path: 坐标路径，如 'search_flow.search_button'
            
        Returns:
            tuple: (x, y) 备用坐标，如果不存在返回None
        """
        coords_config = self.get_coordinates_config()
        
        # 按路径导航到指定坐标
        keys = path.split('.')
        current = coords_config
        
        for key in keys:
            if key in current:
                current = current[key]
            else:
                return None
        
        # 返回备用坐标
        if 'backup' in current:
            return tuple(current['backup'])
        else:
            return None
    
    def get_coordinate_description(self, path: str) -> str:
        """获取坐标描述
        
        Args:
            path: 坐标路径
            
        Returns:
            str: 坐标描述
        """
        coords_config = self.get_coordinates_config()
        
        # 按路径导航到指定坐标
        keys = path.split('.')
        current = coords_config
        
        for key in keys:
            if key in current:
                current = current[key]
            else:
                return "未知位置"
        
        return current.get('description', '未知位置')


# 全局配置管理器实例
config_manager = ConfigManager()