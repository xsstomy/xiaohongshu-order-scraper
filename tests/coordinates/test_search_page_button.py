#!/usr/bin/env python3
"""
搜索页面搜索按钮坐标测试

测试搜索页面内"搜索"按钮的坐标准确性
生成带红色标记的截图用于验证坐标位置
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_search_page_button():
    """测试搜索页面搜索按钮坐标"""
    
    print("🎯 测试搜索页面搜索按钮坐标")
    print("=" * 40)
    
    collector = CompetitorShopCollector()
    
    try:
        print("📱 连接到当前应用...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            print("请确保:")
            print("  - Android设备已连接") 
            print("  - Appium服务运行在端口4723")
            print("  - 小红书应用已在搜索页面")
            return False
        
        print("✅ 连接成功")
        
        # 获取搜索按钮坐标配置
        coord = config_manager.get_coordinate('search_flow.search_execute_button')
        backup_coord = config_manager.get_coordinate_backup('search_flow.search_execute_button')
        description = config_manager.get_coordinate_description('search_flow.search_execute_button')
        
        print(f"📍 坐标配置:")
        print(f"   主坐标: {coord}")
        print(f"   备用坐标: {backup_coord}")
        print(f"   描述: {description}")
        
        # 截图当前页面状态
        print("📸 截图当前页面...")
        collector._take_screenshot("search_page_button_test_before")
        
        print("🎯 测试点击搜索按钮（带坐标标记）...")
        if collector.debug_click_coordinate('search_flow.search_execute_button'):
            print("✅ 搜索按钮点击成功！")
            print(f"📂 截图保存在: {collector.screenshots_dir}")
            print("📋 查看以下文件验证坐标:")
            print("   - debug_marked_*.png (带红色标记)")
            print("   - debug_after_*.png (点击后状态)")
            return True
        else:
            print("❌ 搜索按钮点击失败")
            print("💡 调试建议:")
            print("   - 查看生成的标记截图确认位置")
            print("   - 修改config.yaml中的坐标值")
            return False
            
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("📱 连接已断开")

if __name__ == "__main__":
    print("📋 使用说明:")
    print("  1. 手动打开小红书应用")
    print("  2. 进入搜索页面（有输入框和'搜索'按钮）")
    print("  3. 运行此测试验证'搜索'按钮坐标")
    print()
    
    success = test_search_page_button()
    
    if success:
        print("\\n✅ 搜索页面按钮坐标测试完成")
    else:
        print("\\n❌ 测试失败，请检查设备状态和坐标配置")