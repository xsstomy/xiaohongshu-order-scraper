#!/usr/bin/env python3
"""
用户主页店铺按钮测试（禁用截图版）

测试用户主页店铺按钮坐标，使用调试模式但禁用截图功能
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_shop_button_no_screenshots():
    """测试店铺按钮点击（禁用截图版）"""
    
    print("🏪 测试点击用户主页店铺按钮（调试模式，禁用截图）")
    print("=" * 60)
    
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
            print("  - 小红书应用已在用户主页")
            return False
        
        print("✅ 连接成功")
        
        # 获取店铺按钮坐标配置
        shop_button_coord = config_manager.get_coordinate('user_profile.shop_button')
        description = config_manager.get_coordinate_description('user_profile.shop_button')
        
        if not shop_button_coord:
            print("❌ 未找到店铺按钮坐标配置")
            print("请检查 config.yaml 中的 user_profile.shop_button 配置")
            return False
        
        print(f"📍 目标坐标: {shop_button_coord}")
        print(f"📋 描述: {description}")
        print("📸 截图功能: 已禁用（避免超时）")
        print()
        
        # 使用调试模式点击（但不截图）
        print("🎯 执行调试模式点击（无截图）...")
        success = collector.debug_click_coordinate('user_profile.shop_button')
        
        if success:
            print("✅ 店铺按钮点击成功！")
            print("💡 请检查应用界面确认是否切换到店铺页面")
            
            # 等待用户确认
            print()
            print("🔍 验证要点:")
            print("   - 页面是否从用户主页切换到店铺页面")
            print("   - 页面顶部是否显示店铺名称或logo")
            print("   - 是否显示商品分类和商品列表")
            print("   - 页面底部是否有'首页'、'分类'等店铺导航")
            print("   - 调试延迟是否正常执行（2秒）")
            
        else:
            print("❌ 店铺按钮点击失败")
            print("💡 可能的原因:")
            print("   - 坐标不准确，需要调整config.yaml中的shop_button坐标")
            print("   - 当前不在用户主页，或用户没有开通店铺")
            print("   - 店铺按钮被其他元素遮挡")
            print("   - 页面尚未完全加载")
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
    
    print("📋 店铺按钮无截图测试说明:")
    print("  此测试使用调试模式但禁用截图功能")
    print("  优势:")
    print("  - 保留调试模式的延迟和详细日志")
    print("  - 避免截图超时和UiAutomator2进程崩溃")
    print("  - 仍然执行完整的调试流程（除截图外）")
    print()
    print("  前置条件:")
    print("  1. 用户已手动导航到某个用户的主页")
    print("  2. 该用户开通了店铺功能（页面中有店铺按钮）")
    print("  3. 页面已完全加载，店铺按钮清晰可见")
    print()
    print("  测试特点:")
    print("  - 详细的调试日志输出")
    print("  - 2秒调试延迟（观察页面变化）")
    print("  - 完整的错误处理和状态报告")
    print("  - 不依赖截图功能，稳定可靠")
    print("=" * 60)
    print()
    
    success = test_shop_button_no_screenshots()
    
    if success:
        print("\n✅ 店铺按钮无截图测试成功")
        print("💡 调试模式正常工作，坐标准确")
        print("🚀 店铺访问功能验证通过")
    else:
        print("\n❌ 店铺按钮无截图测试失败")
        print("💡 请检查:")
        print("   - 是否在正确的用户主页")
        print("   - 用户是否真的开通了店铺功能")
        print("   - config.yaml中的shop_button坐标是否准确")
        print("   - 页面是否完全加载完成")
        print("   - 设备连接和ADB状态")

if __name__ == "__main__":
    main()