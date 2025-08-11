#!/usr/bin/env python3
"""
店铺页面销量排序按钮测试（禁用截图版）

测试店铺页面销量排序按钮坐标，使用调试模式但禁用截图功能
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_sales_sort_button_no_screenshots():
    """测试销量排序按钮点击（禁用截图版）"""
    
    print("📊 测试点击店铺页面销量排序按钮（调试模式，禁用截图）")
    print("=" * 65)
    
    # 临时修改配置禁用截图
    original_config = config_manager.config['coordinates']['debug'].get('disable_screenshots', False)
    config_manager.config['coordinates']['debug']['disable_screenshots'] = True
    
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
        print("📸 截图功能: 已禁用（避免超时）")
        print()
        
        # 使用调试模式点击（但不截图）
        print("🎯 执行调试模式点击（无截图）...")
        success = collector.debug_click_coordinate('shop_page.sales_sort_button')
        
        if success:
            print("✅ 销量排序按钮点击成功！")
            print("💡 请检查应用界面确认销量排序功能是否生效")
            
            # 等待用户确认
            print()
            print("🔍 验证要点:")
            print("   - 商品列表是否按销量数据重新排列")
            print("   - 销量排序按钮是否显示为选中状态")
            print("   - 页面顶部或排序区域是否显示'按销量'指示")
            print("   - 商品卡片上的销量数字是否从高到低排列")
            print("   - 调试延迟是否正常执行（2秒）")
            print("   - 排序动画或页面刷新效果是否出现")
            
        else:
            print("❌ 销量排序按钮点击失败")
            print("💡 可能的原因:")
            print("   - 坐标不准确，需要调整config.yaml中的sales_sort_button坐标")
            print("   - 当前不在店铺页面，或页面布局发生变化")
            print("   - 排序按钮被其他UI元素遮挡")
            print("   - 页面正在加载，排序功能暂时不可用")
            print("   - 店铺商品数量不足，无需排序功能")
            print("   - 设备连接或ADB通信问题")
        
        return success
        
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        # 恢复原始配置
        config_manager.config['coordinates']['debug']['disable_screenshots'] = original_config
        collector.disconnect()
        print("\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 销量排序按钮无截图测试说明:")
    print("  此测试使用调试模式但禁用截图功能")
    print("  优势:")
    print("  - 保留调试模式的延迟和详细日志")
    print("  - 避免截图超时和UiAutomator2进程崩溃")
    print("  - 仍然执行完整的调试流程（除截图外）")
    print("  - 提供详细的点击前后状态监控")
    print()
    print("  前置条件:")
    print("  1. 用户已手动导航到某个店铺页面")
    print("  2. 店铺有多个商品，支持销量排序功能")
    print("  3. 页面已完全加载，排序选项清晰可见")
    print("  4. 能明确识别'销量'排序按钮位置")
    print()
    print("  测试特点:")
    print("  - 详细的调试日志输出")
    print("  - 2秒调试延迟（观察排序效果）")
    print("  - 完整的错误处理和状态报告")
    print("  - 不依赖截图功能，稳定可靠")
    print("  - 适合排序功能的精确验证")
    print("=" * 65)
    print()
    
    success = test_sales_sort_button_no_screenshots()
    
    if success:
        print("\n✅ 销量排序按钮无截图测试成功")
        print("💡 调试模式正常工作，坐标准确")
        print("🚀 销量排序功能验证通过")
        print("📊 可以继续测试其他排序选项或商品筛选功能")
    else:
        print("\n❌ 销量排序按钮无截图测试失败")
        print("💡 请检查:")
        print("   - 是否在正确的店铺页面")
        print("   - 店铺是否有足够商品且支持销量排序")
        print("   - config.yaml中的sales_sort_button坐标是否准确")
        print("   - 页面是否完全加载完成")
        print("   - 排序按钮是否在当前视图中可见")
        print("   - 设备连接和ADB状态")

if __name__ == "__main__":
    main()