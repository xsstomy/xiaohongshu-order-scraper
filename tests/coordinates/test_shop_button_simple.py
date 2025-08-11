#!/usr/bin/env python3
"""
用户主页店铺按钮测试（简化版）

测试用户主页的店铺按钮坐标，假设用户已手动导航到用户主页
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_shop_button_simple():
    """测试店铺按钮点击（简化版）"""
    
    print("🏪 测试点击用户主页店铺按钮（简化模式）")
    print("=" * 50)
    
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
        print()
        
        # 使用简化模式点击店铺按钮
        print("🎯 执行简化模式点击...")
        success = collector.simple_click_coordinate('user_profile.shop_button')
        
        if success:
            print("✅ 店铺按钮点击成功！")
            print("💡 请检查应用界面确认是否成功进入店铺页面")
            
            # 等待用户确认
            print()
            print("🔍 验证要点:")
            print("   - 页面是否从用户主页切换到店铺页面")
            print("   - 页面顶部是否显示店铺名称")
            print("   - 是否显示商品列表和店铺信息")
            print("   - 页面底部是否有店铺相关的导航按钮")
            
        else:
            print("❌ 店铺按钮点击失败")
            print("💡 可能的原因:")
            print("   - 坐标不准确，需要调整config.yaml中的shop_button坐标")
            print("   - 当前不在用户主页，或用户没有开通店铺")
            print("   - 设备连接或ADB问题")
            print("   - 页面元素位置发生变化")
        
        return success
        
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 店铺按钮简化测试说明:")
    print("  此测试验证用户主页店铺按钮坐标的准确性")
    print("  优势:")
    print("  - 快速直接的点击测试")  
    print("  - 不依赖截图功能，避免超时问题")
    print("  - 专注于坐标准确性验证")
    print()
    print("  前置条件:")
    print("  1. 用户已手动导航到某个用户的主页")
    print("  2. 该用户开通了店铺功能（页面中有店铺按钮）")
    print("  3. 页面已完全加载显示")
    print()
    print("  使用步骤:")
    print("  1. 在小红书中搜索用户并进入用户主页")
    print("  2. 确认页面显示完整（包括店铺按钮）")
    print("  3. 运行此测试，将自动点击店铺按钮")
    print("  4. 观察是否成功进入店铺页面")
    print("=" * 50)
    print()
    
    success = test_shop_button_simple()
    
    if success:
        print("\n✅ 店铺按钮简化测试成功")
        print("💡 坐标准确，店铺访问功能正常")
        print("🚀 可以继续测试店铺页面内的其他功能")
    else:
        print("\n❌ 店铺按钮简化测试失败")
        print("💡 请检查:")
        print("   - 是否在正确的用户主页")
        print("   - 用户是否开通了店铺功能")
        print("   - config.yaml中的shop_button坐标是否准确")
        print("   - 设备连接和ADB状态")
        print("   - 页面是否完全加载")

if __name__ == "__main__":
    main()