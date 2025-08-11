#!/usr/bin/env python3
"""
首页搜索按钮坐标测试

测试小红书首页右上角搜索按钮的坐标准确性
生成带红色标记的截图用于验证坐标位置
"""

import sys
import time
from pathlib import Path

# 设置项目根目录路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.config import config_manager
from loguru import logger

def test_home_search_button():
    """测试首页搜索按钮坐标"""
    
    print("🎯 测试首页搜索按钮坐标")
    print("=" * 40)
    
    # 显示当前配置
    debug_config = config_manager.get_debug_config()
    print(f"🐛 调试模式: {debug_config.get('enabled', False)}")
    
    primary_coord = config_manager.get_coordinate('search_flow.search_button')
    backup_coord = config_manager.get_coordinate_backup('search_flow.search_button')
    description = config_manager.get_coordinate_description('search_flow.search_button')
    
    print(f"📍 坐标配置:")
    print(f"   描述: {description}")
    print(f"   主坐标: {primary_coord}")
    print(f"   备用坐标: {backup_coord}")
    
    # 创建采集器实例
    collector = CompetitorShopCollector()
    
    try:
        # 连接到设备
        print("📱 连接到小红书应用...")
        if not collector.connect():
            print("❌ 连接失败，请确保:")
            print("  - Android设备已连接")
            print("  - Appium服务正在运行")
            print("  - 小红书应用已安装")
            return False
        
        print("✅ 连接成功！")
        
        # 等待应用完全加载
        print("⏳ 等待应用加载...")
        time.sleep(3)
        
        # 测试搜索按钮坐标点击
        print("🎯 测试首页搜索按钮点击（带坐标标记）...")
        success = collector.debug_click_coordinate('search_flow.search_button')
        
        if success:
            print("✅ 首页搜索按钮点击成功！")
            print(f"📂 截图保存在: {collector.screenshots_dir}")
            print("📋 查看以下文件验证坐标:")
            print("   - debug_marked_*.png (带红色标记)")
            print("   - debug_after_*.png (点击后状态)")
            return True
        else:
            print("❌ 首页搜索按钮点击失败")
            print("💡 调试建议:")
            print("   - 查看生成的标记截图确认红色标记位置")
            print("   - 如果位置不对，修改config.yaml中的坐标")
            print("   - 坐标路径: coordinates.search_flow.search_button.primary")
            return False
        
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        return False
    
    finally:
        # 断开连接
        collector.disconnect()
        print("📱 连接已断开")

def show_coordinate_guide():
    """显示坐标调整指南"""
    
    print("📋 坐标调整指南:")
    print("=" * 40)
    print("1. 运行此测试脚本")
    print("2. 查看生成的标记截图 (debug_marked_*.png)")
    print("3. 确认红色标记是否在🔍搜索图标上")
    print("4. 如果位置不准确:")
    print("   - 打开 config/config.yaml")
    print("   - 找到 coordinates.search_flow.search_button.primary")
    print("   - 修改 [x, y] 坐标值")
    print("   - 重新运行测试")
    print("5. 重复步骤直到坐标准确")
    print("=" * 40)

def main():
    """主函数"""
    
    print("🍓 小红书首页搜索按钮坐标测试")
    print("=" * 50)
    
    # 显示调整指南
    show_coordinate_guide()
    
    print("\\n📋 使用说明:")
    print("  - 确保小红书应用在首页状态")
    print("  - 将测试首页右上角🔍搜索图标的坐标")
    print("  - 点击成功后会进入搜索页面")
    print()
    
    success = test_home_search_button()
    
    if success:
        print("\\n✅ 首页搜索按钮坐标测试完成")
        print("💡 如果红色标记准确在🔍图标上，坐标配置正确")
    else:
        print("\\n❌ 测试失败，请检查:")
        print("   - 设备连接状态")
        print("   - Appium服务是否运行")
        print("   - 坐标配置是否准确")

if __name__ == "__main__":
    main()