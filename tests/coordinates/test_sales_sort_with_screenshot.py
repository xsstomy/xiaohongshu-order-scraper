#!/usr/bin/env python3
"""
销量排序后商品信息截图测试（数据采集版）

点击销量排序按钮后，对店铺页面进行截图以获取商品信息
"""

import sys
import time
from datetime import datetime
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_sales_sort_with_screenshot():
    """测试销量排序并截图获取商品信息"""
    
    print("📊📸 销量排序并截图获取商品信息（数据采集版）")
    print("=" * 60)
    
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
        
        # 第一步：点击前截图（记录原始状态）
        print("📸 步骤1: 点击前截图（记录原始商品排序）...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        try:
            before_filename = f"shop_products_before_sort_{timestamp}.png"
            before_path = collector.screenshots_dir / before_filename
            before_screenshot = collector._adb_screenshot(str(before_path))
            
            if before_screenshot:
                print(f"✅ 保存点击前截图: {before_filename}")
            else:
                print("⚠️ 点击前截图失败，但继续执行")
        except Exception as e:
            print(f"⚠️ 点击前截图出错: {e}")
        
        # 第二步：点击销量排序按钮
        print("\n🎯 步骤2: 点击销量排序按钮...")
        success = collector.simple_click_coordinate('shop_page.sales_sort_button')
        
        if not success:
            print("❌ 销量排序按钮点击失败")
            return False
        
        print("✅ 销量排序按钮点击成功")
        
        # 第三步：等待排序完成
        print("\n⏳ 步骤3: 等待商品列表按销量重新排序...")
        wait_time = 3  # 等待3秒让页面完成排序
        print(f"等待 {wait_time} 秒...")
        time.sleep(wait_time)
        
        # 第四步：截图获取排序后的商品信息
        print("\n📸 步骤4: 截图获取按销量排序的商品信息...")
        
        screenshot_success = False
        try:
            after_filename = f"shop_products_sales_sorted_{timestamp}.png"
            after_path = collector.screenshots_dir / after_filename
            after_screenshot = collector._adb_screenshot(str(after_path))
            
            if after_screenshot:
                print(f"✅ 保存销量排序后截图: {after_filename}")
                screenshot_success = True
            else:
                print("❌ 销量排序后截图失败")
        except Exception as e:
            print(f"❌ 销量排序后截图出错: {e}")
        
        # 结果总结
        print("\n" + "=" * 60)
        print("📋 数据采集结果总结:")
        print("=" * 60)
        
        if screenshot_success:
            print("✅ 数据采集成功！")
            print(f"📂 截图保存位置: {collector.screenshots_dir}")
            print("📄 生成的文件:")
            print(f"   - shop_products_before_sort_{timestamp}.png (排序前)")
            print(f"   - shop_products_sales_sorted_{timestamp}.png (按销量排序后)")
            print()
            print("🔍 数据验证要点:")
            print("   - 对比两张截图，确认商品顺序发生变化")
            print("   - 按销量排序后，销量高的商品应排在前面")
            print("   - 商品卡片应显示销量数据")
            print("   - 页面应显示销量排序的相关指示")
        else:
            print("❌ 数据采集失败")
            print("💡 备选方案:")
            print("   - 手动对当前页面截图")
            print("   - 检查应用是否卡住或加载中")
            print("   - 尝试重新运行测试")
        
        return screenshot_success
        
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 销量排序数据采集测试说明:")
    print("  此测试用于获取店铺商品的销量排序数据")
    print("  功能:")
    print("  - 点击销量排序按钮")
    print("  - 等待页面排序完成")
    print("  - 截图保存按销量排序的商品列表")
    print("  - 生成前后对比截图")
    print()
    print("  前置条件:")
    print("  1. 用户已手动导航到店铺页面")
    print("  2. 店铺有多个商品，支持销量排序")
    print("  3. 页面已完全加载，能看到商品列表和排序选项")
    print()
    print("  数据用途:")
    print("  - 分析竞争对手店铺的热销商品")
    print("  - 获取商品销量数据")
    print("  - 研究商品排序和推荐策略")
    print("  - 进行市场竞争分析")
    print("=" * 60)
    print()
    
    success = test_sales_sort_with_screenshot()
    
    if success:
        print("\n✅ 销量排序数据采集成功")
        print("🚀 已获取商品销量排序截图，可进行数据分析")
        print("💡 后续步骤:")
        print("   - 使用OCR工具提取商品信息")
        print("   - 分析商品名称、价格、销量数据")
        print("   - 进行竞争对手分析")
    else:
        print("\n❌ 销量排序数据采集失败")
        print("💡 请检查:")
        print("   - 是否在正确的店铺页面")
        print("   - 店铺商品是否支持销量排序")
        print("   - 页面是否完全加载")
        print("   - 设备连接和应用状态")

if __name__ == "__main__":
    main()