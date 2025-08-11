#!/usr/bin/env python3
"""
完整搜索流程测试

从首页开始的完整搜索测试：
1. 点击首页搜索按钮进入搜索页面
2. 输入用户ID
3. 点击搜索页面搜索按钮
"""

import sys
import time
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_complete_search_flow():
    """测试完整的搜索流程"""
    
    print("🍓 完整搜索流程测试")
    print("=" * 50)
    
    try:
        # 创建采集器实例
        collector = CompetitorShopCollector()
        
        # 显示配置信息
        debug_config = config_manager.get_debug_config()
        print(f"🐛 调试模式: {debug_config.get('enabled', False)}")
        
        # 获取坐标配置
        home_search_coord = config_manager.get_coordinate('search_flow.search_button')
        page_search_coord = config_manager.get_coordinate('search_flow.search_execute_button')
        
        print(f"📍 坐标配置:")
        print(f"   首页搜索按钮: {home_search_coord}")
        print(f"   搜索页面搜索按钮: {page_search_coord}")
        
        # 使用轻量级连接
        print(f"\\n📱 连接到当前应用...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            return False
        
        print("✅ 连接成功！")
        
        # 步骤1: 点击首页搜索按钮
        print(f"\\n🎯 步骤1: 点击首页搜索按钮 {home_search_coord}")
        if collector.debug_mode:
            success = collector.debug_click_coordinate('search_flow.search_button')
        else:
            x, y = home_search_coord
            success = collector._adb_tap(x, y)
        
        if not success:
            print("❌ 点击首页搜索按钮失败")
            return False
        
        print("✅ 首页搜索按钮点击成功")
        time.sleep(2)  # 等待页面切换
        
        # 步骤2: 截图确认搜索页面
        print("\\n📸 截图确认搜索页面...")
        collector._take_screenshot("04_search_page_opened")
        
        # 步骤3: 输入测试用户ID
        test_user_id = "26960695241"
        print(f"\\n⌨️ 步骤2: 输入测试用户ID: {test_user_id}")
        
        if collector._adb_input_text(test_user_id):
            print("✅ 输入用户ID成功")
        else:
            print("❌ 输入用户ID失败")
            return False
        
        time.sleep(1)
        
        # 步骤4: 截图输入后状态
        print("\\n📸 截图输入后状态...")
        collector._take_screenshot("05_after_input")
        
        # 步骤5: 点击搜索页面搜索按钮
        print(f"\\n🎯 步骤3: 点击搜索页面搜索按钮 {page_search_coord}")
        if collector.debug_mode:
            success = collector.debug_click_coordinate('search_flow.search_execute_button')
        else:
            x, y = page_search_coord
            success = collector._adb_tap(x, y)
        
        if success:
            print("✅ 搜索页面搜索按钮点击成功！")
        else:
            print("❌ 搜索页面搜索按钮点击失败")
            return False
        
        # 等待搜索结果
        print("\\n⏳ 等待搜索结果加载...")
        time.sleep(3)
        
        # 步骤6: 截图搜索结果
        print("\\n📸 截图搜索结果...")
        collector._take_screenshot("06_search_results")
        
        # 显示测试结果
        print(f"\\n🎉 完整搜索流程测试完成！")
        print(f"📂 截图保存在: {collector.screenshots_dir}")
        print("📋 生成的文件:")
        print("   - 00_current_app_state.png (初始首页状态)")
        if collector.debug_mode:
            print("   - debug_marked_*首页*搜索按钮*.png (首页搜索按钮标记)")
        print("   - 04_search_page_opened.png (搜索页面)")
        print("   - 05_after_input.png (输入用户ID后)")
        if collector.debug_mode:
            print("   - debug_marked_*搜索页面*搜索按钮*.png (搜索页面按钮标记)")
        print("   - 06_search_results.png (搜索结果)")
        
        print("\\n🔍 验证重点:")
        print("  1. debug_marked_*首页*搜索按钮*.png - 确认红色标记在首页🔍图标上")
        print("  2. 04_search_page_opened.png - 确认成功进入搜索页面")
        print("  3. 05_after_input.png - 确认用户ID显示在搜索框中")
        print("  4. debug_marked_*搜索页面*搜索按钮*.png - 确认红色标记在'搜索'按钮上")
        print("  5. 06_search_results.png - 确认搜索结果正确显示")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        try:
            collector.disconnect()
            print("\\n📱 已断开连接")
        except:
            pass

def main():
    """主函数"""
    
    print("📋 完整搜索流程测试说明:")
    print("  此脚本将测试从首页到搜索结果的完整流程：")
    print("  1. 点击首页右上角🔍搜索图标")
    print("  2. 进入搜索页面")
    print("  3. 输入用户ID")
    print("  4. 点击'搜索'按钮")
    print("  5. 查看搜索结果")
    print()
    print("  要求:")
    print("  - Android设备已连接")
    print("  - Appium服务正在运行")
    print("  - 小红书应用已登录并在首页")
    print("=" * 50)
    
    success = test_complete_search_flow()
    
    if success:
        print("\\n✅ 完整搜索流程测试成功！")
        print("💡 请查看生成的截图确认每个步骤:")
        print("   - 坐标标记是否准确")
        print("   - 页面跳转是否正确")
        print("   - 搜索结果是否符合预期")
    else:
        print("\\n❌ 测试失败，请检查:")
        print("   - 设备连接状态")
        print("   - 应用是否在首页")
        print("   - 坐标配置是否准确")

if __name__ == "__main__":
    main()