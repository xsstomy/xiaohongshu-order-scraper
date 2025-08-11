#!/usr/bin/env python3
"""
用户标签坐标测试

测试搜索结果页面"用户"标签按钮的坐标准确性
生成带红色标记的截图用于验证坐标位置
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_user_tab():
    """测试用户标签坐标"""
    
    print("👥 测试搜索结果页用户标签坐标")
    print("=" * 40)
    
    collector = CompetitorShopCollector()
    
    try:
        print("📱 连接到当前应用...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            print("请确保:")
            print("  - Android设备已连接") 
            print("  - Appium服务运行在端口4723")
            print("  - 小红书应用已在搜索结果页面")
            return False
        
        print("✅ 连接成功")
        
        # 获取用户标签坐标配置
        coord = config_manager.get_coordinate('search_flow.user_tab')
        description = config_manager.get_coordinate_description('search_flow.user_tab')
        
        print(f"📍 坐标配置:")
        print(f"   坐标: {coord}")
        print(f"   描述: {description}")
        
        # 截图当前搜索结果页面状态
        print("📸 截图当前搜索结果页面...")
        collector._take_screenshot("user_tab_test_before")
        
        print("🎯 测试点击用户标签（带坐标标记）...")
        if collector.debug_click_coordinate('search_flow.user_tab'):
            print("✅ 用户标签点击成功！")
            print(f"📂 截图保存在: {collector.screenshots_dir}")
            print("📋 查看以下文件验证坐标:")
            print("   - user_tab_test_before.png (点击前的搜索结果页面)")
            print("   - debug_marked_*.png (带红色标记的用户标签)")
            print("   - debug_after_*.png (点击后状态 - 应显示用户搜索结果)")
            
            print()
            print("🔍 验证要点:")
            print("   - 红色标记是否准确指向'用户'标签")
            print("   - 点击后是否成功切换到用户搜索结果")
            print("   - 页面是否显示用户列表而非笔记列表")
            return True
        else:
            print("❌ 用户标签点击失败")
            print("💡 调试建议:")
            print("   - 查看生成的标记截图确认红色标记位置")
            print("   - 如位置不准确，修改config.yaml中的坐标值:")
            print("     coordinates.search_flow.user_tab.primary: [x, y]")
            return False
            
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 用户标签坐标测试说明:")
    print("  此测试用于验证搜索结果页面'用户'标签的坐标")
    print("  使用步骤:")
    print("  1. 在小红书中搜索任意内容（如用户ID）")
    print("  2. 进入搜索结果页面（默认显示'笔记'结果）")
    print("  3. 确保能看到顶部的'笔记'、'用户'、'话题'等标签")
    print("  4. 运行此测试验证'用户'标签坐标")
    print()
    print("  成功标准:")
    print("  - 红色标记准确显示在'用户'标签上")
    print("  - 点击后成功切换到用户搜索结果页面")
    print("=" * 40)
    print()
    
    success = test_user_tab()
    
    if success:
        print("\\n✅ 用户标签坐标测试完成")
        print("💡 如果红色标记准确在'用户'标签上，坐标配置正确")
    else:
        print("\\n❌ 测试失败，请检查:")
        print("   - 是否在搜索结果页面")
        print("   - '用户'标签是否可见")
        print("   - 坐标配置是否准确")

if __name__ == "__main__":
    main()