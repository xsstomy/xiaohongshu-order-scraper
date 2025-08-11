#!/usr/bin/env python3
"""
Android设备连接工具

集成了多种连接方式：
1. 二维码配对（推荐）
2. 手动配对码输入
3. USB连接检测
"""

import os
import sys
import subprocess
import time
from pathlib import Path

# 导入我们的连接工具
from simple_qr_connect import SimpleQRConnector

class DeviceConnector:
    """设备连接管理器"""
    
    def __init__(self):
        self.adb_path = "/Users/xiashishi/Library/Android/sdk/platform-tools/adb"
        self.qr_connector = SimpleQRConnector()
    
    def check_adb_available(self) -> bool:
        """检查ADB是否可用"""
        try:
            result = subprocess.run([self.adb_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version = result.stdout.split('\n')[0]
                print(f"✅ ADB工具: {version}")
                return True
            else:
                print("❌ ADB工具不可用")
                return False
        except Exception as e:
            print(f"❌ ADB检查失败: {e}")
            return False
    
    def check_usb_devices(self) -> list:
        """检查USB连接的设备"""
        try:
            result = subprocess.run([self.adb_path, "devices"], 
                                  capture_output=True, text=True)
            
            devices = []
            lines = result.stdout.strip().split('\n')[1:]  # 跳过标题行
            
            for line in lines:
                if line.strip() and 'device' in line:
                    device_id = line.split()[0]
                    if not ':' in device_id:  # USB设备没有端口号
                        devices.append(device_id)
            
            return devices
            
        except Exception as e:
            print(f"⚠️ 检查USB设备失败: {e}")
            return []
    
    def check_wireless_devices(self) -> list:
        """检查无线连接的设备"""
        try:
            result = subprocess.run([self.adb_path, "devices"], 
                                  capture_output=True, text=True)
            
            devices = []
            lines = result.stdout.strip().split('\n')[1:]  # 跳过标题行
            
            for line in lines:
                if line.strip() and 'device' in line:
                    device_id = line.split()[0]
                    if ':' in device_id:  # 无线设备有IP:端口格式
                        devices.append(device_id)
            
            return devices
            
        except Exception as e:
            print(f"⚠️ 检查无线设备失败: {e}")
            return []
    
    def manual_pairing(self) -> bool:
        """手动配对码输入方式"""
        print("\n📱 手动配对模式")
        print("=" * 30)
        
        print("请在Android手机上:")
        print("1. 打开 设置 → 开发者选项 → 无线调试")
        print("2. 点击 '使用配对码配对设备'")
        print("3. 记下显示的IP地址、端口和配对码")
        
        try:
            ip_port = input("\n请输入IP地址和端口 (如 192.168.1.100:37555): ").strip()
            pairing_code = input("请输入配对码: ").strip()
            
            if not ip_port or not pairing_code:
                print("❌ 输入信息不完整")
                return False
            
            # 执行配对
            print(f"🔗 正在配对 {ip_port}...")
            pair_cmd = [self.adb_path, "pair", ip_port]
            
            # 使用input提供配对码
            pair_process = subprocess.Popen(pair_cmd, 
                                          stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE,
                                          stderr=subprocess.PIPE,
                                          text=True)
            
            stdout, stderr = pair_process.communicate(input=pairing_code + '\n', timeout=30)
            
            if pair_process.returncode == 0:
                print("✅ 配对成功!")
                
                # 尝试连接
                time.sleep(2)
                connect_cmd = [self.adb_path, "connect", ip_port]
                connect_result = subprocess.run(connect_cmd, 
                                              capture_output=True, text=True, timeout=10)
                
                if connect_result.returncode == 0:
                    print("✅ 连接成功!")
                    return True
                else:
                    print(f"⚠️ 连接失败: {connect_result.stderr}")
                    return False
            else:
                print(f"❌ 配对失败: {stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("⏰ 配对超时")
            return False
        except KeyboardInterrupt:
            print("\n⛔ 用户取消配对")
            return False
        except Exception as e:
            print(f"❌ 配对过程出错: {e}")
            return False
    
    def show_connection_menu(self) -> str:
        """显示连接方式选择菜单"""
        print("\n📱 Android设备连接选项:")
        print("=" * 40)
        print("1. 🎯 二维码配对 (推荐)")
        print("2. ⌨️  手动输入配对码")
        print("3. 🔍 检查现有连接")
        print("4. ❌ 退出")
        
        while True:
            choice = input("\n请选择连接方式 (1-4): ").strip()
            if choice in ['1', '2', '3', '4']:
                return choice
            print("❌ 无效选择，请输入 1-4")
    
    def run_connection_process(self) -> bool:
        """运行完整的设备连接流程"""
        print("🍓 Android设备连接工具")
        print("=" * 50)
        
        # 1. 检查ADB工具
        if not self.check_adb_available():
            print("\n❌ ADB工具不可用，请检查Android SDK安装")
            return False
        
        # 2. 检查现有连接
        print(f"\n🔍 检查现有设备连接...")
        usb_devices = self.check_usb_devices()
        wireless_devices = self.check_wireless_devices()
        
        if usb_devices:
            print(f"✅ USB设备: {len(usb_devices)} 个")
            for device in usb_devices:
                print(f"   📱 {device}")
        
        if wireless_devices:
            print(f"✅ 无线设备: {len(wireless_devices)} 个")
            for device in wireless_devices:
                print(f"   📡 {device}")
        
        if usb_devices or wireless_devices:
            use_existing = input(f"\n发现已连接设备，是否使用现有连接? (y/n): ").lower()
            if use_existing in ['y', 'yes', '是']:
                print("✅ 使用现有设备连接")
                return True
        
        # 3. 显示连接选项菜单
        while True:
            choice = self.show_connection_menu()
            
            if choice == '1':
                # 二维码配对
                print(f"\n🎯 启动二维码配对...")
                success = self.qr_connector.run_simple_pairing()
                if success:
                    return True
                    
            elif choice == '2':
                # 手动配对
                success = self.manual_pairing()
                if success:
                    return True
                    
            elif choice == '3':
                # 重新检查连接
                print(f"\n🔄 重新检查设备连接...")
                usb_devices = self.check_usb_devices()
                wireless_devices = self.check_wireless_devices()
                
                if usb_devices or wireless_devices:
                    print("✅ 发现已连接设备!")
                    return True
                else:
                    print("❌ 未发现连接的设备")
                    
            elif choice == '4':
                print("❌ 用户退出")
                return False
            
            # 询问是否继续尝试
            retry = input(f"\n是否尝试其他连接方式? (y/n): ").lower()
            if retry not in ['y', 'yes', '是']:
                break
        
        return False

def main():
    """主函数"""
    connector = DeviceConnector()
    
    try:
        success = connector.run_connection_process()
        
        if success:
            print(f"\n🎉 设备连接成功!")
            print(f"💡 接下来可以:")
            print(f"  1. 启动Appium: appium --address 127.0.0.1 --port 4723")
            print(f"  2. 运行坐标测试: python tools/test_search_coords.py")
            
            # 询问是否直接启动Appium
            start_appium = input(f"\n是否现在启动Appium服务? (y/n): ").lower()
            if start_appium in ['y', 'yes', '是']:
                print(f"\n🚀 启动Appium服务...")
                try:
                    subprocess.run(["appium", "--address", "127.0.0.1", "--port", "4723"])
                except KeyboardInterrupt:
                    print(f"\n⛔ Appium服务已停止")
                except FileNotFoundError:
                    print(f"\n❌ Appium未安装，请先安装: npm install -g appium")
        else:
            print(f"\n❌ 设备连接失败")
            print(f"💡 建议:")
            print(f"  1. 确保Android设备已开启开发者选项")
            print(f"  2. 检查无线调试功能是否启用")
            print(f"  3. 确认设备和电脑在同一WiFi网络")
            
    except KeyboardInterrupt:
        print(f"\n⛔ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")

if __name__ == "__main__":
    main()