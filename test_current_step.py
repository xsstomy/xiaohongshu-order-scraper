#!/usr/bin/env python3
"""
当前步骤快速测试入口

用于快速测试当前正在调试的功能
"""

import sys
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager

def quick_test():
    """快速测试当前步骤"""
    
    print("🎯 快速测试当前步骤")
    print("=" * 30)
    
    collector = CompetitorShopCollector()
    
    try:
        print("📱 连接到当前应用...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            return False
        
        print("✅ 连接成功")
        
        # 根据需要修改这里的测试内容
        # 可选的测试项目：
        
        # 1. 测试搜索页面搜索按钮
        # print("🎯 测试搜索页面搜索按钮...")
        # success = collector.debug_click_coordinate('search_flow.search_execute_button')
        
        # 2. 测试用户标签按钮
        # print("🎯 测试用户标签按钮...")
        # success = collector.debug_click_coordinate('search_flow.user_tab')
        
        # 3. 测试用户条目点击
        # print("🎯 测试用户条目点击...")
        # success = collector.debug_click_coordinate('search_flow.user_entry')
        
        # 4. 测试店铺按钮点击
        # print("🎯 测试店铺按钮点击...")
        # success = collector.debug_click_coordinate('user_profile.shop_button')
        
        # 5. 测试销量排序按钮点击（数据采集版）
        print("🎯 测试销量排序并截图获取商品信息...")
        
        # 直接调用数据采集测试的核心逻辑
        import subprocess
        result = subprocess.run([
            "python3", "tests/coordinates/test_sales_sort_with_screenshot.py"
        ], capture_output=True, text=True)
        
        success = result.returncode == 0
        if success:
            print("✅ 数据采集成功")
        else:
            print("❌ 数据采集失败")
            if result.stderr:
                print(f"错误信息: {result.stderr}")
        
        # 注意：由于使用了外部进程调用，collector对象在这里不适用
        return success
        
    finally:
        collector.disconnect()

if __name__ == "__main__":
    print("💡 这是快速测试入口文件")
    print("   根据当前调试的步骤修改test_current_step.py中的测试内容")
    print("   当前设置: 测试销量排序并截图获取商品信息（数据采集版）")
    print("   运行: python3 test_current_step.py")
    print()
    print("   当前功能: 数据采集")
    print("   - 点击销量排序按钮")
    print("   - 等待页面排序完成")
    print("   - 截图保存商品信息")
    print("   - 生成前后对比截图")
    print()
    print("   可选测试项目:")
    print("   - search_flow.search_execute_button (搜索页面搜索按钮)")  
    print("   - search_flow.user_tab (搜索结果页用户标签)")
    print("   - search_flow.user_entry (用户条目点击)")
    print("   - user_profile.shop_button (用户主页店铺按钮)")
    print("   - shop_page.sales_sort_button (店铺页销量排序按钮)")
    print("   - 数据采集版本 (当前): 销量排序+截图获取商品信息")
    print()
    
    quick_test()