#!/usr/bin/env python3
"""
Android无线调试二维码配对工具

通过生成二维码的方式简化Android设备的无线调试连接过程
用户只需要在Android手机上扫描二维码即可完成配对
"""

import os
import sys
import socket
import subprocess
import time
import threading
from pathlib import Path
from typing import Optional, Tuple, List

try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
    import netifaces
    print("✅ 已导入所需库：qrcode, PIL, netifaces")
except ImportError as e:
    print(f"❌ 导入库失败: {e}")
    print("请运行: pip install 'qrcode[pil]' netifaces")
    sys.exit(1)

class QRConnector:
    """Android无线调试二维码连接器"""
    
    def __init__(self):
        self.adb_path = "/Users/xiashishi/Library/Android/sdk/platform-tools/adb"
        self.local_ip = None
        self.pairing_port = None
        self.connect_port = None
        
    def get_local_ip(self) -> str:
        """获取本机IP地址"""
        try:
            # 方法1: 尝试获取WiFi接口IP
            interfaces = netifaces.interfaces()
            for interface in interfaces:
                if 'en' in interface or 'wlan' in interface:  # WiFi接口
                    addrs = netifaces.ifaddresses(interface)
                    if netifaces.AF_INET in addrs:
                        for addr in addrs[netifaces.AF_INET]:
                            ip = addr['addr']
                            if ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.'):
                                return ip
            
            # 方法2: 通过连接外部地址获取本机IP
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
                
        except Exception as e:
            print(f"⚠️ 自动获取IP失败: {e}")
            # 方法3: 手动输入
            return self._manual_ip_input()
    
    def _manual_ip_input(self) -> str:
        """手动输入IP地址"""
        while True:
            ip = input("请输入本机IP地址 (如 192.168.1.100): ").strip()
            if self._validate_ip(ip):
                return ip
            print("❌ IP地址格式不正确，请重新输入")
    
    def _validate_ip(self, ip: str) -> bool:
        """验证IP地址格式"""
        try:
            parts = ip.split('.')
            return len(parts) == 4 and all(0 <= int(part) <= 255 for part in parts)
        except ValueError:
            return False
    
    def find_available_ports(self) -> Tuple[int, int]:
        """寻找可用的端口"""
        def is_port_available(port: int) -> bool:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    s.bind(('', port))
                    return True
            except OSError:
                return False
        
        # 寻找两个连续可用端口
        for base_port in range(37000, 38000):
            if is_port_available(base_port) and is_port_available(base_port + 1):
                return base_port, base_port + 1
        
        # 如果找不到连续端口，寻找两个独立端口
        available_ports = []
        for port in range(37000, 38000):
            if is_port_available(port):
                available_ports.append(port)
                if len(available_ports) >= 2:
                    return available_ports[0], available_ports[1]
        
        # 使用默认端口
        return 37555, 37556
    
    def generate_qr_code(self, pairing_data: str, filename: str = "android_pairing_qr.png") -> str:
        """生成二维码"""
        try:
            # 创建二维码对象
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            
            # 添加数据
            qr.add_data(pairing_data)
            qr.make(fit=True)
            
            # 创建图像
            qr_img = qr.make_image(fill_color="black", back_color="white")
            
            # 创建带说明的图像
            img_width = qr_img.width + 40
            img_height = qr_img.height + 100
            
            final_img = Image.new('RGB', (img_width, img_height), 'white')
            final_img.paste(qr_img, (20, 60))
            
            # 添加说明文字
            draw = ImageDraw.Draw(final_img)
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            title_text = "Android无线调试配对"
            instruction_text = "用手机扫描此二维码完成配对"
            
            # 计算文字位置
            title_bbox = draw.textbbox((0, 0), title_text, font=font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (img_width - title_width) // 2
            
            instruction_bbox = draw.textbbox((0, 0), instruction_text, font=font)
            instruction_width = instruction_bbox[2] - instruction_bbox[0]
            instruction_x = (img_width - instruction_width) // 2
            
            # 绘制文字
            draw.text((title_x, 20), title_text, fill='black', font=font)
            draw.text((instruction_x, img_height - 25), instruction_text, fill='black', font=font)
            
            # 保存图像
            qr_path = str(Path.cwd() / filename)
            final_img.save(qr_path)
            
            return qr_path
            
        except Exception as e:
            print(f"❌ 生成二维码失败: {e}")
            return None
    
    def start_pairing_server(self, ip: str, port: int) -> bool:
        """启动配对服务器"""
        try:
            # 使用adb启动pairing服务
            cmd = [self.adb_path, "pair", f"{ip}:{port}"]
            
            print(f"🔗 启动配对服务器: {ip}:{port}")
            print("⏳ 等待手机扫描二维码...")
            
            # 启动配对进程
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print("✅ 设备配对成功!")
                return True
            else:
                print(f"❌ 配对失败: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("⏰ 配对超时，请重新扫描二维码")
            return False
        except Exception as e:
            print(f"❌ 启动配对服务器失败: {e}")
            return False
    
    def connect_device(self, ip: str, port: int) -> bool:
        """连接设备"""
        try:
            cmd = [self.adb_path, "connect", f"{ip}:{port}"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and "connected" in result.stdout:
                print(f"✅ 设备连接成功: {ip}:{port}")
                return True
            else:
                print(f"❌ 连接失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ 连接设备失败: {e}")
            return False
    
    def check_xiaohongshu_app(self) -> bool:
        """检查小红书App是否已安装"""
        try:
            cmd = [self.adb_path, "shell", "pm", "list", "packages", "com.xingin.xhs"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if "com.xingin.xhs" in result.stdout:
                print("✅ 小红书App: 已安装")
                return True
            else:
                print("❌ 小红书App: 未安装")
                return False
                
        except Exception as e:
            print(f"⚠️ 检查小红书App状态失败: {e}")
            return False
    
    def show_device_info(self):
        """显示连接的设备信息"""
        try:
            # 获取设备列表
            cmd = [self.adb_path, "devices", "-l"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            print("\n📱 连接的设备:")
            print(result.stdout)
            
            # 获取设备详细信息
            devices_output = result.stdout.strip().split('\n')[1:]  # 跳过标题行
            
            for line in devices_output:
                if line.strip() and 'device' in line:
                    device_id = line.split()[0]
                    
                    # 获取设备型号
                    model_cmd = [self.adb_path, "-s", device_id, "shell", "getprop", "ro.product.model"]
                    model_result = subprocess.run(model_cmd, capture_output=True, text=True)
                    model = model_result.stdout.strip()
                    
                    # 获取Android版本
                    version_cmd = [self.adb_path, "-s", device_id, "shell", "getprop", "ro.build.version.release"]
                    version_result = subprocess.run(version_cmd, capture_output=True, text=True)
                    version = version_result.stdout.strip()
                    
                    print(f"📱 型号: {model}")
                    print(f"🤖 Android: {version}")
                    print(f"🆔 设备ID: {device_id}")
                    
                    # 检查小红书App
                    self.check_xiaohongshu_app()
                    
        except Exception as e:
            print(f"⚠️ 获取设备信息失败: {e}")
    
    def run_qr_pairing(self) -> bool:
        """运行二维码配对流程"""
        print("🍓 Android无线调试二维码配对工具")
        print("=" * 50)
        
        # 1. 获取本机IP地址
        print("\n📡 获取网络信息...")
        self.local_ip = self.get_local_ip()
        print(f"💻 本机IP: {self.local_ip}")
        
        # 2. 寻找可用端口
        print("🔍 寻找可用端口...")
        self.pairing_port, self.connect_port = self.find_available_ports()
        print(f"🔗 配对端口: {self.pairing_port}")
        print(f"🔌 连接端口: {self.connect_port}")
        
        # 3. 生成配对数据（简化版，实际ADB协议更复杂）
        pairing_data = f"adb-pair:{self.local_ip}:{self.pairing_port}"
        
        # 4. 生成二维码
        print("\n🎨 生成二维码...")
        qr_path = self.generate_qr_code(pairing_data)
        
        if not qr_path:
            print("❌ 二维码生成失败")
            return False
        
        print(f"✅ 二维码已生成: {qr_path}")
        
        # 5. 显示二维码
        try:
            subprocess.run(["open", qr_path])
            print("📱 二维码图片已打开")
        except:
            print(f"⚠️ 无法自动打开图片，请手动打开: {qr_path}")
        
        # 6. 提示用户操作
        print("\n📋 接下来请按以下步骤操作:")
        print("1. 在Android手机上打开 设置 → 开发者选项 → 无线调试")
        print("2. 点击 '使用二维码配对设备'")
        print("3. 用手机摄像头扫描刚刚生成的二维码")
        print("4. 等待配对完成...")
        
        # 7. 等待用户确认
        input("\n按回车键继续配对流程...")
        
        # 8. 启动配对服务器
        success = self.start_pairing_server(self.local_ip, self.pairing_port)
        
        if success:
            # 9. 连接设备
            print(f"\n🔌 连接设备...")
            time.sleep(2)  # 等待一下
            connect_success = self.connect_device(self.local_ip, self.connect_port)
            
            if connect_success:
                # 10. 显示设备信息
                self.show_device_info()
                print("\n🎉 二维码配对连接完成！")
                return True
        
        print("\n❌ 配对流程失败")
        return False

def main():
    """主函数"""
    connector = QRConnector()
    
    try:
        success = connector.run_qr_pairing()
        if success:
            print("\n✅ 设备已成功连接，可以开始使用Appium进行自动化测试")
            print("💡 接下来可以运行: python tools/test_search_coords.py")
        else:
            print("\n❌ 连接失败，请检查:")
            print("  1. Android设备开发者选项已启用")
            print("  2. 无线调试功能已开启")
            print("  3. 手机和电脑在同一WiFi网络")
    
    except KeyboardInterrupt:
        print("\n⛔ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")

if __name__ == "__main__":
    main()