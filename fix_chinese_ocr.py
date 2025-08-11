#!/usr/bin/env python3
"""
中文OCR环境修复和诊断脚本
彻底解决pytesseract中文语言包配置问题
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from PIL import Image
import pytesseract


def deep_diagnose_tesseract():
    """深度诊断Tesseract环境"""
    print("=== 深度诊断Tesseract环境 ===")
    
    # 1. 检查tesseract可执行文件
    tesseract_path = shutil.which('tesseract')
    print(f"tesseract路径: {tesseract_path}")
    
    # 2. 检查版本
    try:
        result = subprocess.run([tesseract_path, '--version'], 
                               capture_output=True, text=True)
        version_info = result.stdout.split('\n')[0]
        print(f"版本信息: {version_info}")
    except Exception as e:
        print(f"版本检查失败: {e}")
        return False
    
    # 3. 获取实际的tessdata路径
    try:
        result = subprocess.run([tesseract_path, '--list-langs'], 
                               capture_output=True, text=True)
        output_lines = result.stdout.split('\n')
        
        tessdata_path = None
        for line in output_lines:
            if 'available languages' in line and '/' in line:
                # 从输出中提取路径："List of available languages in "/path/" (4):"
                start = line.find('"') + 1
                end = line.find('"', start)
                tessdata_path = line[start:end]
                break
        
        if tessdata_path:
            print(f"实际tessdata路径: {tessdata_path}")
            
            # 验证中文语言包
            chi_sim_file = Path(tessdata_path) / "chi_sim.traineddata"
            if chi_sim_file.exists():
                print(f"✓ 中文语言包存在: {chi_sim_file}")
                print(f"  文件大小: {chi_sim_file.stat().st_size} bytes")
                print(f"  文件权限: {oct(chi_sim_file.stat().st_mode)[-3:]}")
            else:
                print(f"✗ 中文语言包不存在: {chi_sim_file}")
                return False
                
            return tessdata_path
        
    except Exception as e:
        print(f"tessdata路径检查失败: {e}")
        return False


def test_pytesseract_configuration():
    """测试不同的pytesseract配置方法"""
    print("\n=== 测试pytesseract配置方法 ===")
    
    # 创建包含中文的测试图像（模拟）
    test_image = Image.new('RGB', (200, 100), color='white')
    
    # 方法1：设置环境变量
    print("\n方法1：设置TESSDATA_PREFIX环境变量")
    tessdata_path = "/opt/homebrew/share/tessdata"
    os.environ['TESSDATA_PREFIX'] = tessdata_path
    
    try:
        text = pytesseract.image_to_string(test_image, lang='chi_sim')
        print("✓ 环境变量方法成功")
        return True
    except Exception as e:
        print(f"✗ 环境变量方法失败: {e}")
    
    # 方法2：使用config参数
    print("\n方法2：使用--tessdata-dir config参数")
    try:
        text = pytesseract.image_to_string(
            test_image, 
            lang='chi_sim',
            config=f'--tessdata-dir {tessdata_path}'
        )
        print("✓ config参数方法成功")
        return True
    except Exception as e:
        print(f"✗ config参数方法失败: {e}")
    
    # 方法3：设置pytesseract路径
    print("\n方法3：设置pytesseract.pytesseract.tesseract_cmd")
    try:
        original_cmd = pytesseract.pytesseract.tesseract_cmd
        pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        
        text = pytesseract.image_to_string(test_image, lang='chi_sim')
        print("✓ 设置tesseract_cmd方法成功")
        
        pytesseract.pytesseract.tesseract_cmd = original_cmd
        return True
    except Exception as e:
        print(f"✗ 设置tesseract_cmd方法失败: {e}")
        pytesseract.pytesseract.tesseract_cmd = original_cmd
    
    # 方法4：直接调用系统tesseract
    print("\n方法4：直接调用系统tesseract命令")
    try:
        # 保存测试图像
        test_image_path = "/tmp/test_ocr.png"
        test_image.save(test_image_path)
        
        # 直接调用tesseract命令
        result = subprocess.run([
            '/opt/homebrew/bin/tesseract',
            test_image_path,
            'stdout',
            '-l', 'chi_sim'
        ], capture_output=True, text=True, env={'TESSDATA_PREFIX': tessdata_path})
        
        if result.returncode == 0:
            print("✓ 直接调用tesseract命令成功")
            print(f"  输出: {result.stdout}")
            os.remove(test_image_path)
            return True
        else:
            print(f"✗ 直接调用tesseract命令失败: {result.stderr}")
            
    except Exception as e:
        print(f"✗ 直接调用方法失败: {e}")
    
    return False


def fix_pytesseract_chinese():
    """修复pytesseract中文支持"""
    print("\n=== 修复pytesseract中文支持 ===")
    
    tessdata_path = deep_diagnose_tesseract()
    if not tessdata_path:
        print("✗ 无法获取有效的tessdata路径")
        return False
    
    # 尝试不同的修复方法
    success_method = None
    
    # 检查当前Python进程的环境变量
    print(f"当前TESSDATA_PREFIX: {os.environ.get('TESSDATA_PREFIX', '未设置')}")
    
    # 强制设置环境变量
    os.environ['TESSDATA_PREFIX'] = tessdata_path
    print(f"设置TESSDATA_PREFIX为: {tessdata_path}")
    
    # 同时设置TESSDATA_DIR（某些版本需要）
    os.environ['TESSDATA_DIR'] = tessdata_path
    print(f"设置TESSDATA_DIR为: {tessdata_path}")
    
    # 创建真实的中文测试（使用空白图像，但指定中文）
    test_image = Image.new('RGB', (200, 50), color='white')
    
    try:
        print("\n尝试中文OCR...")
        
        # 方法：组合所有技术
        pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        
        # 使用详细的config
        config = f'--tessdata-dir {tessdata_path} --psm 8'
        
        text = pytesseract.image_to_string(
            test_image, 
            lang='chi_sim',
            config=config
        )
        
        print("✓ 中文OCR修复成功！")
        print(f"  tesseract_cmd: {pytesseract.pytesseract.tesseract_cmd}")
        print(f"  TESSDATA_PREFIX: {os.environ.get('TESSDATA_PREFIX')}")
        print(f"  config: {config}")
        
        return True
        
    except Exception as e:
        print(f"✗ 中文OCR修复失败: {e}")
        
        # 尝试降级到英文但优化的配置
        print("\n尝试优化的英文配置...")
        try:
            text = pytesseract.image_to_string(
                test_image,
                lang='eng',
                config='--psm 8 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz¥.$'
            )
            print("✓ 优化的英文OCR配置成功")
            return 'eng_optimized'
        except Exception as e2:
            print(f"✗ 英文OCR也失败: {e2}")
    
    return False


def create_working_ocr_config():
    """创建可工作的OCR配置"""
    print("\n=== 创建可工作的OCR配置 ===")
    
    result = fix_pytesseract_chinese()
    
    if result is True:
        print("\n✓ 中文OCR配置成功！")
        config = {
            'language': 'chi_sim',
            'tesseract_cmd': '/opt/homebrew/bin/tesseract',
            'tessdata_prefix': '/opt/homebrew/share/tessdata',
            'config': '--tessdata-dir /opt/homebrew/share/tessdata --psm 6'
        }
    elif result == 'eng_optimized':
        print("\n⚠ 使用优化的英文配置")
        config = {
            'language': 'eng',
            'tesseract_cmd': '/opt/homebrew/bin/tesseract',
            'tessdata_prefix': '/opt/homebrew/share/tessdata',
            'config': '--psm 8 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz¥.$'
        }
    else:
        print("\n✗ 无法创建可工作的配置")
        return None
    
    print(f"推荐配置: {config}")
    return config


def test_with_real_image(image_path):
    """使用真实图像测试修复后的OCR"""
    print(f"\n=== 使用真实图像测试: {image_path} ===")
    
    if not Path(image_path).exists():
        print(f"✗ 图像文件不存在: {image_path}")
        return
    
    try:
        # 应用修复
        fix_result = fix_pytesseract_chinese()
        if not fix_result:
            print("✗ OCR修复失败，无法进行真实图像测试")
            return
        
        image = Image.open(image_path)
        print(f"✓ 图像加载成功，尺寸: {image.size}")
        
        # 裁剪一个小区域进行测试（商品名称区域）
        # 根据之前的分析，商品1在上方区域
        crop_area = (0, 680, 540, 780)  # 调整到包含商品名称的区域
        cropped = image.crop(crop_area)
        
        print(f"裁剪测试区域: {crop_area}")
        
        # 测试OCR
        if fix_result is True:
            lang = 'chi_sim'
            config = '--tessdata-dir /opt/homebrew/share/tessdata --psm 6'
        else:
            lang = 'eng'
            config = '--psm 8'
        
        text = pytesseract.image_to_string(cropped, lang=lang, config=config)
        print(f"OCR识别结果 ({lang}): {text.strip()}")
        
        # 如果是中文模式但结果不理想，尝试英文
        if fix_result is True and (not text.strip() or len(text.strip()) < 3):
            print("中文识别结果不理想，尝试英文模式...")
            text_eng = pytesseract.image_to_string(cropped, lang='eng', config='--psm 6')
            print(f"英文模式结果: {text_eng.strip()}")
        
    except Exception as e:
        print(f"✗ 真实图像测试失败: {e}")


if __name__ == "__main__":
    print("中文OCR环境修复和诊断工具")
    print("=" * 50)
    
    # 执行诊断和修复
    tessdata_path = deep_diagnose_tesseract()
    
    if tessdata_path:
        test_pytesseract_configuration()
        config = create_working_ocr_config()
        
        # 如果提供了图像路径，测试真实图像
        if len(sys.argv) > 1:
            test_with_real_image(sys.argv[1])
        
        if config:
            print("\n" + "=" * 50)
            print("修复完成！建议的配置:")
            for key, value in config.items():
                print(f"  {key}: {value}")
            print("=" * 50)
    else:
        print("\n✗ 诊断失败，无法修复中文OCR环境")
    
    print("\n使用方法:")
    print("python fix_chinese_ocr.py [image_path]")