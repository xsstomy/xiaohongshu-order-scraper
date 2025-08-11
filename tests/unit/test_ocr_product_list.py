#!/usr/bin/env python3
"""
OCR商品列表提取功能测试
测试商品名称、价格、销量、图标提取功能
"""

import sys
import os
import unittest
from unittest.mock import Mock, patch
from PIL import Image
import tempfile
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.vision.ocr_module import OCRModule
from src.data.models import BoundingBox, ProductData


class TestOCRProductList(unittest.TestCase):
    
    def setUp(self):
        """设置测试环境"""
        self.ocr_module = OCRModule()
        # 创建测试用的临时图像
        self.test_image = Image.new('RGB', (800, 600), color='white')
        
    def test_detect_product_boundaries(self):
        """测试商品边界检测"""
        # 使用模拟图像测试边界检测
        boundaries = self.ocr_module.detect_product_boundaries(self.test_image)
        
        # 验证返回类型
        self.assertIsInstance(boundaries, list)
        
        # 如果检测到边界，验证BoundingBox对象
        for boundary in boundaries:
            self.assertIsInstance(boundary, BoundingBox)
            self.assertGreaterEqual(boundary.x, 0)
            self.assertGreaterEqual(boundary.y, 0)
            self.assertGreater(boundary.width, 0)
            self.assertGreater(boundary.height, 0)
    
    def test_create_fixed_product_boundaries(self):
        """测试固定商品边界创建"""
        boundaries = self.ocr_module._create_fixed_product_boundaries(self.test_image)
        
        # 验证至少创建了一些边界
        self.assertGreater(len(boundaries), 0)
        
        # 验证边界按Y坐标排序
        y_coords = [bbox.y for bbox in boundaries]
        self.assertEqual(y_coords, sorted(y_coords))
    
    @patch('src.vision.ocr_module.pytesseract.image_to_string')
    def test_extract_product_name_from_lines(self, mock_ocr):
        """测试商品名称提取"""
        # 模拟OCR文本行
        test_lines = [
            "¥199.00",
            "1000人付款",
            "小红书热销商品名称测试",
            "商家信息"
        ]
        
        # 测试商品名称提取
        product_name = self.ocr_module._extract_product_name_from_lines(test_lines)
        
        # 验证提取到正确的商品名称
        self.assertEqual(product_name, "小红书热销商品名称测试")
    
    def test_extract_xiaohongshu_price(self):
        """测试小红书价格提取"""
        # 测试不同价格格式
        test_cases = [
            ("¥199.00", 199.0),
            ("¥ 88.88", 88.88),
            ("299元", 299.0),
            ("价格¥156", 156.0),
        ]
        
        for text, expected_price in test_cases:
            with self.subTest(text=text):
                price = self.ocr_module._extract_xiaohongshu_price(text)
                self.assertEqual(price, expected_price)
    
    def test_extract_xiaohongshu_sales(self):
        """测试小红书销量提取"""
        # 测试不同销量格式
        test_cases = [
            ("1000人付款", 1000),
            ("3.5万人付款", 35000),
            ("已售999", 999),
            ("已售2千", 2000),
        ]
        
        for text, expected_sales in test_cases:
            with self.subTest(text=text):
                sales = self.ocr_module._extract_xiaohongshu_sales(text)
                self.assertEqual(sales, expected_sales)
    
    def test_convert_number_with_unit(self):
        """测试带单位数字转换"""
        # 测试不同单位转换
        test_cases = [
            ("1000", "人付款", 1000),
            ("3.5", "万人付款", 35000),
            ("2", "千人付款", 2000),
            ("1.2", "k人付款", 1200),
        ]
        
        for value_str, context, expected in test_cases:
            with self.subTest(value=value_str, context=context):
                result = self.ocr_module._convert_number_with_unit(value_str, context)
                self.assertEqual(result, expected)
    
    @patch('src.vision.ocr_module.pytesseract.image_to_string')
    def test_extract_single_product_from_list(self, mock_ocr):
        """测试单个商品信息提取"""
        # 模拟OCR返回的完整文本
        mock_ocr.return_value = """
        小红书爆款商品测试
        ¥158.00
        2.3万人付款
        点赞 1200
        """
        
        bbox = BoundingBox(0, 0, 400, 150)
        product_info = self.ocr_module.extract_single_product_from_list(self.test_image, bbox)
        
        # 验证提取的信息
        self.assertIn('product_name', product_info)
        self.assertIn('price', product_info)
        self.assertIn('sales_count', product_info)
        
        # 验证商品名称不为空
        if product_info.get('product_name'):
            self.assertGreater(len(product_info['product_name'].strip()), 0)
    
    def test_extract_product_icon(self):
        """测试商品图标提取"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # 修改工作目录到临时目录
            original_cwd = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                product_id = "test123"
                icon_path = self.ocr_module.extract_product_icon(self.test_image, product_id)
                
                if icon_path:  # 如果成功提取图标
                    # 验证文件路径格式
                    self.assertIn(product_id, icon_path)
                    self.assertTrue(icon_path.endswith('.png'))
                    
                    # 验证文件是否实际创建
                    if os.path.exists(icon_path):
                        self.assertTrue(os.path.isfile(icon_path))
                        self.assertGreater(os.path.getsize(icon_path), 0)
                
            finally:
                os.chdir(original_cwd)
    
    @patch('src.vision.ocr_module.pytesseract.image_to_string')
    def test_extract_product_list(self, mock_ocr):
        """测试商品列表批量提取"""
        # 模拟OCR返回不同商品的文本
        mock_ocr.side_effect = [
            "商品1\n¥99.00\n500人付款",
            "商品2\n¥199.00\n1000人付款",
            "商品3\n¥299.00\n1500人付款"
        ]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            original_cwd = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                # 测试商品列表提取
                products = self.ocr_module.extract_product_list(self.test_image, save_icons=False)
                
                # 验证返回类型
                self.assertIsInstance(products, list)
                
                # 如果提取到商品，验证ProductData对象
                for i, product in enumerate(products):
                    self.assertIsInstance(product, ProductData)
                    self.assertIsNotNone(product.product_id)
                    self.assertEqual(product.position_in_list, i + 1)
                    self.assertIsNotNone(product.collection_time)
                    
            finally:
                os.chdir(original_cwd)


class TestOCRProductListIntegration(unittest.TestCase):
    """OCR商品列表提取集成测试"""
    
    def setUp(self):
        """设置集成测试环境"""
        self.ocr_module = OCRModule()
    
    def test_full_extraction_workflow(self):
        """测试完整的提取工作流程"""
        # 创建更真实的测试图像
        test_image = Image.new('RGB', (800, 1200), color='white')
        
        # 测试完整工作流程
        try:
            # 1. 边界检测
            boundaries = self.ocr_module.detect_product_boundaries(test_image)
            
            # 2. 如果没有检测到边界，应该回退到固定分割
            if not boundaries:
                boundaries = self.ocr_module._create_fixed_product_boundaries(test_image)
            
            self.assertGreater(len(boundaries), 0, "应该至少创建一些商品边界")
            
            # 3. 测试商品信息提取（即使OCR可能失败，也应该返回结构化数据）
            with tempfile.TemporaryDirectory() as temp_dir:
                original_cwd = os.getcwd()
                os.chdir(temp_dir)
                
                try:
                    products = self.ocr_module.extract_product_list(test_image, save_icons=False)
                    
                    # 验证至少有结构化的返回
                    self.assertIsInstance(products, list)
                    
                finally:
                    os.chdir(original_cwd)
                    
        except Exception as e:
            self.fail(f"完整工作流程测试失败: {e}")


if __name__ == '__main__':
    # 运行测试
    unittest.main(verbosity=2)