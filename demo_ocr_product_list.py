#!/usr/bin/env python3
"""
OCR商品列表提取功能演示脚本
展示如何使用OCR模块提取小红书商品列表中的商品信息
"""

import sys
import os
from pathlib import Path
from PIL import Image
import json
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

from src.vision.ocr_module import OCRModule
from src.utils.logger import logger


def demo_product_list_extraction(image_path: str = None):
    """
    演示商品列表信息提取
    
    Args:
        image_path: 商品列表截图路径，如果不提供则创建示例图像
    """
    print("=== OCR商品列表提取功能演示 ===\n")
    
    try:
        # 初始化OCR模块
        print("1. 初始化OCR模块...")
        ocr_module = OCRModule()
        print(f"   OCR引擎: {ocr_module.engine}")
        print(f"   识别语言: {ocr_module.language}")
        print(f"   置信度阈值: {ocr_module.confidence_threshold}")
        print("")
        
        # 加载或创建测试图像
        if image_path and os.path.exists(image_path):
            print(f"2. 加载商品列表截图: {image_path}")
            image = Image.open(image_path)
        else:
            print("2. 创建演示用测试图像...")
            image = create_demo_image()
            
        print(f"   图像尺寸: {image.size}")
        print("")
        
        # 检测商品边界
        print("3. 检测商品条目边界...")
        boundaries = ocr_module.detect_product_boundaries(image)
        print(f"   检测到 {len(boundaries)} 个商品边界")
        
        if boundaries:
            for i, bbox in enumerate(boundaries):
                print(f"   商品 {i+1}: 位置({bbox.x}, {bbox.y}), 尺寸({bbox.width}x{bbox.height})")
        else:
            print("   未检测到边界，将使用固定分割")
            
        print("")
        
        # 提取商品列表信息
        print("4. 提取商品信息...")
        products = ocr_module.extract_product_list(image, save_icons=True)
        print(f"   成功提取 {len(products)} 个商品信息")
        print("")
        
        # 显示提取结果
        print("5. 提取结果:")
        print("-" * 60)
        
        if not products:
            print("   未能提取到商品信息")
            print("   可能原因:")
            print("   - 图像质量不佳")
            print("   - OCR识别失败")
            print("   - 商品布局与预期不符")
        else:
            for i, product in enumerate(products):
                print(f"\n   商品 {i+1}:")
                print(f"     ID: {product.product_id}")
                print(f"     名称: {product.product_name or '未识别'}")
                print(f"     价格: ¥{product.price:.2f}" if product.price > 0 else "     价格: 未识别")
                print(f"     销量: {product.sales_count}人付款" if product.sales_count > 0 else "     销量: 未识别")
                print(f"     点赞: {product.like_count}" if product.like_count > 0 else "     点赞: 未识别")
                print(f"     评论: {product.comment_count}" if product.comment_count > 0 else "     评论: 未识别")
                print(f"     图标: {product.icon_path or '未保存'}")
                print(f"     位置: 第{product.position_in_list}项")
                print(f"     采集时间: {product.collection_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("-" * 60)
        
        # 保存提取结果到JSON文件
        if products:
            print("\n6. 保存提取结果...")
            save_results_to_json(products)
            
        # 演示单个商品信息提取
        print("\n7. 演示单个商品信息提取...")
        if boundaries:
            demo_single_product_extraction(ocr_module, image, boundaries[0])
            
    except Exception as e:
        logger.error(f"演示过程中发生错误: {e}")
        print(f"错误: {e}")


def create_demo_image():
    """创建演示用的模拟商品列表图像"""
    # 创建白色背景图像
    image = Image.new('RGB', (800, 1200), color='white')
    
    print("   创建了模拟商品列表图像")
    print("   注意: 这是空白图像，OCR不会识别到实际内容")
    print("   建议使用真实的小红书商品列表截图进行测试")
    
    return image


def demo_single_product_extraction(ocr_module: OCRModule, image: Image.Image, bbox):
    """演示单个商品信息提取"""
    try:
        print(f"   使用边界 ({bbox.x}, {bbox.y}, {bbox.width}x{bbox.height}) 提取单个商品...")
        
        # 裁剪单个商品区域
        product_image = ocr_module._crop_image(image, bbox)
        
        # 提取信息
        product_info = ocr_module.extract_single_product_from_list(product_image, bbox)
        
        print(f"   单品提取结果: {product_info}")
        
    except Exception as e:
        print(f"   单品提取失败: {e}")


def save_results_to_json(products):
    """将提取结果保存为JSON文件"""
    try:
        # 创建输出目录
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        # 准备JSON数据
        json_data = {
            "extraction_time": datetime.now().isoformat(),
            "total_products": len(products),
            "products": []
        }
        
        for product in products:
            product_dict = {
                "product_id": product.product_id,
                "product_name": product.product_name,
                "price": float(product.price),
                "sales_count": product.sales_count,
                "like_count": product.like_count,
                "comment_count": product.comment_count,
                "icon_path": product.icon_path,
                "position_in_list": product.position_in_list,
                "collection_time": product.collection_time.isoformat()
            }
            json_data["products"].append(product_dict)
        
        # 保存JSON文件
        output_file = output_dir / f"product_extraction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
            
        print(f"   结果已保存到: {output_file}")
        
    except Exception as e:
        print(f"   保存结果失败: {e}")


def demo_ocr_patterns():
    """演示OCR正则表达式模式"""
    print("\n=== OCR模式识别演示 ===")
    
    ocr_module = OCRModule()
    
    # 测试价格识别
    price_tests = [
        "¥199.00",
        "¥ 88.88",
        "299元",
        "价格¥156.50",
        "售价 ¥99",
    ]
    
    print("\n价格识别测试:")
    for text in price_tests:
        price = ocr_module._extract_xiaohongshu_price(text)
        print(f"   '{text}' -> ¥{price:.2f}")
    
    # 测试销量识别
    sales_tests = [
        "1000人付款",
        "3.5万人付款", 
        "已售999",
        "已售2千",
        "5k人付款",
    ]
    
    print("\n销量识别测试:")
    for text in sales_tests:
        sales = ocr_module._extract_xiaohongshu_sales(text)
        print(f"   '{text}' -> {sales}人")


if __name__ == "__main__":
    # 检查是否提供了图像路径参数
    image_path = None
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        if not os.path.exists(image_path):
            print(f"错误: 图像文件不存在: {image_path}")
            sys.exit(1)
    
    # 运行演示
    demo_product_list_extraction(image_path)
    
    # 演示OCR模式识别
    demo_ocr_patterns()
    
    print("\n=== 演示完成 ===")
    print("\n使用方法:")
    print("1. 不带参数运行: python demo_ocr_product_list.py")
    print("2. 使用截图运行: python demo_ocr_product_list.py /path/to/screenshot.png")
    print("\n建议使用真实的小红书商品列表截图进行测试!")