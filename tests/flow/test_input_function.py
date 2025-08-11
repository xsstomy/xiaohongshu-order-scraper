#!/usr/bin/env python3
"""
输入功能测试

测试在当前页面状态下输入用户ID的功能
不会重启应用，保持当前页面状态
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector

def test_input_function():
    """测试输入功能"""
    
    print("⌨️ 测试输入用户ID功能")
    print("=" * 30)
    
    collector = CompetitorShopCollector()
    
    try:
        print("📱 连接到当前应用状态...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            print("请确保:")
            print("  - Android设备已连接")
            print("  - Appium服务运行在端口4723")
            print("  - 小红书应用已打开，光标在输入框中")
            return False
        
        print("✅ 连接成功")
        
        # 截图输入前状态
        print("📸 截图输入前状态...")
        collector._take_screenshot("input_test_before")
        
        # 测试输入用户ID
        test_user_id = "26960695241"
        print(f"⌨️ 输入测试用户ID: {test_user_id}")
        
        if collector._adb_input_text(test_user_id):
            print("✅ 输入成功")
            
            # 等待输入完成
            import time
            time.sleep(1)
            
            # 截图输入后状态
            print("📸 截图输入后状态...")
            collector._take_screenshot("input_test_after")
            
            print(f"📂 截图保存在: {collector.screenshots_dir}")
            print("📋 生成的文件:")
            print("   - input_test_before.png (输入前)")
            print("   - input_test_after.png (输入后)")
            
            return True
        else:
            print("❌ 输入失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试出错: {e}")
        return False
        
    finally:
        collector.disconnect()
        print("📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 输入功能测试说明:")
    print("  此测试专门验证文字输入功能")
    print("  要求:")
    print("  - 手机已在可输入文字的页面")
    print("  - 输入框已获得焦点（有光标）")
    print("  - 可以是搜索页面、聊天框等任何输入场景")
    print()
    
    success = test_input_function()
    
    if success:
        print("\\n✅ 输入功能测试成功")
        print("💡 查看生成的截图确认:")
        print("   - 用户ID是否正确显示在输入框中")
        print("   - 文字是否完整输入")
    else:
        print("\\n❌ 输入功能测试失败")
        print("💡 可能的原因:")
        print("   - 输入框没有获得焦点")
        print("   - 设备连接问题")
        print("   - 应用状态不正确")

if __name__ == "__main__":
    main()