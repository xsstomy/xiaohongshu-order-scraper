#!/usr/bin/env python3
"""
测试启动小红书首页Activity功能

专门测试使用adb直接启动小红书首页Activity的功能
验证启动命令是否正确执行，以及启动结果验证
"""

import sys
import time
from datetime import datetime
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_launch_home_activity():
    """测试直接启动小红书首页Activity"""
    
    print("🚀 测试启动小红书首页Activity")
    print("=" * 50)
    
    collector = CompetitorShopCollector()
    
    try:
        # 显示设备信息
        device_config = config_manager.config.get('device', {})
        print("📱 设备信息:")
        print(f"   设备名称: {device_config.get('device_name', 'Unknown')}")
        print(f"   设备UDID: {device_config.get('udid', 'Not configured')}")
        print(f"   应用包名: {device_config.get('app_package', 'Unknown')}")
        print()
        
        # 测试启动Activity
        print("🧪 测试1: 直接启动首页Activity")
        print("-" * 30)
        
        start_time = datetime.now()
        success = collector.launch_home_activity()
        duration = (datetime.now() - start_time).total_seconds()
        
        if success:
            print("✅ 启动测试成功!")
            print(f"⏱️  耗时: {duration:.1f}秒")
        else:
            print("❌ 启动测试失败!")
            print(f"⏱️  耗时: {duration:.1f}秒")
        
        print()
        
        # 测试验证功能（需要Appium连接）
        print("🧪 测试2: 启动并验证应用状态")
        print("-" * 30)
        
        print("📱 尝试连接Appium进行验证...")
        try:
            # 使用connect_to_current_app而不是connect，避免重启应用
            if collector.connect_to_current_app():
                print("✅ Appium连接成功")
                
                # 再次测试启动，这次会有验证功能
                start_time = datetime.now()
                success_with_verification = collector.launch_home_activity()
                duration_with_verification = (datetime.now() - start_time).total_seconds()
                
                if success_with_verification:
                    print("✅ 带验证的启动测试成功!")
                    print(f"⏱️  耗时: {duration_with_verification:.1f}秒")
                    
                    # 可选：截图记录
                    try:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        screenshot_name = f"launch_home_test_{timestamp}.png"
                        screenshot_path = collector.screenshots_dir / screenshot_name
                        
                        if collector._adb_screenshot(str(screenshot_path)):
                            print(f"📸 测试截图已保存: {screenshot_name}")
                        else:
                            print("⚠️ 截图保存失败")
                    except Exception as e:
                        print(f"⚠️ 截图功能出错: {e}")
                        
                else:
                    print("❌ 带验证的启动测试失败!")
                    
            else:
                print("⚠️ Appium连接失败，跳过验证测试")
                print("💡 提示: 确保Appium服务运行在4723端口")
                
        except Exception as e:
            print(f"⚠️ 验证测试出错: {e}")
        
        print()
        
        # 测试结果总结
        print("📊 测试结果总结")
        print("=" * 50)
        
        if success:
            print("✅ 基础启动功能：正常")
            print("💡 adb命令能够成功执行")
            print("📱 小红书首页Activity启动正常")
        else:
            print("❌ 基础启动功能：异常")
            print("💡 可能原因:")
            print("   - ADB未正确配置")
            print("   - 设备未连接")
            print("   - 小红书应用未安装")
            print("   - Activity名称配置错误")
        
        print()
        print("🔧 故障排除建议:")
        print("1. 检查ADB连接: adb devices")
        print("2. 检查应用安装: adb shell pm list packages | grep xingin")
        print("3. 手动测试启动: adb shell am start -n com.xingin.xhs/.index.v2.IndexActivityV2")
        print("4. 检查Activity名称是否正确")
        
        return success
        
    except KeyboardInterrupt:
        print("\n⚠️ 测试被用户中断")
        return False
    except Exception as e:
        print(f"\n❌ 测试过程出错: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # 清理连接
        collector.disconnect()
        print("\n📱 测试完成，连接已断开")

def main():
    """主函数"""
    
    print("📋 启动小红书首页Activity测试说明:")
    print("  此测试专门验证使用adb直接启动小红书首页的功能")
    print("  包含基础启动测试和带验证的启动测试两个部分")
    print()
    print("  测试内容:")
    print("  1. 基础启动: 仅执行adb启动命令")
    print("  2. 验证启动: 启动后验证应用状态")
    print("  3. 截图记录: 保存启动后的界面截图")
    print()
    print("  前置条件:")
    print("  - Android设备已连接，ADB可用")
    print("  - 小红书应用已安装")
    print("  - 可选：Appium服务运行在4723端口（用于验证功能）")
    print("=" * 50)
    print()
    
    success = test_launch_home_activity()
    
    if success:
        print("\n🎉 启动功能测试通过！")
        print("🚀 adb启动小红书首页Activity功能正常")
    else:
        print("\n❌ 启动功能测试失败")
        print("💡 请检查设备连接和应用安装状态")

if __name__ == "__main__":
    main()