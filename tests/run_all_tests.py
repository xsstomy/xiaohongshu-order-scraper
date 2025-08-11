#!/usr/bin/env python3
"""
主测试运行脚本

提供交互式菜单运行不同类型的测试
"""

import sys
import subprocess
from pathlib import Path

def show_test_menu():
    """显示测试菜单"""
    print("🍓 小红书测试套件")
    print("=" * 40)
    print("选择要运行的测试类型:")
    print("1. 🎯 坐标测试 - 验证UI元素坐标准确性")
    print("2. 🔄 流程测试 - 测试功能流程")
    print("3. 🔗 集成测试 - 搜索流程测试（首页到搜索结果）")
    print("4. 📊 端到端数据采集 - 完整自动化数据采集流程（首页到销量截图）")
    print("5. 🛠️ 手动测试工具 - 交互式调试")
    print("6. 📋 查看测试说明")
    print("0. 退出")
    print("-" * 40)

def run_coordinate_tests():
    """运行坐标测试"""
    print("🎯 运行坐标测试...")
    tests_dir = Path(__file__).parent
    subprocess.run([sys.executable, str(tests_dir / "run_coordinate_tests.py")])

def run_flow_tests():
    """运行流程测试"""
    print("🔄 运行流程测试...")
    tests_dir = Path(__file__).parent
    subprocess.run([sys.executable, str(tests_dir / "run_flow_tests.py")])

def run_integration_tests():
    """运行集成测试"""
    print("🔗 运行集成测试...")
    tests_dir = Path(__file__).parent
    subprocess.run([sys.executable, str(tests_dir / "integration" / "test_complete_search_flow.py")])

def run_end_to_end_data_collection():
    """运行端到端数据采集测试"""
    print("📊 运行端到端数据采集测试...")
    tests_dir = Path(__file__).parent
    subprocess.run([sys.executable, str(tests_dir / "integration" / "test_end_to_end_data_collection.py")])

def run_manual_tools():
    """运行手动测试工具"""
    print("🛠️ 启动手动测试工具...")
    tests_dir = Path(__file__).parent
    subprocess.run([sys.executable, str(tests_dir / "manual" / "test_step_by_step.py")])

def show_test_guide():
    """显示测试指南"""
    print("📋 测试使用指南")
    print("=" * 40)
    print()
    print("🎯 坐标测试 - 验证UI坐标准确性")
    print("   适用场景: 调试点击位置，验证坐标配置")
    print("   使用方法: 手动设置应用到目标页面，运行测试查看标记截图")
    print()
    print("🔄 流程测试 - 测试单个功能")
    print("   适用场景: 验证输入、点击等基础功能")
    print("   使用方法: 确保应用在正确状态下运行测试")
    print()
    print("🔗 集成测试 - 搜索流程测试")
    print("   适用场景: 验证基础搜索功能完整性")
    print("   测试范围: 首页搜索按钮 → 搜索页面 → 输入用户ID → 搜索结果")
    print("   使用方法: 应用需在首页状态，自动执行搜索流程")
    print("   ⚠️ 注意: 此测试不包含用户标签点击、店铺访问等后续步骤")
    print()
    print("📊 端到端数据采集 - 完整自动化数据采集")
    print("   适用场景: 完整的竞争对手数据采集业务流程")
    print("   测试范围: 首页 → 搜索 → 用户标签 → 用户条目 → 店铺页面 → 销量排序 → 数据截图")
    print("   使用方法: 应用需在首页状态，包含用户交互输入和最终数据截图")
    print("   采集目标: 竞争对手店铺商品销量数据")
    print("   🎯 推荐: 如需完整数据采集功能，请选择此选项")
    print()
    print("🛠️ 手动测试工具 - 交互式调试")
    print("   适用场景: 逐步调试，选择性测试单个功能")
    print("   使用方法: 根据菜单选择要测试的功能")
    print()
    print("📝 注意事项:")
    print("   - 确保Android设备已连接")
    print("   - 确保Appium服务运行在端口4723")
    print("   - 测试前手动设置应用到正确页面状态")
    print("   - 查看logs/screenshots/目录下的测试截图")

def main():
    """主函数"""
    
    while True:
        show_test_menu()
        
        try:
            choice = input("请选择 (0-6): ").strip()
            print()
            
            if choice == "0":
                print("👋 退出测试套件")
                break
            elif choice == "1":
                run_coordinate_tests()
            elif choice == "2":
                run_flow_tests()
            elif choice == "3":
                run_integration_tests()
            elif choice == "4":
                run_end_to_end_data_collection()
            elif choice == "5":
                run_manual_tools()
            elif choice == "6":
                show_test_guide()
            else:
                print("❌ 无效选择，请重新输入")
                continue
                
        except KeyboardInterrupt:
            print("\\n👋 用户中断，退出测试")
            break
        except Exception as e:
            print(f"❌ 出错: {e}")
        
        if choice != "6":  # 不是查看说明
            print("\\n" + "="*40)
            input("按回车键继续...")
            print()

if __name__ == "__main__":
    main()