#!/usr/bin/env python3
"""
简单的截图测试脚本
"""
import sys
from pathlib import Path
import time

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 直接使用Appium WebDriver
from appium import webdriver
from appium.options.android import UiAutomator2Options
from PIL import Image
import base64
import io

def simple_screenshot_test():
    """简单的截图测试"""
    print("=== 简单截图测试 ===")
    
    # 配置连接选项
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = "V2055A"
    options.app_package = "com.xingin.xhs"  
    options.app_activity = ".index.v2.IndexActivityV2"
    options.automation_name = "UiAutomator2"
    options.no_reset = False
    options.new_command_timeout = 60
    
    driver = None
    
    try:
        print("1. 连接到设备...")
        driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        print("✅ 连接成功")
        
        print("2. 等待应用启动...")
        time.sleep(3)
        
        print("3. 获取截图...")
        screenshot_data = driver.get_screenshot_as_base64()
        
        if screenshot_data:
            # 转换为图像
            image_data = base64.b64decode(screenshot_data)
            image = Image.open(io.BytesIO(image_data))
            
            # 保存截图
            screenshot_path = Path("logs/xiaohongshu_current_page.png")
            screenshot_path.parent.mkdir(exist_ok=True)
            image.save(screenshot_path)
            
            print(f"✅ 截图已保存: {screenshot_path}")
            print(f"📏 截图尺寸: {image.size}")
            
            return True
        else:
            print("❌ 截图失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
        
    finally:
        if driver:
            try:
                driver.quit()
                print("🧹 连接已关闭")
            except:
                pass

if __name__ == "__main__":
    success = simple_screenshot_test()
    sys.exit(0 if success else 1)