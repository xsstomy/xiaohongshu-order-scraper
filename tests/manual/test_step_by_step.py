#!/usr/bin/env python3
"""
分步测试工具

每次只测试一个步骤的功能：
- 只测试输入用户ID
- 只测试点击搜索按钮
- 只测试点击用户标签
- 等等...
"""

import sys
import time
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def test_input_only():
    """只测试输入用户ID功能"""
    print("⌨️ 测试：输入用户ID")
    print("-" * 30)
    
    collector = CompetitorShopCollector()
    
    try:
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            return False
        
        print("✅ 连接成功")
        
        # 截图当前状态
        collector._take_screenshot("input_test_before")
        
        # 输入测试用户ID
        test_user_id = "26960695241"
        print(f"输入用户ID: {test_user_id}")
        
        if collector._adb_input_text(test_user_id):
            print("✅ 输入成功")
            time.sleep(1)
            collector._take_screenshot("input_test_after")
            return True
        else:
            print("❌ 输入失败")
            return False
            
    finally:
        collector.disconnect()

def test_search_button_only():
    """只测试点击搜索按钮功能"""
    print("🎯 测试：点击搜索按钮")
    print("-" * 30)
    
    collector = CompetitorShopCollector()
    
    try:
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            return False
        
        print("✅ 连接成功")
        
        # 获取搜索按钮坐标
        search_coord = config_manager.get_coordinate('search_flow.search_execute_button')
        print(f"搜索按钮坐标: {search_coord}")
        
        # 截图当前状态
        collector._take_screenshot("search_button_test_before")
        
        # 点击搜索按钮（带标记）
        if collector.debug_mode:
            success = collector.debug_click_coordinate('search_flow.search_execute_button')
        else:
            x, y = search_coord
            success = collector._adb_tap(x, y)
        
        if success:
            print("✅ 点击成功")
            time.sleep(2)
            collector._take_screenshot("search_button_test_after")
            return True
        else:
            print("❌ 点击失败")
            return False
            
    finally:
        collector.disconnect()

def test_home_search_button_only():
    """只测试点击首页搜索按钮功能"""
    print("🎯 测试：点击首页搜索按钮")
    print("-" * 30)
    
    collector = CompetitorShopCollector()
    
    try:
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            return False
        
        print("✅ 连接成功")
        
        # 获取首页搜索按钮坐标
        search_coord = config_manager.get_coordinate('search_flow.search_button')
        print(f"首页搜索按钮坐标: {search_coord}")
        
        # 截图当前状态
        collector._take_screenshot("home_search_test_before")
        
        # 点击首页搜索按钮（带标记）
        if collector.debug_mode:
            success = collector.debug_click_coordinate('search_flow.search_button')
        else:
            x, y = search_coord
            success = collector._adb_tap(x, y)
        
        if success:
            print("✅ 点击成功")
            time.sleep(2)
            collector._take_screenshot("home_search_test_after")
            return True
        else:
            print("❌ 点击失败")
            return False
            
    finally:
        collector.disconnect()

def show_menu():
    """显示测试菜单"""
    print("🍓 小红书分步功能测试")
    print("=" * 40)
    print("选择要测试的功能:")
    print("1. 只测试输入用户ID")
    print("2. 只测试点击搜索页面搜索按钮")  
    print("3. 只测试点击首页搜索按钮")
    print("0. 退出")
    print("-" * 40)

def main():
    """主函数"""
    
    while True:
        show_menu()
        
        try:
            choice = input("请选择 (0-3): ").strip()
            print()
            
            if choice == "0":
                print("👋 退出测试")
                break
            elif choice == "1":
                test_input_only()
            elif choice == "2":
                test_search_button_only()
            elif choice == "3":
                test_home_search_button_only()
            else:
                print("❌ 无效选择，请重新输入")
                continue
                
        except KeyboardInterrupt:
            print("\n👋 用户中断，退出测试")
            break
        except Exception as e:
            print(f"❌ 出错: {e}")
        
        print("\n" + "="*40)
        input("按回车键继续...")
        print()

if __name__ == "__main__":
    main()