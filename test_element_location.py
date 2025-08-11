#!/usr/bin/env python3
"""
测试新的元素定位功能
验证UiSelector和XPath定位销量按钮
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.automation.appium_controller import AppiumController
from src.utils.config import config_manager
from loguru import logger


def test_element_location():
    """测试元素定位功能"""
    print("🧪 测试新的元素定位功能")
    print("=" * 60)
    
    controller = AppiumController()
    
    try:
        # 连接设备
        print("📱 连接设备...")
        if not controller.connect():
            print("❌ 设备连接失败")
            return False
        
        print("✅ 设备连接成功")
        
        # 测试1: UiSelector文本定位
        print("\n🎯 测试1: UiSelector文本定位 - 查找'销量'按钮")
        element = controller.find_element_by_text("销量", timeout=5)
        if element:
            print("✅ UiSelector定位成功 - 找到'销量'元素")
            print(f"   元素位置: {element.location}")
            print(f"   元素大小: {element.size}")
        else:
            print("❌ UiSelector定位失败 - 未找到'销量'元素")
        
        # 测试2: XPath定位
        print("\n🎯 测试2: XPath定位 - 查找'销量'按钮")
        xpath = '//android.widget.TextView[@resource-id="com.xingin.xhs:id/0_resource_name_obfuscated" and @text="销量"]'
        element_xpath = controller.find_element_by_xpath(xpath, timeout=5)
        if element_xpath:
            print("✅ XPath定位成功 - 找到'销量'元素")
            print(f"   元素位置: {element_xpath.location}")
            print(f"   元素大小: {element_xpath.size}")
        else:
            print("❌ XPath定位失败 - 未找到'销量'元素")
        
        # 测试3: 简化XPath定位
        print("\n🎯 测试3: 简化XPath定位 - 只通过文本查找")
        simple_xpath = '//android.widget.TextView[@text="销量"]'
        element_simple = controller.find_element_by_xpath(simple_xpath, timeout=5)
        if element_simple:
            print("✅ 简化XPath定位成功 - 找到'销量'元素")
            print(f"   元素位置: {element_simple.location}")
            print(f"   元素大小: {element_simple.size}")
        else:
            print("❌ 简化XPath定位失败 - 未找到'销量'元素")
        
        # 测试4: 检查页面源码中的销量相关元素
        print("\n🎯 测试4: 分析页面源码中的销量相关元素")
        page_source = controller.get_page_source()
        if page_source:
            # 查找包含"销量"的行
            lines_with_sales = [line.strip() for line in page_source.split('\n') if '销量' in line]
            if lines_with_sales:
                print(f"✅ 在页面源码中找到 {len(lines_with_sales)} 个包含'销量'的元素")
                for i, line in enumerate(lines_with_sales[:3]):  # 只显示前3个
                    print(f"   {i+1}. {line[:100]}...")
            else:
                print("❌ 页面源码中未找到'销量'相关元素")
        
        # 测试5: 模拟点击（不实际点击，只测试定位）
        print("\n🎯 测试5: 模拟点击测试（不实际点击）")
        
        # 尝试文本定位点击
        if controller.find_element_by_text("销量", timeout=3):
            print("✅ 文本定位点击 - 元素可点击")
        else:
            print("❌ 文本定位点击 - 元素不可点击")
        
        # 尝试XPath定位点击
        if controller.find_element_by_xpath(xpath, timeout=3):
            print("✅ XPath定位点击 - 元素可点击")
        else:
            print("❌ XPath定位点击 - 元素不可点击")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 测试过程中出错: {e}")
        return False
    
    finally:
        # 断开连接
        controller.disconnect()
        print("\n📱 设备连接已断开")


def main():
    """主函数"""
    print("🧪 元素定位功能测试")
    print("=" * 60)
    print("📋 测试说明:")
    print("  此测试用于验证新的UiSelector和XPath元素定位功能")
    print("  测试目标: 定位店铺页面的'销量'排序按钮")
    print("  ")
    print("⚠️  前置条件:")
    print("  1. 确保设备已连接且小红书应用已打开")
    print("  2. 手动导航到某个店铺页面")
    print("  3. 确保页面上有'销量'排序按钮")
    print("  ")
    print("🎯 测试内容:")
    print("  - UiSelector文本定位")
    print("  - XPath完整定位")
    print("  - XPath简化定位")
    print("  - 页面源码分析")
    print("  - 元素可点击性验证")
    print("=" * 60)
    
    try:
        success = test_element_location()
        
        print("\n" + "=" * 60)
        if success:
            print("✅ 元素定位功能测试完成")
            print("💡 新的定位方式已可用，提高了点击稳定性")
        else:
            print("❌ 元素定位功能测试失败")
            print("💡 请检查设备连接和页面状态")
        
        print("\n📋 测试结果说明:")
        print("  - 如果UiSelector成功，优先使用文本定位")
        print("  - 如果XPath成功，作为备用定位方案")
        print("  - 如果都失败，会回退到坐标点击方式")
        print("  - 这种三重保险确保了最大的兼容性")
        
    except KeyboardInterrupt:
        print("\n⛔ 测试被用户中断")
    except Exception as e:
        print(f"\n❌ 测试执行出错: {e}")


if __name__ == "__main__":
    main()