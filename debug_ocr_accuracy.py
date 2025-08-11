#!/usr/bin/env python3
"""
OCR识别准确性调试和优化脚本
可视化边界检测，测试不同参数的识别效果
"""

import sys
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

from src.vision.ocr_module import OCRModule
from src.data.models import BoundingBox


def visualize_product_boundaries(image_path, save_visualization=True):
    """可视化商品边界检测结果"""
    print(f"=== 可视化边界检测: {image_path} ===")
    
    try:
        ocr = OCRModule()
        image = Image.open(image_path)
        
        print(f"图像尺寸: {image.size}")
        
        # 检测商品边界
        boundaries = ocr.detect_product_boundaries(image)
        print(f"检测到 {len(boundaries)} 个商品边界")
        
        # 创建可视化图像
        vis_image = image.copy()
        draw = ImageDraw.Draw(vis_image)
        
        # 绘制边界框
        colors = ['red', 'green', 'blue', 'yellow', 'orange', 'purple']
        
        for i, bbox in enumerate(boundaries):
            color = colors[i % len(colors)]
            
            # 绘制边界框
            left, top = bbox.x, bbox.y
            right, bottom = bbox.x + bbox.width, bbox.y + bbox.height
            
            draw.rectangle([left, top, right, bottom], outline=color, width=3)
            
            # 添加标签
            draw.text((left + 5, top + 5), f"商品{i+1}", fill=color)
            
            print(f"  商品 {i+1}: ({left}, {top}) -> ({right}, {bottom})")
            print(f"    尺寸: {bbox.width}x{bbox.height}")
            
        if save_visualization:
            vis_path = f"debug_boundaries_{Path(image_path).stem}.png"
            vis_image.save(vis_path)
            print(f"✓ 边界可视化保存到: {vis_path}")
        
        return boundaries, vis_image
        
    except Exception as e:
        print(f"✗ 边界可视化失败: {e}")
        return [], None


def manual_crop_test(image_path):
    """手动裁剪准确的商品区域进行OCR测试"""
    print(f"\n=== 手动裁剪测试: {image_path} ===")
    
    image = Image.open(image_path)
    ocr = OCRModule()
    
    # 基于截图分析，手动定义准确的商品区域
    # 这些坐标是通过观察截图确定的实际商品位置
    manual_regions = [
        {"name": "商品1-BEEMO AI", "coords": (7, 650, 1073, 800)},  # 第一个商品区域
        {"name": "商品2-潮玩navermap", "coords": (7, 800, 1073, 950)},  # 第二个商品区域  
        {"name": "商品3-口袋48", "coords": (7, 950, 1073, 1100)}  # 第三个商品区域
    ]
    
    results = []
    
    for region in manual_regions:
        print(f"\n--- {region['name']} ---")
        coords = region['coords']
        
        # 裁剪区域
        cropped = image.crop(coords)
        print(f"裁剪区域: {coords}")
        print(f"裁剪尺寸: {cropped.size}")
        
        # 保存裁剪图像用于调试
        crop_filename = f"debug_crop_{region['name'].replace(' ', '_')}.png"
        cropped.save(crop_filename)
        
        # 测试不同的OCR配置
        ocr_configs = [
            {"name": "默认中文", "lang": "chi_sim", "config": "--psm 6"},
            {"name": "单行中文", "lang": "chi_sim", "config": "--psm 7"},
            {"name": "单词中文", "lang": "chi_sim", "config": "--psm 8"},
            {"name": "中英混合", "lang": "chi_sim+eng", "config": "--psm 6"},
            {"name": "英文模式", "lang": "eng", "config": "--psm 6"}
        ]
        
        region_results = []
        
        for config in ocr_configs:
            try:
                # 临时修改OCR配置
                original_lang = ocr.language
                original_config = ocr.config
                
                ocr.language = config['lang']
                ocr.config = config['config']
                
                text = ocr.extract_text(cropped)
                cleaned_text = ' '.join(text.split())[:100]  # 清理和截断
                
                print(f"  {config['name']}: {cleaned_text}")
                region_results.append({
                    'config': config['name'],
                    'text': cleaned_text
                })
                
                # 恢复原配置
                ocr.language = original_lang
                ocr.config = original_config
                
            except Exception as e:
                print(f"  {config['name']}: 错误 - {e}")
                region_results.append({
                    'config': config['name'],
                    'text': f"错误: {e}"
                })
        
        results.append({
            'region': region['name'],
            'coords': coords,
            'results': region_results
        })
    
    return results


