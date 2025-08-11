#!/usr/bin/env python3
"""
终极版Android无线调试二维码配对工具

集成了多种二维码格式和生成方式
提供最佳的用户体验和成功率
"""

import os
import sys
import socket
import subprocess
import time
import json
import base64
import urllib.parse
from pathlib import Path

class UltimateQRConnector:
    """终极版Android二维码连接器"""
    
    def __init__(self):
        self.adb_path = "/Users/xiashishi/Library/Android/sdk/platform-tools/adb"
        self.formats = []
    
    def get_local_ip(self) -> str:
        """获取本机IP地址"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception:
            return input("请输入本机IP地址: ").strip()
    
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
        return 37555
    
    def generate_pairing_formats(self, ip: str, port: int) -> list:
        """生成多种配对数据格式"""
        
        formats = []
        
        # 格式1: 简单IP:端口 (最常用)
        formats.append({
            "name": "简单格式",
            "data": f"{ip}:{port}",
            "description": "最简单的IP:端口格式，适合大多数情况"
        })
        
        # 格式2: 完整地址格式
        formats.append({
            "name": "完整地址",
            "data": f"tcp://{ip}:{port}",
            "description": "TCP协议格式，某些设备可能需要"
        })
        
        # 格式3: ADB专用格式
        formats.append({
            "name": "ADB协议",
            "data": f"adb://{ip}:{port}",
            "description": "ADB专用协议格式"
        })
        
        # 格式4: Android调试格式
        formats.append({
            "name": "Android调试",
            "data": f"android-debug://{ip}:{port}",
            "description": "Android官方调试格式"
        })
        
        # 格式5: 服务发现格式
        service_data = {
            "service": "_adb-tls-pairing._tcp",
            "host": ip,
            "port": port,
            "type": "adb_pairing"
        }
        formats.append({
            "name": "服务发现",
            "data": json.dumps(service_data, separators=(',', ':')),
            "description": "基于mDNS服务发现的格式"
        })
        
        self.formats = formats
        return formats
    
    def create_ultimate_html(self, ip: str, port: int) -> str:
        """创建终极版HTML配对页面"""
        
        formats = self.generate_pairing_formats(ip, port)
        
        # 生成每个格式的二维码HTML
        qr_sections = []
        
        for i, fmt in enumerate(formats, 1):
            encoded_data = urllib.parse.quote(fmt["data"])
            
            section_html = f'''
            <div class="format-section" id="format{i}">
                <h3>格式 {i}: {fmt["name"]}</h3>
                <p class="description">{fmt["description"]}</p>
                
                <div class="qr-options">
                    <div class="qr-option">
                        <h4>Google Chart API</h4>
                        <img src="https://chart.googleapis.com/chart?chs=200x200&cht=qr&chl={encoded_data}" 
                             alt="Google二维码" class="qr-image" 
                             onerror="this.parentElement.style.display='none'" />
                    </div>
                    
                    <div class="qr-option">
                        <h4>QR Server API</h4>
                        <img src="https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={encoded_data}" 
                             alt="QR Server二维码" class="qr-image"
                             onerror="this.parentElement.style.display='none'" />
                    </div>
                    
                    <div class="qr-option">
                        <h4>Quick Chart API</h4>
                        <img src="https://quickchart.io/qr?text={encoded_data}&size=200" 
                             alt="Quick Chart二维码" class="qr-image"
                             onerror="this.parentElement.style.display='none'" />
                    </div>
                </div>
                
                <div class="data-info">
                    <h4>配对数据:</h4>
                    <code>{fmt["data"]}</code>
                </div>
            </div>
            '''
            qr_sections.append(section_html)
        
        html_content = f'''
<!DOCTYPE html>
<html>
<head>
    <title>🍓 Android无线调试配对 - 终极版</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 30px;
            color: #333;
        }}
        
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }}
        
        .header p {{
            margin: 10px 0;
            color: #666;
            font-size: 1.1em;
        }}
        
        .connection-info {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 30px;
            text-align: center;
        }}
        
        .connection-info h3 {{
            margin-top: 0;
        }}
        
        .connection-details {{
            display: flex;
            justify-content: space-around;
            margin-top: 15px;
        }}
        
        .connection-details div {{
            text-align: center;
        }}
        
        .format-section {{
            border: 2px solid #e3f2fd;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 25px;
            background: #fafafa;
        }}
        
        .format-section h3 {{
            color: #1976d2;
            margin-top: 0;
            font-size: 1.4em;
        }}
        
        .description {{
            color: #666;
            font-style: italic;
            margin-bottom: 20px;
        }}
        
        .qr-options {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        
        .qr-option {{
            text-align: center;
            padding: 15px;
            background: white;
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }}
        
        .qr-option h4 {{
            margin: 0 0 15px 0;
            color: #333;
            font-size: 0.9em;
        }}
        
        .qr-image {{
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 8px;
        }}
        
        .data-info {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
        }}
        
        .data-info h4 {{
            margin: 0 0 10px 0;
            color: #495057;
        }}
        
        .data-info code {{
            background: #e9ecef;
            padding: 8px 12px;
            border-radius: 4px;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 0.9em;
            word-break: break-all;
            display: block;
        }}
        
        .instructions {{
            background: #e8f5e8;
            border: 1px solid #c3e6c3;
            border-radius: 10px;
            padding: 20px;
            margin: 30px 0;
        }}
        
        .instructions h3 {{
            color: #2e7d32;
            margin-top: 0;
        }}
        
        .instructions ol {{
            margin: 15px 0;
            padding-left: 20px;
        }}
        
        .instructions li {{
            margin: 8px 0;
            line-height: 1.5;
        }}
        
        .tips {{
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 10px;
            padding: 20px;
            margin: 20px 0;
        }}
        
        .tips h3 {{
            color: #856404;
            margin-top: 0;
        }}
        
        .format-selector {{
            text-align: center;
            margin: 20px 0;
        }}
        
        .format-btn {{
            background: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            margin: 5px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s ease;
        }}
        
        .format-btn:hover {{
            background: #5a67d8;
            transform: translateY(-2px);
        }}
        
        .format-btn.active {{
            background: #764ba2;
        }}
        
        @media (max-width: 768px) {{
            .container {{ padding: 20px; }}
            .qr-options {{ grid-template-columns: 1fr; }}
            .connection-details {{ flex-direction: column; gap: 10px; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🍓 Android无线调试配对</h1>
            <p>终极版 - 多格式支持，确保成功连接</p>
        </div>
        
        <div class="connection-info">
            <h3>📡 连接信息</h3>
            <div class="connection-details">
                <div>
                    <strong>IP地址</strong><br>
                    {ip}
                </div>
                <div>
                    <strong>端口</strong><br>
                    {port}
                </div>
                <div>
                    <strong>完整地址</strong><br>
                    {ip}:{port}
                </div>
            </div>
        </div>
        
        <div class="format-selector">
            <p><strong>快速导航:</strong></p>
            {"".join([f'<button class="format-btn" onclick="scrollToFormat({i})">{fmt["name"]}</button>' for i, fmt in enumerate(formats, 1)])}
        </div>
        
        <div class="instructions">
            <h3>📋 配对步骤</h3>
            <ol>
                <li>在Android手机上打开 <strong>设置 → 开发者选项 → 无线调试</strong></li>
                <li>确保无线调试功能已<strong>开启</strong></li>
                <li>点击 <strong>"使用二维码配对设备"</strong></li>
                <li>从下方选择一个格式，扫描对应的二维码</li>
                <li>如果第一个格式不工作，尝试其他格式</li>
                <li>配对成功后，返回此页面确认连接状态</li>
            </ol>
        </div>
        
        {"".join(qr_sections)}
        
        <div class="tips">
            <h3>💡 使用技巧</h3>
            <ul>
                <li><strong>推荐顺序:</strong> 先尝试"简单格式"，再尝试其他格式</li>
                <li><strong>网络要求:</strong> 确保手机和电脑在同一WiFi网络</li>
                <li><strong>多个API:</strong> 如果一个二维码服务无法访问，尝试同格式的其他API</li>
                <li><strong>配对超时:</strong> 如果配对失败，重新生成配对码并刷新此页面</li>
                <li><strong>手动备选:</strong> 二维码都无法使用时，可以使用手动配对码方式</li>
            </ul>
        </div>
        
        <div style="text-align: center; margin-top: 30px;">
            <button onclick="window.location.reload()" style="padding: 15px 30px; font-size: 16px; background: #28a745; color: white; border: none; border-radius: 25px; cursor: pointer;">
                🔄 刷新页面
            </button>
        </div>
        
        <div style="text-align: center; margin-top: 20px; color: #666; font-size: 12px;">
            <p>Android无线调试配对工具 - 如遇问题请查看项目文档</p>
        </div>
    </div>
    
    <script>
        function scrollToFormat(formatNum) {{
            const element = document.getElementById('format' + formatNum);
            if (element) {{
                element.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                
                // 高亮显示
                element.style.border = '3px solid #ff9800';
                setTimeout(() => {{
                    element.style.border = '2px solid #e3f2fd';
                }}, 2000);
            }}
        }}
        
        // 简单的网络状态检测
        function checkNetworkStatus() {{
            const images = document.querySelectorAll('.qr-image');
            let loadedCount = 0;
            
            images.forEach(img => {{
                img.onload = () => loadedCount++;
                img.onerror = () => {{
                    img.parentElement.style.opacity = '0.5';
                    img.parentElement.innerHTML += '<p style="color: red; font-size: 12px;">⚠️ 服务不可用</p>';
                }};
            }});
        }}
        
        // 页面加载完成后执行
        window.addEventListener('load', checkNetworkStatus);
    </script>
</body>
</html>
'''
        
        html_path = Path.cwd() / "ultimate_android_pairing.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return str(html_path)
    
    def run_ultimate_pairing(self) -> bool:
        """运行终极版配对流程"""
        print("🍓 终极版Android无线调试配对工具")
        print("=" * 60)
        print("✨ 特性：多格式支持 | 多API备选 | 智能检测 | 美观界面")
        print("=" * 60)
        
        # 1. 获取网络信息
        print("\n📡 获取网络信息...")
        ip = self.get_local_ip()
        port = self.find_available_port()
        
        print(f"💻 本机IP地址: {ip}")
        print(f"🔗 使用端口: {port}")
        
        # 2. 生成多种配对格式
        print(f"\n🎨 生成多种配对格式...")
        formats = self.generate_pairing_formats(ip, port)
        
        for i, fmt in enumerate(formats, 1):
            print(f"   {i}. {fmt['name']}: {fmt['data']}")
        
        # 3. 创建终极版HTML页面
        print(f"\n🌐 创建终极版配对页面...")
        html_path = self.create_ultimate_html(ip, port)
        print(f"✅ 配对页面已生成: {html_path}")
        
        # 4. 打开配对页面
        try:
            subprocess.run(["open", html_path])
            print("🌐 配对页面已在浏览器中打开")
        except:
            print(f"⚠️ 请手动打开: {html_path}")
        
        # 5. 用户指引
        print(f"\n📱 接下来的操作:")
        print(f"1. 在浏览器中查看配对页面")
        print(f"2. 页面包含{len(formats)}种不同的配对格式")
        print(f"3. 每种格式提供3个不同的二维码API")
        print(f"4. 从'简单格式'开始，逐个尝试扫描")
        print(f"5. 找到能成功配对的格式后记录下来")
        
        input(f"\n⏳ 完成配对后，按回车键继续检测连接...")
        
        # 6. 检测连接状态
        return self._detect_connection_with_retry(ip, port)
    
    def _detect_connection_with_retry(self, ip: str, port: int) -> bool:
        """智能检测连接状态"""
        print(f"\n🔍 智能检测设备连接...")
        
        # 检测策略：多种方式检测
        strategies = [
            (f"{ip}:{port}", "完整地址匹配"),
            (ip, "IP地址匹配"),  
            ("device", "任何设备连接"),
        ]
        
        for attempt in range(3):
            print(f"\n第 {attempt + 1} 轮检测:")
            
            try:
                result = subprocess.run([self.adb_path, "devices", "-l"], 
                                      capture_output=True, text=True, timeout=5)
                
                print(f"📋 当前连接的设备:")
                print(result.stdout)
                
                # 检查各种匹配策略
                for pattern, description in strategies:
                    if pattern in result.stdout and "device" in result.stdout:
                        print(f"✅ 发现匹配: {description}")
                        return True
                
                # 尝试主动连接
                print(f"🔌 尝试主动连接 {ip}:{port}...")
                connect_result = subprocess.run([self.adb_path, "connect", f"{ip}:{port}"],
                                              capture_output=True, text=True, timeout=10)
                
                if "connected" in connect_result.stdout.lower():
                    print(f"✅ 主动连接成功!")
                    return True
                elif "already connected" in connect_result.stdout.lower():
                    print(f"✅ 设备已经连接!")
                    return True
                else:
                    print(f"⚠️ 连接响应: {connect_result.stdout.strip()}")
                
            except Exception as e:
                print(f"⚠️ 检测过程出错: {e}")
            
            if attempt < 2:  # 不是最后一次
                print("⏳ 等待10秒后重试...")
                time.sleep(10)
        
        print("❌ 未检测到设备连接")
        return False

def main():
    """主函数"""
    connector = UltimateQRConnector()
    
    try:
        success = connector.run_ultimate_pairing()
        
        if success:
            print(f"\n🎉 设备连接成功!")
            print(f"✅ 可以开始使用ADB命令进行自动化操作")
            
            # 检查小红书应用
            try:
                xhs_check = subprocess.run([connector.adb_path, "shell", "pm", "list", "packages", "com.xingin.xhs"],
                                         capture_output=True, text=True, timeout=10)
                if "com.xingin.xhs" in xhs_check.stdout:
                    print("✅ 小红书App已安装，可以开始测试")
                    
                    print(f"\n🚀 接下来可以:")
                    print(f"  1. 启动Appium服务: appium --address 127.0.0.1 --port 4723")
                    print(f"  2. 运行坐标调试: python tools/test_search_coords.py")
                else:
                    print("⚠️ 小红书App未安装，请先安装应用")
                    
            except Exception as e:
                print(f"⚠️ 检查小红书App状态失败: {e}")
                
        else:
            print(f"\n❌ 设备连接失败")
            print(f"\n🔧 故障排除建议:")
            print(f"  1. 确认Android手机已启用开发者选项")
            print(f"  2. 确认无线调试功能已开启")
            print(f"  3. 尝试不同的配对格式和二维码")
            print(f"  4. 检查防火墙设置")
            print(f"  5. 确保设备在同一WiFi网络")
            print(f"  6. 重启手机的无线调试功能")
            
    except KeyboardInterrupt:
        print(f"\n⛔ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")

if __name__ == "__main__":
    main()