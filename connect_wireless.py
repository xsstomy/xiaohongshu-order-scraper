#!/usr/bin/env python3
"""
无线调试连接脚本
"""
import subprocess
import sys
import time
import re


def run_adb_command(args, timeout=10):
    """运行ADB命令"""
    cmd = ['/Users/xiashishi/Library/Android/sdk/platform-tools/adb'] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "命令超时"
    except Exception as e:
        return False, "", str(e)


def validate_ip_port(ip_port):
    """验证IP:端口格式"""
    pattern = r'^(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(\d{1,5})$'
    match = re.match(pattern, ip_port)
    if not match:
        return False
    
    # 验证IP地址范围
    ip_parts = match.group(1).split('.')
    for part in ip_parts:
        if not (0 <= int(part) <= 255):
            return False
    
    # 验证端口范围
    port = int(match.group(2))
    if not (1 <= port <= 65535):
        return False
    
    return True


def validate_pairing_code(code):
    """验证配对码格式"""
    return len(code) == 6 and code.isdigit()


def pair_device(ip_port, pairing_code):
    """配对设备"""
    print(f"🔗 正在配对设备: {ip_port}")
    print(f"📋 配对码: {pairing_code}")
    
    success, stdout, stderr = run_adb_command(['pair', ip_port], timeout=30)
    
    if success:
        print("✅ 设备配对成功!")
        return True
    else:
        print(f"❌ 配对失败: {stderr}")
        return False


def connect_device(ip_port):
    """连接设备"""
    print(f"🔌 正在连接设备: {ip_port}")
    
    success, stdout, stderr = run_adb_command(['connect', ip_port])
    
    if success:
        print("✅ 设备连接成功!")
        return True
    else:
        print(f"❌ 连接失败: {stderr}")
        return False


def check_devices():
    """检查连接的设备"""
    print("📱 检查连接的设备...")
    
    success, stdout, stderr = run_adb_command(['devices', '-l'])
    
    if success:
        print("当前连接的设备:")
        print(stdout)
        
        # 分析设备列表
        lines = stdout.strip().split('\n')[1:]  # 跳过标题行
        devices = []
        
        for line in lines:
            if line.strip() and '\t' in line:
                parts = line.strip().split('\t')
                device_id = parts[0]
                status = parts[1] if len(parts) > 1 else 'unknown'
                devices.append({'id': device_id, 'status': status})
        
        if devices:
            print(f"✅ 找到 {len(devices)} 个设备")
            for device in devices:
                print(f"   📱 {device['id']} - {device['status']}")
            return devices
        else:
            print("⚠️  未找到连接的设备")
            return []
    else:
        print(f"❌ 检查设备失败: {stderr}")
        return []


def get_device_info(device_id):
    """获取设备信息"""
    print(f"📋 获取设备信息: {device_id}")
    
    info = {}
    
    # 获取设备型号
    success, stdout, stderr = run_adb_command(['-s', device_id, 'shell', 'getprop', 'ro.product.model'])
    if success:
        info['model'] = stdout.strip()
    
    # 获取Android版本
    success, stdout, stderr = run_adb_command(['-s', device_id, 'shell', 'getprop', 'ro.build.version.release'])
    if success:
        info['android_version'] = stdout.strip()
    
    # 获取API级别
    success, stdout, stderr = run_adb_command(['-s', device_id, 'shell', 'getprop', 'ro.build.version.sdk'])
    if success:
        info['api_level'] = stdout.strip()
    
    # 检查小红书App
    success, stdout, stderr = run_adb_command(['-s', device_id, 'shell', 'pm', 'list', 'packages', 'com.xingin.xhs'])
    info['has_xiaohongshu'] = success and 'com.xingin.xhs' in stdout
    
    return info


def interactive_connect():
    """交互式连接"""
    print("=== Android无线调试连接 ===\n")
    print("请在手机上完成以下步骤:")
    print("1. 设置 → 开发者选项 → 无线调试（开启）")
    print("2. 点击'使用配对码配对设备'")
    print("3. 记录显示的IP:端口和配对码\n")
    
    # 获取用户输入
    while True:
        ip_port = input("请输入IP地址和端口 (格式: 192.168.1.100:37755): ").strip()
        if validate_ip_port(ip_port):
            break
        else:
            print("❌ 格式错误，请重新输入 (格式: IP:端口)")
    
    while True:
        pairing_code = input("请输入6位配对码: ").strip()
        if validate_pairing_code(pairing_code):
            break
        else:
            print("❌ 配对码必须是6位数字，请重新输入")
    
    # 执行配对和连接
    if pair_device(ip_port, pairing_code):
        time.sleep(1)  # 等待配对完成
        
        if connect_device(ip_port):
            time.sleep(1)  # 等待连接稳定
            
            # 检查设备
            devices = check_devices()
            
            if devices:
                # 获取第一个设备的详细信息
                device = devices[0]
                info = get_device_info(device['id'])
                
                print(f"\n🎉 无线调试连接成功!")
                print(f"📱 设备型号: {info.get('model', '未知')}")
                print(f"🤖 Android版本: {info.get('android_version', '未知')} (API {info.get('api_level', '未知')})")
                print(f"📱 小红书App: {'✅ 已安装' if info.get('has_xiaohongshu') else '❌ 未安装'}")
                
                # 生成配置建议
                print(f"\n📝 设备配置信息:")
                print(f"device_name: \"{info.get('model', 'Android Device')}\"")
                print(f"platform_version: \"{info.get('android_version', '11.0')}\"")
                print(f"udid: \"{device['id']}\"")
                
                return True
            else:
                print("❌ 连接后未找到设备，请重试")
                return False
        else:
            print("❌ 设备连接失败")
            return False
    else:
        print("❌ 设备配对失败，请检查配对码是否正确")
        return False


def main():
    """主函数"""
    try:
        return interactive_connect()
    except KeyboardInterrupt:
        print("\n\n用户中断连接")
        return False
    except Exception as e:
        print(f"\n连接过程中出错: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)