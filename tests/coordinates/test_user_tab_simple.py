#!/usr/bin/env python3
"""
用户标签坐标测试（简化版）

使用简化的点击方法测试用户标签坐标，不依赖截图功能
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_user_tab_simple():
    """测试用户标签点击（简化版）"""
    
    print("🎯 测试点击用户标签（简化模式，无截图）")
    print("=" * 50)
    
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
        description = config_manager.get_coordinate_description('search_flow.user_tab')
        
        print(f"📍 目标坐标: {user_tab_coord}")
        print(f"📋 描述: {description}")
        print()
        
        # 使用简化模式点击
        print("🎯 执行简化模式点击...")
        success = collector.simple_click_coordinate('search_flow.user_tab')
        
        if success:
            print("✅ 用户标签点击成功！")
            print("💡 请检查应用界面确认是否切换到用户搜索结果页面")
            
            # 等待用户确认
            print()
            print("🔍 验证要点:")
            print("   - 页面是否从'笔记'搜索结果切换到'用户'搜索结果")
            print("   - 底部标签栏中的'用户'是否被选中（高亮显示）")
            print("   - 页面内容是否显示用户列表而不是笔记列表")
            
        else:
            print("❌ 用户标签点击失败")
            print("💡 可能的原因:")
            print("   - 坐标不准确，需要调整config.yaml中的user_tab坐标")
            print("   - 应用不在正确的搜索结果页面")
            print("   - 设备连接或ADB问题")
        
        return success
        
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 用户标签简化测试说明:")
    print("  此测试使用简化模式（无截图）验证用户标签坐标")
    print("  优势:")
    print("  - 不依赖截图功能，避免超时问题")
    print("  - 快速直接的点击测试")
    print("  - 专注于坐标准确性验证")
    print()
    print("  使用步骤:")
    print("  1. 在小红书中搜索任意内容")
    print("  2. 确保当前在搜索结果页面（默认显示'笔记'结果）")
    print("  3. 运行此测试，将自动点击'用户'标签")
    print("  4. 观察页面是否成功切换到用户搜索结果")
    print("=" * 50)
    print()
    
    success = test_user_tab_simple()
    
    if success:
        print("\n✅ 用户标签简化测试成功")
        print("💡 坐标准确，功能正常")
    else:
        print("\n❌ 用户标签简化测试失败")
        print("💡 请检查:")
        print("   - 是否在正确的搜索结果页面")
        print("   - config.yaml中的user_tab坐标是否准确")
        print("   - 设备连接和ADB状态")

if __name__ == "__main__":
    main()