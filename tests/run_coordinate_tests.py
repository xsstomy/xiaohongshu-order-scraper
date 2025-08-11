#!/usr/bin/env python3
"""
坐标测试运行脚本

运行所有坐标相关的测试
"""

import sys
import subprocess
from pathlib import Path

def run_coordinate_tests():
    """运行坐标测试"""
    
    print("🎯 运行坐标测试套件")
    print("=" * 40)
    
    tests_dir = Path(__file__).parent
    coordinate_tests = [
        "coordinates/test_home_search_button.py",
        "coordinates/test_search_page_button.py", 
        "coordinates/test_user_tab.py",
        "coordinates/test_user_entry.py",
        "coordinates/test_shop_button_simple.py",
        "coordinates/test_sales_sort_button_simple.py",
    ]
    
    for test_file in coordinate_tests:
        test_path = tests_dir / test_file
        if test_path.exists():
            print(f"\\n🧪 运行: {test_file}")
            print("-" * 30)
            
            try:
                result = subprocess.run([
                    sys.executable, str(test_path)
                ], cwd=str(tests_dir.parent))
                
                if result.returncode == 0:
                    print(f"✅ {test_file} 测试通过")
                else:
                    print(f"❌ {test_file} 测试失败")
                    
            except Exception as e:
                print(f"❌ 运行 {test_file} 出错: {e}")
        else:
            print(f"⚠️ 测试文件不存在: {test_file}")
    
    print("\\n🎉 坐标测试套件运行完成")

if __name__ == "__main__":
    run_coordinate_tests()