#!/usr/bin/env python3
"""
用户访问流程测试

测试从搜索结果到用户主页的完整流程：
1. 点击搜索结果页的"用户"标签
2. 点击具体的用户条目
3. 进入用户主页
"""

import sys
import time
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_user_access_flow():
    """测试用户访问完整流程"""
    
    print("👥 测试用户访问完整流程")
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
        
        # 获取坐标配置
        user_tab_coord = config_manager.get_coordinate('search_flow.user_tab')
        user_entry_coord = config_manager.get_coordinate('search_flow.user_entry')
        
        print(f"📍 坐标配置:")
        print(f"   用户标签坐标: {user_tab_coord}")
        print(f"   用户条目坐标: {user_entry_coord}")
        
        # 步骤1: 截图初始搜索结果页面
        print("\\n📸 步骤1: 截图初始搜索结果页面...")
        collector._take_screenshot("user_flow_01_search_results")
        
        # 步骤2: 点击"用户"标签
        print("\\n🎯 步骤2: 点击'用户'标签...")
        if not collector.debug_click_coordinate('search_flow.user_tab'):
            print("❌ 用户标签点击失败")
            return False
        
        print("✅ 用户标签点击成功")
        time.sleep(2)  # 等待页面切换
        
        # 步骤3: 截图用户搜索结果页面
        print("\\n📸 步骤3: 截图用户搜索结果页面...")
        collector._take_screenshot("user_flow_02_user_results")
        
        # 步骤4: 点击用户条目
        print("\\n🎯 步骤4: 点击用户条目...")
        if not collector.debug_click_coordinate('search_flow.user_entry'):
            print("❌ 用户条目点击失败")
            return False
        
        print("✅ 用户条目点击成功")
        time.sleep(3)  # 等待用户主页加载
        
        # 步骤5: 截图用户主页
        print("\\n📸 步骤5: 截图用户主页...")
        collector._take_screenshot("user_flow_03_user_profile")
        
        print("\\n🎉 用户访问完整流程测试完成！")
        print(f"📂 截图保存在: {collector.screenshots_dir}")
        print("📋 生成的文件:")
        print("   - user_flow_01_search_results.png (初始搜索结果)")
        print("   - debug_marked_*用户标签*.png (用户标签标记)")
        print("   - user_flow_02_user_results.png (用户搜索结果)")
        print("   - debug_marked_*用户条目*.png (用户条目标记)")
        print("   - user_flow_03_user_profile.png (用户主页)")
        
        print("\\n🔍 验证要点:")
        print("   1. 用户标签标记是否准确指向'用户'按钮")
        print("   2. 点击后是否成功显示用户搜索结果")
        print("   3. 用户条目标记是否准确指向用户信息区域")
        print("   4. 点击后是否成功进入用户主页")
        print("   5. 用户主页是否显示完整的用户信息")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("\\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 用户访问流程测试说明:")
    print("  此测试验证从搜索结果到用户主页的完整访问流程")
    print("  使用步骤:")
    print("  1. 在小红书中搜索用户相关内容")
    print("  2. 进入搜索结果页面（默认显示'笔记'结果）")
    print("  3. 运行此测试，将自动执行:")
    print("     - 点击'用户'标签")
    print("     - 点击具体用户条目")
    print("     - 进入用户主页")
    print()
    print("  成功标准:")
    print("  - 每个步骤的坐标标记都准确")
    print("  - 成功完成页面间的跳转")
    print("  - 最终成功进入用户主页")
    print("=" * 40)
    print()
    
    success = test_user_access_flow()
    
    if success:
        print("\\n✅ 用户访问流程测试成功")
        print("💡 检查生成的截图确认每个步骤都正确执行")
    else:
        print("\\n❌ 用户访问流程测试失败")
        print("💡 检查:")
        print("   - 是否在正确的搜索结果页面")
        print("   - 坐标配置是否准确")
        print("   - 网络和应用状态是否正常")

if __name__ == "__main__":
    main()