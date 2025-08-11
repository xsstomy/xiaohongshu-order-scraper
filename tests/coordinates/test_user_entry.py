#!/usr/bin/env python3
"""
用户条目坐标测试

测试用户搜索结果页面中具体用户条目的坐标准确性
生成带红色标记的截图用于验证坐标位置
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_user_entry():
    """测试用户条目坐标"""
    
    print("👤 测试用户条目坐标")
    print("=" * 40)
    
    collector = CompetitorShopCollector()
    
    try:
        print("📱 连接到当前应用...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            print("请确保:")
            print("  - Android设备已连接") 
            print("  - Appium服务运行在端口4723")
            print("  - 小红书应用已在用户搜索结果页面")
            return False
        
        print("✅ 连接成功")
        
        # 获取用户条目坐标配置
        coord = config_manager.get_coordinate('search_flow.user_entry')
        backup_coord = config_manager.get_coordinate_backup('search_flow.user_entry')
        description = config_manager.get_coordinate_description('search_flow.user_entry')
        
        print(f"📍 坐标配置:")
        print(f"   主坐标: {coord}")
        print(f"   备用坐标: {backup_coord}")
        print(f"   描述: {description}")
        
        # 截图当前用户搜索结果页面状态
        print("📸 截图当前用户搜索结果页面...")
        collector._take_screenshot("user_entry_test_before")
        
        print("🎯 测试点击用户条目（带坐标标记）...")
        if collector.debug_click_coordinate('search_flow.user_entry'):
            print("✅ 用户条目点击成功！")
            print(f"📂 截图保存在: {collector.screenshots_dir}")
            print("📋 查看以下文件验证坐标:")
            print("   - user_entry_test_before.png (点击前的用户搜索结果)")
            print("   - debug_marked_*.png (带红色标记的用户条目)")
            print("   - debug_after_*.png (点击后状态 - 应进入用户主页)")
            
            print()
            print("🔍 验证要点:")
            print("   - 红色标记是否准确指向用户信息区域")
            print("   - 点击后是否成功进入用户主页")
            print("   - 用户主页是否显示正确的用户信息")
            return True
        else:
            print("❌ 用户条目点击失败")
            print("💡 调试建议:")
            print("   - 查看生成的标记截图确认红色标记位置")
            print("   - 如位置不准确，修改config.yaml中的坐标值:")
            print("     coordinates.search_flow.user_entry.primary: [x, y]")
            print("   - 可以尝试备用坐标或调整主坐标")
            return False
            
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 用户条目坐标测试说明:")
    print("  此测试用于验证用户搜索结果中具体用户条目的坐标")
    print("  使用步骤:")
    print("  1. 在小红书中搜索用户（如小红书号：26960695241）")
    print("  2. 点击'用户'标签切换到用户搜索结果")
    print("  3. 确保能看到用户列表（包含头像、用户名、粉丝数等）")
    print("  4. 运行此测试验证用户条目坐标")
    print()
    print("  成功标准:")
    print("  - 红色标记准确显示在用户信息区域（头像或用户名附近）")
    print("  - 点击后成功进入该用户的主页")
    print("=" * 40)
    print()
    
    success = test_user_entry()
    
    if success:
        print("\\n✅ 用户条目坐标测试完成")
        print("💡 如果红色标记准确在用户信息区域，坐标配置正确")
    else:
        print("\\n❌ 测试失败，请检查:")
        print("   - 是否在用户搜索结果页面")
        print("   - 用户列表是否正确显示")
        print("   - 坐标配置是否准确")

if __name__ == "__main__":
    main()