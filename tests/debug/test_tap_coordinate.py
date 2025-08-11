#!/usr/bin/env python3
"""
tap_coordinate 方法专项测试
快速诊断 Appium 坐标点击功能是否正常
"""

import sys
import time
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.automation.appium_controller import AppiumController

def test_tap_coordinate():
    """测试 tap_coordinate 方法"""
    print("🧪 tap_coordinate 专项测试")
    print("=" * 50)
    
    controller = AppiumController()
    
    try:
        # 1. 连接测试
        print("📱 连接设备...")
        if not controller.connect():
            print("❌ 连接失败")
            return
        print("✅ 连接成功")
        
        # 2. 测试安全坐标（屏幕中央空白区域）
        print("\n📍 测试1: 安全坐标 (1000, 146) - 屏幕中央空白区域")
        print("⏰ 开始测试...")
        start_time = time.time()
        success = controller.tap_coordinate(1000, 146)
        elapsed = time.time() - start_time
        print(f"结果: {'✅ 成功' if success else '❌ 失败'} (耗时: {elapsed:.2f}s)")
        
        if not success:
            print("❌ 安全坐标都失败，tap_coordinate方法异常")
            return
        
        time.sleep(2)  # 给设备响应时间
        
        # 3. 测试销量按钮坐标
        print("\n📍 测试2: 销量按钮坐标 (243, 760)")
        print("⏰ 开始测试...")
        start_time = time.time()
        success = controller.tap_coordinate(243, 760)
        elapsed = time.time() - start_time
        print(f"结果: {'✅ 成功' if success else '❌ 失败'} (耗时: {elapsed:.2f}s)")
        
        time.sleep(2)
        
        # 4. 测试搜索按钮坐标（集成流程卡死的位置）
        print("\n📍 测试3: 搜索按钮坐标 (1000, 146) - 集成流程卡死点")
        print("⏰ 开始测试...")
        start_time = time.time()
        success = controller.tap_coordinate(1000, 146)
        elapsed = time.time() - start_time
        print(f"结果: {'✅ 成功' if success else '❌ 失败'} (耗时: {elapsed:.2f}s)")
        
        time.sleep(2)
        
        # 5. 测试边界坐标
        print("\n📍 测试4: 边界坐标 (100, 100) - 屏幕左上角")
        print("⏰ 开始测试...")
        start_time = time.time()
        success = controller.tap_coordinate(100, 100)
        elapsed = time.time() - start_time
        print(f"结果: {'✅ 成功' if success else '❌ 失败'} (耗时: {elapsed:.2f}s)")
        
        print("\n" + "=" * 50)
        print("🎉 所有测试完成")
        print("📊 结论:")
        print("  - 如果全部成功: tap_coordinate方法正常，问题是集成流程页面状态")
        print("  - 如果部分失败: 可能是坐标不准确")
        print("  - 如果全部失败: tap_coordinate方法有问题")
        
    except Exception as e:
        print(f"❌ 测试过程出错: {e}")
        import traceback
        print(f"异常详情: {traceback.format_exc()}")
    finally:
        print("\n📱 断开连接...")
        controller.disconnect()
        print("✅ 连接已断开")

if __name__ == "__main__":
    print("🚀 启动 tap_coordinate 专项测试")
    print("📋 测试目的: 验证 Appium 坐标点击是否正常工作")
    print("🎯 这将帮助判断集成流程卡死是否因为 tap_coordinate 问题")
    print()
    
    test_tap_coordinate()