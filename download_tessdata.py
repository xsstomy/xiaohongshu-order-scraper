#!/usr/bin/env python3
"""
下载Tesseract中文语言包到项目目录
"""

import os
import sys
import urllib.request
import hashlib
from pathlib import Path


def download_language_pack():
    """下载中文语言包文件"""
    print("下载Tesseract中文简体语言包...")
    
    # 创建目录
    tessdata_dir = Path("data/tessdata")
    tessdata_dir.mkdir(parents=True, exist_ok=True)
    
    # 语言包URL和文件路径
    urls = [
        "https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata",
        "https://github.com/tesseract-ocr/tessdata_best/raw/main/chi_sim.traineddata"  # 备用URL
    ]
    
    target_file = tessdata_dir / "chi_sim.traineddata"
    
    for i, url in enumerate(urls):
        try:
            print(f"尝试从URL {i+1}: {url}")
            
            # 下载文件
            urllib.request.urlretrieve(url, str(target_file))
            
            # 检查文件大小
            file_size = target_file.stat().st_size
            print(f"下载完成，文件大小: {file_size} bytes")
            
            if file_size > 1000000:  # 至少1MB
                print("✓ 中文语言包下载成功！")
                return True
            else:
                print("✗ 文件大小异常，可能下载失败")
                target_file.unlink(missing_ok=True)
                continue
                
        except Exception as e:
            print(f"✗ 从URL {i+1}下载失败: {e}")
            target_file.unlink(missing_ok=True)
            continue
    
    return False


def create_basic_tessdata():
    """创建基本的tessdata配置"""
    print("\n创建基本tessdata配置...")
    
    tessdata_dir = Path("data/tessdata")
    tessdata_dir.mkdir(parents=True, exist_ok=True)
    
    # 从系统复制英文语言包作为基础
    system_tessdata = Path("/opt/homebrew/share/tessdata")
    if system_tessdata.exists():
        try:
            import shutil
            
            # 复制英文语言包
            eng_source = system_tessdata / "eng.traineddata"
            eng_target = tessdata_dir / "eng.traineddata"
            
            if eng_source.exists() and not eng_target.exists():
                shutil.copy2(str(eng_source), str(eng_target))
                print(f"✓ 复制英文语言包: {eng_target}")
            
            # 复制其他必要文件
            for filename in ["osd.traineddata", "snum.traineddata"]:
                source = system_tessdata / filename
                target = tessdata_dir / filename
                if source.exists() and not target.exists():
                    shutil.copy2(str(source), str(target))
                    print(f"✓ 复制文件: {filename}")
                    
        except Exception as e:
            print(f"复制系统文件失败: {e}")
    
    return True


def verify_tessdata():
    """验证tessdata目录"""
    print("\n验证tessdata目录...")
    
    tessdata_dir = Path("data/tessdata")
    
    if not tessdata_dir.exists():
        print("✗ tessdata目录不存在")
        return False
    
    # 检查必要文件
    required_files = ["eng.traineddata"]
    optional_files = ["chi_sim.traineddata", "osd.traineddata", "snum.traineddata"]
    
    print(f"tessdata目录: {tessdata_dir.absolute()}")
    
    for file in tessdata_dir.glob("*.traineddata"):
        size = file.stat().st_size
        print(f"  {file.name}: {size} bytes")
    
    # 检查必要文件
    missing_required = []
    for filename in required_files:
        filepath = tessdata_dir / filename
        if not filepath.exists():
            missing_required.append(filename)
    
    if missing_required:
        print(f"✗ 缺少必要文件: {missing_required}")
        return False
    
    print("✓ tessdata目录验证通过")
    return True


def test_project_ocr():
    """测试项目内OCR配置"""
    print("\n测试项目内OCR配置...")
    
    try:
        import pytesseract
        from PIL import Image
        
        # 设置项目tessdata路径
        tessdata_dir = Path("data/tessdata").absolute()
        
        # 创建测试图像
        test_image = Image.new('RGB', (100, 50), color='white')
        
        # 测试英文OCR
        try:
            text = pytesseract.image_to_string(
                test_image, 
                lang='eng',
                config=f'--tessdata-dir {tessdata_dir} --psm 8'
            )
            print("✓ 项目内英文OCR测试成功")
        except Exception as e:
            print(f"✗ 项目内英文OCR测试失败: {e}")
            return False
        
        # 测试中文OCR（如果有语言包）
        chi_sim_file = tessdata_dir / "chi_sim.traineddata"
        if chi_sim_file.exists():
            try:
                text = pytesseract.image_to_string(
                    test_image, 
                    lang='chi_sim',
                    config=f'--tessdata-dir {tessdata_dir} --psm 8'
                )
                print("✓ 项目内中文OCR测试成功")
                return True
            except Exception as e:
                print(f"✗ 项目内中文OCR测试失败: {e}")
        else:
            print("⚠ 中文语言包不存在，跳过中文测试")
        
        return True
        
    except ImportError:
        print("✗ 无法导入pytesseract，请确保已安装")
        return False


if __name__ == "__main__":
    print("Tesseract语言包下载和配置工具")
    print("=" * 50)
    
    success = False
    
    # 尝试下载中文语言包
    if download_language_pack():
        success = True
    else:
        print("⚠ 中文语言包下载失败，创建基础配置")
    
    # 创建基础配置
    create_basic_tessdata()
    
    # 验证配置
    if verify_tessdata():
        # 测试OCR
        if test_project_ocr():
            print("\n" + "=" * 50)
            print("✓ tessdata配置完成！")
            print(f"tessdata路径: {Path('data/tessdata').absolute()}")
            print("=" * 50)
        else:
            print("⚠ OCR测试失败，但基础配置已完成")
    else:
        print("✗ tessdata验证失败")
    
    print("\n建议:")
    print("1. 如果中文下载失败，可以手动下载chi_sim.traineddata到data/tessdata/目录")
    print("2. 确保tessdata目录有正确的读取权限")