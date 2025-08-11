#!/usr/bin/env python3
"""
流程测试运行脚本

运行所有流程相关的测试
"""

import sys
import subprocess
from pathlib import Path

def run_flow_tests():
    """运行流程测试"""
    
    print("🔄 运行流程测试套件")
    print("=" * 40)
    
    tests_dir = Path(__file__).parent
    flow_tests = [
        "flow/test_input_function.py",
        "flow/test_user_flow.py",
    ]
    
    for test_file in flow_tests:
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
    
    print("\\n🎉 流程测试套件运行完成")

if __name__ == "__main__":
    run_flow_tests()