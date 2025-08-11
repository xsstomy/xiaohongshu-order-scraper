#!/usr/bin/env python3
"""
修复版Android无线调试二维码配对工具

使用本地二维码生成，无需依赖外部API
支持多种配对数据格式
"""

import os
import sys
import socket
import subprocess
import time
import json
import base64
from pathlib import Path

class FixedQRConnector:
    """修复版Android二维码连接器"""
    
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
    
    def generate_local_qr(self, pairing_data: str, filename: str = "adb_pairing_qr.png") -> str:
        """使用本地库生成二维码"""
        try:
            # 方法1: 尝试使用Python qrcode库
            return self._generate_with_python_qrcode(pairing_data, filename)
        except ImportError:
            try:
                # 方法2: 尝试使用系统命令生成
                return self._generate_with_system_tools(pairing_data, filename)
            except:
                # 方法3: 创建文本二维码
                return self._generate_text_qr(pairing_data, filename)
    
    def _generate_with_python_qrcode(self, data: str, filename: str) -> str:
        """使用Python qrcode库生成"""
        try:
            import qrcode
            from PIL import Image, ImageDraw, ImageFont
            
            # 创建二维码
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            # 生成基础二维码图像
            qr_img = qr.make_image(fill_color="black", back_color="white")
            
            # 创建带说明的图像
            img_width = qr_img.width + 60
            img_height = qr_img.height + 150
            
            final_img = Image.new('RGB', (img_width, img_height), 'white')
            final_img.paste(qr_img, (30, 100))
            
            # 添加说明文字
            draw = ImageDraw.Draw(final_img)
            try:
                font_title = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 20)
                font_normal = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 14)
            except:
                font_title = ImageFont.load_default()
                font_normal = ImageFont.load_default()
            
            # 标题
            title_text = "Android无线调试配对"
            title_bbox = draw.textbbox((0, 0), title_text, font=font_title)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (img_width - title_width) // 2
            draw.text((title_x, 20), title_text, fill='black', font=font_title)
            
            # 说明文字
            instruction_text = "用手机扫描此二维码完成配对"
            instruction_bbox = draw.textbbox((0, 0), instruction_text, font=font_normal)
            instruction_width = instruction_bbox[2] - instruction_bbox[0]
            instruction_x = (img_width - instruction_width) // 2
            draw.text((instruction_x, 50), instruction_text, fill='black', font=font_normal)
            
            # 底部提示
            bottom_text = "请确保设备在同一WiFi网络"
            bottom_bbox = draw.textbbox((0, 0), bottom_text, font=font_normal)
            bottom_width = bottom_bbox[2] - bottom_bbox[0]
            bottom_x = (img_width - bottom_width) // 2
            draw.text((bottom_x, img_height - 30), bottom_text, fill='gray', font=font_normal)
            
            # 保存图像
            qr_path = str(Path.cwd() / filename)
            final_img.save(qr_path)
            print(f"✅ 使用Python库生成二维码: {filename}")
            
            return qr_path
            
        except ImportError:
            raise ImportError("qrcode库不可用")
        except Exception as e:
            print(f"❌ Python库生成失败: {e}")
            raise
    
    def _generate_with_system_tools(self, data: str, filename: str) -> str:
        """使用系统工具生成二维码"""
        try:
            # 尝试使用brew安装的qrencode
            qr_path = str(Path.cwd() / filename)
            cmd = ["qrencode", "-o", qr_path, "-s", "8", data]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"✅ 使用系统工具生成二维码: {filename}")
                return qr_path
            else:
                raise Exception(f"qrencode failed: {result.stderr}")
                
        except FileNotFoundError:
            print("⚠️ qrencode未安装，可以运行: brew install qrencode")
            raise
        except Exception as e:
            print(f"❌ 系统工具生成失败: {e}")
            raise
    
    def _generate_text_qr(self, data: str, filename: str) -> str:
        """生成文本格式的"二维码"信息"""
        text_content = f"""
╔════════════════════════════════════════╗
║          Android无线调试配对            ║
╠════════════════════════════════════════╣
║                                        ║
║  ❌ 二维码生成失败                      ║
║                                        ║
║  📋 请手动配对:                        ║
║                                        ║
║  配对数据: {data[:30]}...                ║
║                                        ║
║  💡 建议安装二维码库:                   ║
║     pip install qrcode[pil]            ║
║                                        ║
╚════════════════════════════════════════╝
        """
        
        text_path = str(Path.cwd() / filename.replace('.png', '.txt'))
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(text_content)
            
        print(f"⚠️ 生成文本配对信息: {text_path}")
        return text_path
    
    def create_enhanced_html(self, ip: str, port: int, qr_image_path: str = None) -> str:
        """创建增强版HTML配对页面"""
        
        # 如果有本地二维码图像，转换为base64
        qr_img_tag = ""
        if qr_image_path and Path(qr_image_path).exists():
            try:
                if qr_image_path.endswith('.png'):
                    import base64
                    with open(qr_image_path, 'rb') as f:
                        img_data = base64.b64encode(f.read()).decode()
                    qr_img_tag = f'<img src="data:image/png;base64,{img_data}" alt="配对二维码" style="max-width: 300px;" />'
                else:
                    # 文本文件的情况
                    with open(qr_image_path, 'r', encoding='utf-8') as f:
                        text_content = f.read()
                    qr_img_tag = f'<pre style="font-family: monospace; font-size: 12px; background: #f5f5f5; padding: 20px; border-radius: 5px;">{text_content}</pre>'
            except Exception as e:
                print(f"⚠️ 读取二维码文件失败: {e}")
                
        # 如果没有本地图像，提供多个在线服务选项
        if not qr_img_tag:
            pairing_data = f"{ip}:{port}"
            qr_img_tag = f"""
            <div class="qr-options">
                <p><strong>二维码生成选项:</strong></p>
                <div style="margin: 10px 0;">
                    <p>方案1 - Google Chart API:</p>
                    <img src="https://chart.googleapis.com/chart?chs=200x200&cht=qr&chl={pairing_data}" 
                         alt="Google二维码" style="border: 1px solid #ccc;" 
                         onerror="this.style.display='none'" />
                </div>
                <div style="margin: 10px 0;">
                    <p>方案2 - QR Server API:</p>
                    <img src="https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={pairing_data}" 
                         alt="QR Server二维码" style="border: 1px solid #ccc;" 
                         onerror="this.style.display='none'" />
                </div>
                <div style="margin: 10px 0;">
                    <p>方案3 - 手动配对:</p>
                    <div style="background: #ffffcc; padding: 15px; border-radius: 5px; font-family: monospace;">
                        IP地址: {ip}<br>
                        端口: {port}<br>
                        配对命令: adb pair {ip}:{port}
                    </div>
                </div>
            </div>
            """
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Android无线调试配对 - 增强版</title>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            text-align: center;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            margin: 0;
        }}
        .container {{
            background: white;
            border-radius: 15px;
            padding: 40px;
            max-width: 600px;
            margin: 0 auto;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            position: relative;
            top: 50%;
            transform: translateY(-50%);
        }}
        .header {{
            color: #333;
            margin-bottom: 30px;
        }}
        .qr-section {{
            margin: 30px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
        }}
        .info {{
            background: #e3f2fd;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
            border-left: 5px solid #2196f3;
        }}
        .steps {{
            text-align: left;
            margin: 25px 0;
            background: #f0f8ff;
            padding: 20px;
            border-radius: 10px;
        }}
        .steps li {{
            margin: 12px 0;
            padding: 5px 0;
        }}
        .steps strong {{
            color: #1976d2;
        }}
        .warning {{
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 5px;
            padding: 15px;
            margin: 20px 0;
            color: #856404;
        }}
        .success-indicator {{
            display: none;
            background: #d4edda;
            border: 1px solid #c3e6cb;
            border-radius: 5px;
            padding: 15px;
            margin: 20px 0;
            color: #155724;
        }}
        .qr-options div {{
            margin: 15px 0;
            padding: 10px;
            background: #f8f9fa;
            border-radius: 5px;
        }}
        .btn {{
            background: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin: 10px 5px;
        }}
        .btn:hover {{
            background: #45a049;
        }}
        .btn-secondary {{
            background: #6c757d;
        }}
        .btn-secondary:hover {{
            background: #5a6268;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🍓 Android无线调试配对</h1>
            <p style="color: #666; font-size: 16px;">增强版 - 多种连接方式</p>
        </div>
        
        <div class="qr-section">
            {qr_img_tag}
        </div>
        
        <div class="info">
            <strong>📡 配对信息</strong><br><br>
            <strong>IP地址:</strong> {ip}<br>
            <strong>端口:</strong> {port}<br>
            <strong>完整地址:</strong> {ip}:{port}
        </div>
        
        <div class="steps">
            <h3>📋 配对步骤:</h3>
            <ol>
                <li>在Android手机上打开 <strong>设置 → 开发者选项 → 无线调试</strong></li>
                <li>确保无线调试功能已<strong>开启</strong></li>
                <li>点击 <strong>"使用二维码配对设备"</strong></li>
                <li>用手机摄像头扫描上方的二维码</li>
                <li>如果二维码不可用，选择 <strong>"使用配对码配对设备"</strong></li>
                <li>手动输入IP地址 <code>{ip}:{port}</code> 和配对码</li>
                <li>等待配对完成，看到"配对成功"提示</li>
            </ol>
        </div>
        
        <div class="warning">
            <strong>⚠️ 重要提示:</strong><br>
            • 确保手机和电脑连接到同一WiFi网络<br>
            • 如果配对失败，请检查防火墙设置<br>
            • 配对码有时效性，过期请重新生成<br>
            • 首次配对需要在手机上确认授权
        </div>
        
        <div class="success-indicator" id="successMsg">
            <strong>✅ 连接成功!</strong><br>
            设备已成功配对，可以开始使用ADB命令了。
        </div>
        
        <div style="margin-top: 30px;">
            <button class="btn" onclick="window.location.reload()">🔄 刷新页面</button>
            <button class="btn btn-secondary" onclick="window.close()">❌ 关闭窗口</button>
        </div>
        
        <div style="margin-top: 20px; font-size: 12px; color: #999;">
            <p>💡 如果遇到问题，请参考项目文档或重新运行配对脚本</p>
        </div>
    </div>
    
    <script>
        // 简单的连接状态检测(可选)
        function checkConnection() {{
            // 这里可以添加AJAX检测逻辑
            console.log("检查连接状态...");
        }}
        
        // 每30秒检查一次连接状态
        // setInterval(checkConnection, 30000);
    </script>
</body>
</html>
"""
        
        html_path = Path.cwd() / "enhanced_android_pairing.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return str(html_path)
    
    def run_fixed_pairing(self) -> bool:
        """运行修复版配对流程"""
        print("🍓 修复版Android无线调试配对工具")
        print("=" * 50)
        
        # 1. 获取网络信息
        print("\n📡 获取网络信息...")
        local_ip = self.get_local_ip()
        port = self.find_available_port()
        
        print(f"💻 本机IP: {local_ip}")
        print(f"🔗 使用端口: {port}")
        
        # 2. 尝试生成本地二维码
        print("\n🎨 生成配对二维码...")
        pairing_data = f"{local_ip}:{port}"
        
        qr_image_path = None
        try:
            qr_image_path = self.generate_local_qr(pairing_data, "adb_pairing_qr.png")
            print(f"✅ 二维码生成成功")
        except Exception as e:
            print(f"⚠️ 本地二维码生成失败: {e}")
            print("💡 将使用在线服务和手动配对方案")
        
        # 3. 创建增强版HTML页面
        print("\n🌐 创建配对页面...")
        html_path = self.create_enhanced_html(local_ip, port, qr_image_path)
        print(f"✅ 配对页面已生成: {html_path}")
        
        # 4. 打开配对页面
        try:
            subprocess.run(["open", html_path])
            print("🌐 配对页面已在浏览器中打开")
        except:
            print(f"⚠️ 请手动打开: {html_path}")
        
        # 5. 用户操作提示
        print(f"\n📋 接下来的操作:")
        print(f"1. 在浏览器中查看配对页面")
        print(f"2. 在Android手机上开启无线调试")
        print(f"3. 选择二维码配对或手动配对")
        print(f"4. 完成配对后设备将自动连接")
        
        input("\n按回车键开始检测设备连接...")
        
        # 6. 等待和检测连接
        return self._wait_and_detect_connection(local_ip, port)
    
    def _wait_and_detect_connection(self, ip: str, port: int, timeout: int = 120) -> bool:
        """等待并检测设备连接"""
        print(f"⏳ 等待设备连接 (超时{timeout}秒)...")
        print("💡 提示：配对成功后，设备会自动连接")
        
        start_time = time.time()
        check_interval = 3
        
        while time.time() - start_time < timeout:
            try:
                # 检查设备是否已连接
                result = subprocess.run([self.adb_path, "devices"], 
                                      capture_output=True, text=True, timeout=5)
                
                # 查找匹配的设备
                lines = result.stdout.strip().split('\n')[1:]
                for line in lines:
                    if line.strip() and 'device' in line:
                        device_id = line.split()[0]
                        if ip in device_id or f"{ip}:{port}" == device_id:
                            print(f"\n✅ 设备已连接: {device_id}")
                            return True
                
                # 尝试主动连接
                if int(time.time() - start_time) % 20 == 0:  # 每20秒尝试一次
                    print(f"\n🔌 尝试主动连接...")
                    connect_result = subprocess.run([self.adb_path, "connect", f"{ip}:{port}"],
                                                  capture_output=True, text=True, timeout=10)
                    if "connected" in connect_result.stdout:
                        print(f"✅ 主动连接成功!")
                        return True
                
            except subprocess.TimeoutExpired:
                pass
            except Exception as e:
                print(f"⚠️ 检查连接时出错: {e}")
            
            time.sleep(check_interval)
            print(".", end="", flush=True)
        
        print(f"\n⏰ 等待超时")
        return False

def main():
    """主函数"""
    connector = FixedQRConnector()
    
    try:
        success = connector.run_fixed_pairing()
        
        if success:
            print(f"\n🎉 设备连接成功!")
            
            # 显示设备信息
            try:
                devices_result = subprocess.run([connector.adb_path, "devices", "-l"],
                                              capture_output=True, text=True)
                print(f"\n📱 连接的设备:")
                print(devices_result.stdout)
                
                # 检查小红书App
                xhs_result = subprocess.run([connector.adb_path, "shell", "pm", "list", "packages", "com.xingin.xhs"],
                                          capture_output=True, text=True)
                if "com.xingin.xhs" in xhs_result.stdout:
                    print("✅ 小红书App: 已安装")
                else:
                    print("❌ 小红书App: 未安装")
            except:
                print("⚠️ 获取设备详细信息失败")
            
            print(f"\n💡 接下来可以:")
            print(f"  1. 启动Appium: appium --address 127.0.0.1 --port 4723")
            print(f"  2. 运行坐标测试: python tools/test_search_coords.py")
            
        else:
            print(f"\n❌ 设备配对失败")
            print(f"💡 故障排除:")
            print(f"  1. 确认手机已开启开发者选项和无线调试")
            print(f"  2. 检查手机和电脑是否在同一WiFi网络")
            print(f"  3. 尝试重启手机的无线调试功能")
            print(f"  4. 检查防火墙是否阻止了连接")
            
    except KeyboardInterrupt:
        print(f"\n⛔ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")

if __name__ == "__main__":
    main()