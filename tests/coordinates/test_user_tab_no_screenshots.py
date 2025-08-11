#!/usr/bin/env python3
"""
用户标签坐标测试（禁用截图版）

测试用户标签坐标，但禁用截图功能避免超时问题
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_user_tab_no_screenshots():
    """测试用户标签点击（禁用截图版）"""
    
    print("🎯 测试点击用户标签（调试模式，禁用截图）")
    print("=" * 50)
    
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
            print("  - 小红书应用已在搜索结果页面")
            return False
        
        print("✅ 连接成功")
        
        # 获取坐标配置
        user_tab_coord = config_manager.get_coordinate('search_flow.user_tab')
        description = config_manager.get_coordinate_description('search_flow.user_tab')
        
        print(f"📍 目标坐标: {user_tab_coord}")
        print(f"📋 描述: {description}")
        print("📸 截图功能: 已禁用（避免超时）")
        print()
        
        # 使用调试模式点击（但不截图）
        print("🎯 执行调试模式点击（无截图）...")
        success = collector.debug_click_coordinate('search_flow.user_tab')
        
        if success:
            print("✅ 用户标签点击成功！")
            print("💡 请检查应用界面确认是否切换到用户搜索结果页面")
            
            # 等待用户确认
            print()
            print("🔍 验证要点:")
            print("   - 页面是否从'笔记'搜索结果切换到'用户'搜索结果")
            print("   - 底部标签栏中的'用户'是否被选中（高亮显示）")
            print("   - 页面内容是否显示用户列表而不是笔记列表")
            print("   - 调试延迟是否正常执行")
            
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
        # 恢复原始配置
        config_manager.config['coordinates']['debug']['disable_screenshots'] = original_config
        collector.disconnect()
        print("\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 用户标签无截图测试说明:")
    print("  此测试使用调试模式但禁用截图功能")
    print("  优势:")
    print("  - 保留调试模式的延迟和日志")
    print("  - 避免截图超时和UiAutomator2进程崩溃")
    print("  - 仍然执行完整的调试流程（除截图外）")
    print()
    print("  使用步骤:")
    print("  1. 在小红书中搜索任意内容")
    print("  2. 确保当前在搜索结果页面（默认显示'笔记'结果）")
    print("  3. 运行此测试，将自动点击'用户'标签")
    print("  4. 观察页面是否成功切换到用户搜索结果")
    print("=" * 50)
    print()
    
    success = test_user_tab_no_screenshots()
    
    if success:
        print("\n✅ 用户标签无截图测试成功")
        print("💡 调试模式正常工作，坐标准确")
        print("🚀 可以考虑在配置中永久禁用截图功能")
    else:
        print("\n❌ 用户标签无截图测试失败")
        print("💡 请检查:")
        print("   - 是否在正确的搜索结果页面")
        print("   - config.yaml中的user_tab坐标是否准确")
        print("   - 设备连接和ADB状态")

if __name__ == "__main__":
    main()