#!/usr/bin/env python3
"""
等待Android设备连接的检测脚本
"""
import subprocess
import time
import sys
from datetime import datetime


def check_adb_devices():
    """检查ADB设备连接"""
    try:
        result = subprocess.run(
            ['/Users/xiashishi/Library/Android/sdk/platform-tools/adb', 'devices'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = result.stdout.strip()
        lines = output.split('\n')[1:]  # 跳过标题行
        
        devices = []
        for line in lines:
            if line.strip() and '\t' in line:
                device_id, status = line.strip().split('\t')
                devices.append({'id': device_id, 'status': status})
        
        return devices
    
    except Exception as e:
        print(f"检查设备时出错: {e}")
        return []


def get_device_info(device_id):
    """获取设备详细信息"""
    try:
        # 获取设备型号
        result = subprocess.run(
            ['/Users/xiashishi/Library/Android/sdk/platform-tools/adb', '-s', device_id, 'shell', 'getprop', 'ro.product.model'],
            capture_output=True,
            text=True,
            timeout=5
        )
        model = result.stdout.strip()
        
        # 获取Android版本
        result = subprocess.run(
            ['/Users/xiashishi/Library/Android/sdk/platform-tools/adb', '-s', device_id, 'shell', 'getprop', 'ro.build.version.release'],
            capture_output=True,
            text=True,
            timeout=5
        )
        android_version = result.stdout.strip()
        
        # 获取API级别
        result = subprocess.run(
            ['/Users/xiashishi/Library/Android/sdk/platform-tools/adb', '-s', device_id, 'shell', 'getprop', 'ro.build.version.sdk'],
            capture_output=True,
            text=True,
            timeout=5
        )
        api_level = result.stdout.strip()
        
        return {
            'model': model,
            'android_version': android_version,
            'api_level': api_level
        }
    
    except Exception as e:
        print(f"获取设备信息时出错: {e}")
        return {}


def check_xiaohongshu_app(device_id):
    """检查小红书App是否已安装"""
    try:
        result = subprocess.run(
            ['/Users/xiashishi/Library/Android/sdk/platform-tools/adb', '-s', device_id, 'shell', 'pm', 'list', 'packages', 'com.xingin.xhs'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        return 'com.xingin.xhs' in result.stdout
    
    except Exception as e:
        print(f"检查小红书App时出错: {e}")
        return False


def main():
    """主函数"""
    print("=== Android设备检测脚本 ===")
    print("等待Android设备连接...")
    print("请确保:")
    print("1. 手机通过USB连接到电脑")
    print("2. 手机已启用开发者选项和USB调试")
    print("3. 手机已授权USB调试连接")
    print("\n按Ctrl+C退出\n")
    
    check_count = 0
    
    try:
        while True:
            check_count += 1
            current_time = datetime.now().strftime("%H:%M:%S")
            print(f"[{current_time}] 检查 #{check_count}", end="", flush=True)
            
            devices = check_adb_devices()
            
            if not devices:
                print(" - 未找到设备")
            else:
                print(f" - 找到 {len(devices)} 个设备")
                
                for device in devices:
                    print(f"\n📱 设备: {device['id']}")
                    print(f"   状态: {device['status']}")
                    
                    if device['status'] == 'device':
                        print("   ✓ 设备已连接并授权")
                        
                        # 获取设备详细信息
                        info = get_device_info(device['id'])
                        if info:
                            print(f"   📋 型号: {info.get('model', '未知')}")
                            print(f"   🤖 Android: {info.get('android_version', '未知')} (API {info.get('api_level', '未知')})")
                        
                        # 检查小红书App
                        has_xhs = check_xiaohongshu_app(device['id'])
                        if has_xhs:
                            print("   📱 小红书App: ✓ 已安装")
                        else:
                            print("   📱 小红书App: ✗ 未安装")
                        
                        print("\n🎉 设备准备就绪！可以进行下一步测试")
                        
                        # 生成设备配置建议
                        print(f"\n📝 建议的设备配置:")
                        print(f"device_name: \"{info.get('model', device['id'])}\"")
                        print(f"platform_version: \"{info.get('android_version', '11.0')}\"")
                        print(f"udid: \"{device['id']}\"")
                        
                        return True
                        
                    elif device['status'] == 'unauthorized':
                        print("   ⚠️  设备未授权，请在手机上点击'允许USB调试'")
                    else:
                        print(f"   ⚠️  设备状态异常: {device['status']}")
            
            time.sleep(3)  # 每3秒检查一次
    
    except KeyboardInterrupt:
        print("\n\n用户中断检测")
        return False
    
    except Exception as e:
        print(f"\n检测过程中出错: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)