def test_image_preprocessing(image_path):
    """测试不同的图像预处理效果"""
    print(f"\n=== 图像预处理测试: {image_path} ===")
    
    image = Image.open(image_path)
    ocr = OCRModule()
    
    # 裁剪第一个商品区域作为测试
    test_region = (7, 650, 1073, 800)
    cropped = image.crop(test_region)
    
    # 转换为OpenCV格式
    cv_image = cv2.cvtColor(np.array(cropped), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
    
    # 不同的预处理方法
    preprocessing_methods = [
        ("原图", cropped),
        ("灰度图", Image.fromarray(gray)),
        ("高对比度", enhance_contrast(cropped, 2.0)),
        ("二值化", Image.fromarray(cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)[1])),
        ("自适应阈值", Image.fromarray(cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2))),
        ("形态学处理", morphological_processing(gray)),
    ]
    
    for method_name, processed_image in preprocessing_methods:
        try:
            # 保存预处理后的图像
            debug_filename = f"debug_preprocess_{method_name}.png"
            processed_image.save(debug_filename)
            
            # OCR识别
            text = ocr.extract_text(processed_image)
            cleaned_text = ' '.join(text.split())[:80]
            
            print(f"  {method_name}: {cleaned_text}")
            
        except Exception as e:
            print(f"  {method_name}: 错误 - {e}")


def enhance_contrast(image, factor):
    """增强图像对比度"""
    from PIL import ImageEnhance
    enhancer = ImageEnhance.Contrast(image)
    return enhancer.enhance(factor)


def morphological_processing(gray_image):
    """形态学图像处理"""
    # 降噪
    denoised = cv2.fastNlMeansDenoising(gray_image)
    
    # 形态学开运算去除小噪点
    kernel = np.ones((2, 2), np.uint8)
    processed = cv2.morphologyEx(denoised, cv2.MORPH_OPEN, kernel)
    
    return Image.fromarray(processed)


def create_accuracy_report(image_path):
    """创建完整的准确性分析报告"""
    print(f"\n=== 创建准确性分析报告: {image_path} ===")
    
    # 预期结果（基于截图的实际内容）
    expected_results = [
        {
            'name': 'BEEMO AI 恋爱模拟器',
            'price': 2.88,
            'sales': 1168
        },
        {
            'name': '潮玩navermap 虚拟',
            'price': 1.99,
            'sales': 145
        },
        {
            'name': '口袋48苹果手机下载支',
            'price': 1.99,
            'sales': 92
        }
    ]
    
    # 执行所有测试
    boundaries, vis_image = visualize_product_boundaries(image_path)
    manual_results = manual_crop_test(image_path)
    
    # 生成报告
    report = []
    report.append("=" * 60)
    report.append("OCR识别准确性分析报告")
    report.append("=" * 60)
    report.append("")
    
    report.append("1. 边界检测分析:")
    report.append(f"   - 自动检测到 {len(boundaries)} 个边界")
    report.append(f"   - 预期商品数量: {len(expected_results)}")
    report.append(f"   - 边界检测准确性: {'✓' if len(boundaries) == len(expected_results) else '✗'}")
    report.append("")
    
    report.append("2. 手动裁剪OCR测试结果:")
    for i, result in enumerate(manual_results):
        expected = expected_results[i] if i < len(expected_results) else None
        report.append(f"   {result['region']}:")
        if expected:
            report.append(f"     预期: {expected['name']} - ¥{expected['price']} - 已售{expected['sales']}")
        
        # 找出最好的识别结果
        best_result = ""
        for ocr_result in result['results']:
            if len(ocr_result['text']) > len(best_result) and '错误' not in ocr_result['text']:
                best_result = ocr_result['text']
        
        report.append(f"     识别: {best_result[:50]}...")
        report.append("")
    
    report.append("3. 建议优化方案:")
    report.append("   - 调整边界检测算法参数")
    report.append("   - 优化图像预处理流程")
    report.append("   - 使用更适合的OCR参数配置")
    
    # 保存报告
    report_content = "\n".join(report)
    with open("ocr_accuracy_report.txt", "w", encoding="utf-8") as f:
        f.write(report_content)
    
    print(report_content)
    print(f"\n✓ 报告已保存到: ocr_accuracy_report.txt")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法: python debug_ocr_accuracy.py <image_path>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    if not Path(image_path).exists():
        print(f"错误: 图像文件不存在: {image_path}")
        sys.exit(1)
    
    print("OCR识别准确性调试和优化工具")
    print("=" * 50)
    
    # 执行所有测试
    visualize_product_boundaries(image_path)
    manual_crop_test(image_path)
    test_image_preprocessing(image_path)
    create_accuracy_report(image_path)
    
    print("\n" + "=" * 50)
    print("调试完成！请查看生成的调试图像和报告。")