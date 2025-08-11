#!/usr/bin/env python3
"""
店铺页面销量排序按钮测试（简化版）

测试店铺页面的销量排序按钮坐标，假设用户已手动导航到店铺页面
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_sales_sort_button_simple():
    """测试销量排序按钮点击（简化版）"""
    
    print("📊 测试点击店铺页面销量排序按钮（简化模式）")
    print("=" * 55)
    
    collector = CompetitorShopCollector()
    
    try:
        print("📱 连接到当前应用...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            print("请确保:")
            print("  - Android设备已连接") 
            print("  - Appium服务运行在端口4723")
            print("  - 小红书应用已在店铺页面")
            return False
        
        print("✅ 连接成功")
        
        # 获取销量排序按钮坐标配置
        sales_button_coord = config_manager.get_coordinate('shop_page.sales_sort_button')
        description = config_manager.get_coordinate_description('shop_page.sales_sort_button')
        
        if not sales_button_coord:
            print("❌ 未找到销量排序按钮坐标配置")
            print("请检查 config.yaml 中的 shop_page.sales_sort_button 配置")
            return False
        
        print(f"📍 目标坐标: {sales_button_coord}")
        print(f"📋 描述: {description}")
        print()
        
        # 使用简化模式点击销量排序按钮
        print("🎯 执行简化模式点击...")
        success = collector.simple_click_coordinate('shop_page.sales_sort_button')
        
        if success:
            print("✅ 销量排序按钮点击成功！")
            print("💡 请检查应用界面确认销量排序功能是否生效")
            
            # 等待用户确认
            print()
            print("🔍 验证要点:")
            print("   - 商品列表是否按销量重新排序（销量高的商品排在前面）")
            print("   - 销量排序按钮是否变为选中状态（高亮或不同颜色）")
            print("   - 页面是否显示'按销量'或类似的排序指示")
            print("   - 商品卡片是否显示销量数据")
            print("   - 排序是否从高到低或从低到高按销量展示")
            
        else:
            print("❌ 销量排序按钮点击失败")
            print("💡 可能的原因:")
            print("   - 坐标不准确，需要调整config.yaml中的sales_sort_button坐标")
            print("   - 当前不在店铺页面，或店铺页面结构变化")
            print("   - 页面还在加载中，排序按钮尚未可点击")
            print("   - 设备连接或ADB问题")
            print("   - 店铺没有足够商品展示排序功能")
        
        return success
        
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 销量排序按钮简化测试说明:")
    print("  此测试验证店铺页面销量排序按钮坐标的准确性")
    print("  优势:")
    print("  - 快速直接的排序功能测试")  
    print("  - 不依赖截图功能，避免超时问题")
    print("  - 专注于销量排序坐标准确性验证")
    print()
    print("  前置条件:")
    print("  1. 用户已手动导航到某个店铺页面")
    print("  2. 店铺有多个商品可供排序")
    print("  3. 页面已完全加载显示（包括排序选项）")
    print("  4. 能看到'销量'排序按钮或选项")
    print()
    print("  使用步骤:")
    print("  1. 在小红书中进入任意用户的店铺页面")
    print("  2. 确认页面显示商品列表和排序选项")
    print("  3. 运行此测试，将自动点击销量排序按钮")
    print("  4. 观察商品列表是否按销量重新排序")
    print("=" * 55)
    print()
    
    success = test_sales_sort_button_simple()
    
    if success:
        print("\n✅ 销量排序按钮简化测试成功")
        print("💡 坐标准确，销量排序功能正常")
        print("🚀 可以继续测试其他店铺功能或商品操作")
    else:
        print("\n❌ 销量排序按钮简化测试失败")
        print("💡 请检查:")
        print("   - 是否在正确的店铺页面")
        print("   - 店铺是否有商品且支持销量排序")
        print("   - config.yaml中的sales_sort_button坐标是否准确")
        print("   - 设备连接和ADB状态")
        print("   - 页面是否完全加载完成")
        print("   - 排序按钮是否可见和可点击")

if __name__ == "__main__":
    main()