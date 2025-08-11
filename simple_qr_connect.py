#!/usr/bin/env python3
"""
简化版Android无线调试二维码配对工具

使用系统工具生成二维码，无需额外依赖库
"""

import os
import sys
import socket
import subprocess
import time
from pathlib import Path

class SimpleQRConnector:
    """简化版Android二维码连接器"""
    
    def __init__(self):
        self.adb_path = "/Users/xiashishi/Library/Android/sdk/platform-tools/adb"
        
    def get_local_ip(self) -> str:
        """获取本机IP地址"""
        try:
            # 通过连接外部地址获取本机IP
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception as e:
            print(f"⚠️ 自动获取IP失败: {e}")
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
    
    def find_available_port(self) -> int:
        """寻找可用端口"""
        for port in range(37000, 38000):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    s.bind(('', port))
                    return port
            except OSError:
                continue
        return 37555  # 默认端口
    
    def generate_qr_url(self, ip: str, port: int) -> str:
        """生成二维码URL（使用在线服务）"""
        pairing_data = f"WIFI:T:nopass;S:adb-{ip}-{port};;"
        # 使用Google Chart API生成二维码
        qr_url = f"https://chart.googleapis.com/chart?chs=300x300&cht=qr&chl={pairing_data}"
        return qr_url
    
    def create_qr_html(self, ip: str, port: int) -> str:
        """创建包含二维码的HTML文件"""
        qr_url = self.generate_qr_url(ip, port)
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Android无线调试配对</title>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            text-align: center;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background: white;
            border-radius: 10px;
            padding: 30px;
            max-width: 500px;
            margin: 0 auto;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .qr-code {{
            margin: 20px 0;
        }}
        .info {{
            background: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin: 15px 0;
        }}
        .steps {{
            text-align: left;
            margin: 20px 0;
        }}
        .steps li {{
            margin: 8px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🍓 Android无线调试配对</h1>
        
        <div class="qr-code">
            <img src="{qr_url}" alt="配对二维码" />
        </div>
        
        <div class="info">
            <strong>配对信息</strong><br>
            IP地址: {ip}<br>
            端口: {port}
        </div>
        
        <div class="steps">
            <h3>📋 操作步骤:</h3>
            <ol>
                <li>在Android手机上打开 <strong>设置 → 开发者选项 → 无线调试</strong></li>
                <li>点击 <strong>"使用二维码配对设备"</strong></li>
                <li>用手机摄像头扫描上方的二维码</li>
                <li>等待配对完成</li>
            </ol>
        </div>
        
        <p><small>⚠️ 请确保手机和电脑在同一WiFi网络</small></p>
    </div>
</body>
</html>
"""
        
        html_path = Path.cwd() / "android_pairing.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return str(html_path)
    
    def wait_for_connection(self, ip: str, port: int, timeout: int = 60) -> bool:
        """等待设备连接"""
        print(f"⏳ 等待设备连接 (超时{timeout}秒)...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                # 检查设备是否已连接
                result = subprocess.run([self.adb_path, "devices"], 
                                      capture_output=True, text=True, timeout=5)
                
                if f"{ip}:{port}" in result.stdout and "device" in result.stdout:
                    print("✅ 设备已连接!")
                    return True
                    
            except subprocess.TimeoutExpired:
                pass
            except Exception as e:
                print(f"⚠️ 检查连接状态时出错: {e}")
            
            time.sleep(2)
            print(".", end="", flush=True)
        
        print(f"\n⏰ 等待超时，未检测到设备连接")
        return False
    
    def connect_device(self, ip: str, port: int) -> bool:
        """连接设备"""
        try:
            cmd = [self.adb_path, "connect", f"{ip}:{port}"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                if "connected" in result.stdout:
                    print(f"✅ 设备连接成功: {ip}:{port}")
                    return True
                elif "already connected" in result.stdout:
                    print(f"✅ 设备已经连接: {ip}:{port}")
                    return True
            
            print(f"❌ 连接失败: {result.stdout} {result.stderr}")
            return False
                
        except Exception as e:
            print(f"❌ 连接设备失败: {e}")
            return False
    
    def show_device_info(self):
        """显示设备信息"""
        try:
            print("\n📱 检查连接状态...")
            result = subprocess.run([self.adb_path, "devices", "-l"], 
                                  capture_output=True, text=True)
            print(result.stdout)
            
            # 检查小红书App
            try:
                xhs_check = subprocess.run([self.adb_path, "shell", "pm", "list", "packages", "com.xingin.xhs"],
                                         capture_output=True, text=True)
                if "com.xingin.xhs" in xhs_check.stdout:
                    print("✅ 小红书App: 已安装")
                else:
                    print("❌ 小红书App: 未安装")
            except:
                print("⚠️ 无法检查小红书App状态")
                
        except Exception as e:
            print(f"⚠️ 获取设备信息失败: {e}")
    
    def run_simple_pairing(self) -> bool:
        """运行简化版配对流程"""
        print("🍓 简化版Android无线调试配对工具")
        print("=" * 50)
        
        # 1. 获取网络信息
        print("\n📡 获取网络信息...")
        local_ip = self.get_local_ip()
        port = self.find_available_port()
        
        print(f"💻 本机IP: {local_ip}")
        print(f"🔗 使用端口: {port}")
        
        # 2. 生成二维码HTML页面
        print("\n🎨 生成二维码页面...")
        html_path = self.create_qr_html(local_ip, port)
        print(f"✅ 配对页面已生成: {html_path}")
        
        # 3. 打开二维码页面
        try:
            subprocess.run(["open", html_path])
            print("🌐 配对页面已在浏览器中打开")
        except:
            print(f"⚠️ 请手动打开: {html_path}")
        
        # 4. 用户操作提示
        print(f"\n📋 请按以下步骤操作:")
        print(f"1. 确保Android手机已开启 开发者选项 → 无线调试")
        print(f"2. 在手机上点击 '使用二维码配对设备'")
        print(f"3. 扫描浏览器中显示的二维码")
        print(f"4. 配对成功后，设备会自动连接")
        
        input("\n按回车键开始检测设备连接...")
        
        # 5. 等待连接
        connected = self.wait_for_connection(local_ip, port)
        
        if not connected:
            # 尝试手动连接
            print(f"\n🔌 尝试手动连接...")
            connected = self.connect_device(local_ip, port)
        
        if connected:
            # 6. 显示设备信息
            self.show_device_info()
            print("\n🎉 简化版配对连接完成！")
            return True
        else:
            print(f"\n❌ 配对失败")
            print(f"💡 建议:")
            print(f"  1. 检查手机无线调试是否开启")
            print(f"  2. 确认手机和电脑在同一WiFi")
            print(f"  3. 尝试重新扫描二维码")
            return False

def main():
    """主函数"""
    connector = SimpleQRConnector()
    
    try:
        success = connector.run_simple_pairing()
        if success:
            print("\n✅ 设备连接成功！")
            print("💡 接下来可以:")
            print("  1. 启动Appium服务: appium --address 127.0.0.1 --port 4723")
            print("  2. 运行坐标测试: python tools/test_search_coords.py")
        else:
            print("\n❌ 连接失败，请重试或使用手动配对")
            
    except KeyboardInterrupt:
        print("\n⛔ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")

if __name__ == "__main__":
    main()