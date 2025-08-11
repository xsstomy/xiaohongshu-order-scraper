#!/usr/bin/env python3
"""
Android ADB配对二维码格式研究

研究Android官方的ADB无线调试配对二维码格式
"""

import json
import base64
import hashlib
import time

class ADBQRResearch:
    """ADB二维码格式研究"""
    
    def __init__(self):
        pass
    
    def research_qr_formats(self, ip: str, port: int):
        """研究各种可能的二维码格式"""
        
        print("🔬 Android ADB配对二维码格式研究")
        print("=" * 50)
        
        formats = []
        
        # 格式1: 简单IP:端口格式
        format1 = f"{ip}:{port}"
        formats.append(("简单格式", format1))
        
        # 格式2: ADB协议格式
        format2 = f"adb://{ip}:{port}"
        formats.append(("ADB协议格式", format2))
        
        # 格式3: Android调试格式
        format3 = f"android-debug://{ip}:{port}"
        formats.append(("Android调试格式", format3))
        
        # 格式4: 基于WiFi配置的格式
        format4 = f"WIFI:T:nopass;S:adb-{ip.replace('.', '-')}-{port};;"
        formats.append(("WiFi配置格式", format4))
        
        # 格式5: JSON格式
        format5_data = {
            "service": "adb",
            "ip": ip,
            "port": port,
            "timestamp": int(time.time())
        }
        format5 = json.dumps(format5_data)
        formats.append(("JSON格式", format5))
        
        # 格式6: Base64编码格式
        format6_raw = f"adb:{ip}:{port}:{int(time.time())}"
        format6 = base64.b64encode(format6_raw.encode()).decode()
        formats.append(("Base64编码格式", format6))
        
        # 格式7: 模拟Android官方格式
        # 根据Android源码分析，可能包含更多元数据
        format7_data = {
            "type": "adb_pairing",
            "version": "1.0",
            "host": ip,
            "port": port,
            "service_name": "_adb-tls-pairing._tcp",
            "fingerprint": self._generate_fake_fingerprint()
        }
        format7 = json.dumps(format7_data, separators=(',', ':'))
        formats.append(("Android官方格式模拟", format7))
        
        # 显示所有格式
        for i, (name, data) in enumerate(formats, 1):
            print(f"\n{i}. {name}:")
            print(f"   数据: {data}")
            print(f"   长度: {len(data)} 字符")
            
            # 生成建议的二维码尺寸
            if len(data) < 50:
                size = "150x150"
            elif len(data) < 100:
                size = "200x200"
            else:
                size = "250x250"
            print(f"   建议尺寸: {size}")
        
        return formats
    
    def _generate_fake_fingerprint(self) -> str:
        """生成模拟指纹"""
        import random
        import string
        
        # 生成类似真实指纹的字符串
        chars = string.ascii_uppercase + string.digits
        fingerprint = ''.join(random.choices(chars, k=32))
        
        # 格式化为常见的指纹格式
        formatted = ':'.join([fingerprint[i:i+2] for i in range(0, len(fingerprint), 2)])
        return formatted
    
    def test_qr_generation_with_formats(self, ip: str, port: int):
        """使用不同格式测试二维码生成"""
        
        formats = self.research_qr_formats(ip, port)
        
        print(f"\n🎨 测试二维码生成...")
        
        success_count = 0
        
        for i, (name, data) in enumerate(formats, 1):
            try:
                filename = f"test_qr_format_{i}_{name.replace(' ', '_')}.png"
                self._generate_test_qr(data, filename)
                print(f"✅ 格式{i} ({name}): 生成成功")
                success_count += 1
                
                # 生成对应的HTML测试页面
                html_filename = f"test_qr_format_{i}.html"
                self._generate_test_html(name, data, ip, port, html_filename)
                
            except Exception as e:
                print(f"❌ 格式{i} ({name}): 生成失败 - {e}")
        
        print(f"\n📊 测试结果: {success_count}/{len(formats)} 个格式生成成功")
        
        if success_count > 0:
            print(f"\n💡 建议:")
            print(f"  1. 首先尝试格式1-3（较简单的格式）")
            print(f"  2. 如果手机无法识别，尝试格式4-7")
            print(f"  3. 查看生成的HTML文件进行测试")
            print(f"  4. 在Android设备上实际测试扫描效果")
    
    def _generate_test_qr(self, data: str, filename: str):
        """生成测试二维码"""
        try:
            import qrcode
            from PIL import Image
            
            # 创建二维码
            qr = qrcode.QRCode(
                version=None,  # 自动选择版本
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=8,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            # 生成图像
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(filename)
            
        except ImportError:
            # 使用系统工具
            import subprocess
            cmd = ["qrencode", "-o", filename, "-s", "6", data]
            subprocess.run(cmd, check=True, timeout=10)
    
    def _generate_test_html(self, format_name: str, data: str, ip: str, port: int, filename: str):
        """生成测试HTML页面"""
        
        # 转换数据以便在URL中使用
        import urllib.parse
        encoded_data = urllib.parse.quote(data)
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>ADB配对测试 - {format_name}</title>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; text-align: center; padding: 20px; }}
        .container {{ max-width: 500px; margin: 0 auto; }}
        .qr-code {{ margin: 20px 0; }}
        .info {{ background: #f0f0f0; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        pre {{ background: #f5f5f5; padding: 10px; border-radius: 3px; text-align: left; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>ADB配对测试</h1>
        <h2>{format_name}</h2>
        
        <div class="qr-code">
            <p><strong>Google Chart API:</strong></p>
            <img src="https://chart.googleapis.com/chart?chs=200x200&cht=qr&chl={encoded_data}" 
                 alt="Google二维码" />
        </div>
        
        <div class="qr-code">
            <p><strong>QR Server API:</strong></p>
            <img src="https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={encoded_data}" 
                 alt="QR Server二维码" />
        </div>
        
        <div class="info">
            <strong>配对信息:</strong><br>
            IP: {ip}<br>
            Port: {port}<br><br>
            <strong>二维码数据:</strong>
            <pre>{data}</pre>
        </div>
        
        <div class="info">
            <strong>测试步骤:</strong><br>
            1. 在Android手机上开启无线调试<br>
            2. 选择"使用二维码配对设备"<br>
            3. 扫描上方任一二维码<br>
            4. 观察是否能成功识别和配对
        </div>
    </div>
</body>
</html>
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)

def main():
    """主函数"""
    researcher = ADBQRResearch()
    
    # 使用示例IP和端口
    test_ip = "192.168.3.6"
    test_port = 37000
    
    print("开始Android ADB配对二维码格式研究...")
    
    try:
        researcher.test_qr_generation_with_formats(test_ip, test_port)
        
        print(f"\n🎉 研究完成!")
        print(f"已生成多个测试格式的二维码和HTML页面")
        print(f"请在实际Android设备上测试这些二维码的识别效果")
        
    except Exception as e:
        print(f"❌ 研究过程出错: {e}")

if __name__ == "__main__":
    main()