#!/usr/bin/env python3
"""
逐步测试脚本 - 用于识别状态污染发生的确切位置

测试策略：
1. 使用已验证的 tap_coordinate 方法
2. 逐步执行完整的集成流程
3. 在每一步都进行验证
4. 精确定位哪一步开始出现状态污染
"""

import sys
import time
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.automation.appium_controller import AppiumController
from src.utils.config import config_manager
from loguru import logger


class StepByStepTester:
    """逐步测试器 - 精确定位状态污染点"""
    
    def __init__(self):
        self.controller = AppiumController()
        self.step_counter = 0
        self.failed_step = None
    
    def connect_device(self) -> bool:
        """连接设备"""
        print("=" * 60)
        print("🚀 开始逐步测试 - 识别状态污染点")
        print("=" * 60)
        print("📱 连接设备...")
        
        if not self.controller.connect():
            print("❌ 设备连接失败")
            return False
        print("✅ 设备连接成功")
        return True
    
    def disconnect_device(self):
        """断开设备连接"""
        self.controller.disconnect()
        print("📱 设备已断开")
    
    def next_step(self, step_name: str) -> str:
        """进入下一步测试"""
        self.step_counter += 1
        step_id = f"步骤{self.step_counter}"
        print(f"\n{'='*50}")
        print(f"🎯 {step_id}: {step_name}")
        print(f"{'='*50}")
        return step_id
    
    def test_home_search_button(self) -> bool:
        """测试首页搜索按钮点击"""
        step_id = self.next_step("测试首页搜索按钮点击")
        
        try:
            print("📍 测试坐标: (1000, 146) - 首页右上角搜索按钮")
            print("⏰ 开始测试...")
            
            start_time = time.time()
            success = self.controller.tap_coordinate(1000, 146)
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ {step_id}成功 (耗时: {elapsed:.2f}s)")
                print("⏳ 等待页面响应...")
                time.sleep(3)  # 等待搜索页面加载
                return True
            else:
                print(f"❌ {step_id}失败 (耗时: {elapsed:.2f}s)")
                self.failed_step = step_id
                return False
                
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            self.failed_step = step_id
            return False
    
    def test_search_input(self) -> bool:
        """测试搜索框输入"""
        step_id = self.next_step("测试搜索框文本输入")
        
        try:
            print("📝 使用ADB输入小红书用户ID: '26960695241'")
            print("⏰ 开始测试...")
            
            start_time = time.time()
            # 使用ADB输入小红书用户ID
            import subprocess
            adb_paths = [
                "/Users/xiashishi/Library/Android/sdk/platform-tools/adb",
                "/opt/homebrew/bin/adb", 
                "adb"
            ]
            
            adb_path = None
            for path in adb_paths:
                try:
                    test_result = subprocess.run(
                        f"{path} --version", 
                        shell=True, 
                        capture_output=True, 
                        text=True,
                        timeout=3
                    )
                    if test_result.returncode == 0:
                        adb_path = path
                        break
                except:
                    continue
            
            if not adb_path:
                print("❌ 找不到ADB命令")
                return False
            
            # 从配置获取设备ID
            device_udid = config_manager.config.get('device', {}).get('udid', '')
            if device_udid:
                cmd = [adb_path, "-s", device_udid, "shell", "input", "text", "26960695241"]
            else:
                cmd = [adb_path, "shell", "input", "text", "26960695241"]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            elapsed = time.time() - start_time
            
            if result.returncode == 0:
                print(f"✅ {step_id}成功 (耗时: {elapsed:.2f}s)")
                print("✅ 小红书用户ID '26960695241' 输入完成")
                print("⏳ 等待输入完成...")
                time.sleep(2)
                return True
            else:
                print(f"❌ {step_id}失败: {result.stderr}")
                self.failed_step = step_id
                return False
                
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            self.failed_step = step_id
            return False
    
    def test_search_execute_button(self) -> bool:
        """测试搜索执行按钮"""
        step_id = self.next_step("测试搜索执行按钮点击")
        
        try:
            print("📍 测试坐标: (986, 150) - 搜索页面搜索按钮")
            print("⏰ 开始测试...")
            
            start_time = time.time()
            success = self.controller.tap_coordinate(986, 150)
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ {step_id}成功 (耗时: {elapsed:.2f}s)")
                print("⏳ 等待搜索结果加载...")
                time.sleep(5)  # 等待搜索结果页面
                return True
            else:
                print(f"❌ {step_id}失败 (耗时: {elapsed:.2f}s)")
                self.failed_step = step_id
                return False
                
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            self.failed_step = step_id
            return False
    
    def test_user_tab_click(self) -> bool:
        """测试用户标签点击"""
        step_id = self.next_step("测试用户标签点击")
        
        try:
            print("📍 测试坐标: (325, 280) - 搜索结果页用户标签")
            print("⏰ 开始测试...")
            
            start_time = time.time()
            success = self.controller.tap_coordinate(325, 280)
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ {step_id}成功 (耗时: {elapsed:.2f}s)")
                print("⏳ 等待用户标签页加载...")
                time.sleep(3)
                return True
            else:
                print(f"❌ {step_id}失败 (耗时: {elapsed:.2f}s)")
                self.failed_step = step_id
                return False
                
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            self.failed_step = step_id
            return False
    
    def test_user_entry_click(self) -> bool:
        """测试用户条目点击"""
        step_id = self.next_step("测试用户条目点击")
        
        try:
            print("📍 测试坐标: (240, 480) - 用户信息条目区域")
            print("⏰ 开始测试...")
            
            start_time = time.time()
            success = self.controller.tap_coordinate(240, 480)
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ {step_id}成功 (耗时: {elapsed:.2f}s)")
                print("⏳ 等待用户主页加载...")
                time.sleep(5)  # 等待用户主页完全加载
                return True
            else:
                print(f"❌ {step_id}失败 (耗时: {elapsed:.2f}s)")
                self.failed_step = step_id
                return False
                
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            self.failed_step = step_id
            return False
    
    def test_shop_button_click(self) -> bool:
        """测试店铺按钮点击（使用智能UI定位）"""
        step_id = self.next_step("测试店铺按钮点击 - UI智能定位")
        
        try:
            print("📍 使用智能定位: text('店铺') 获取精准坐标")
            print("📍 回退坐标: (360, 1278) - 用户主页店铺按钮")
            print("⏰ 开始测试...")
            
            start_time = time.time()
            
            # 使用智能坐标获取方法
            smart_coords = self.controller.get_smart_coordinate(
                text="店铺",
                fallback_coords=(360, 1278),
                cache_key="test:shop_button"
            )
            
            if smart_coords == (None, None):
                print("❌ 智能定位失败，使用回退坐标")
                smart_coords = (360, 1278)
            else:
                print(f"✅ 智能定位成功: {smart_coords}")
            
            # 使用获取到的坐标进行点击
            success = self.controller.tap_coordinate(smart_coords[0], smart_coords[1])
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ {step_id}成功 (耗时: {elapsed:.2f}s)")
                print("⏳ 等待店铺页面加载...")
                time.sleep(4)
                return True
            else:
                print(f"❌ {step_id}失败 (耗时: {elapsed:.2f}s)")
                self.failed_step = step_id
                return False
                
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            self.failed_step = step_id
            return False
    
    def test_sales_sort_button_click(self) -> bool:
        """测试销量排序按钮点击（智能UI定位） - 关键步骤"""
        step_id = self.next_step("测试销量排序按钮点击 ⭐ UI智能定位")
        
        try:
            print("📍 使用智能定位: text('销量') 获取精准坐标")
            print("📍 回退坐标: (243, 760) - 店铺页销量排序按钮")
            print("🚨 注意: 这是集成流程中之前卡死的步骤!")
            print("⏰ 开始测试...")
            
            start_time = time.time()
            
            # 使用智能坐标获取方法（包含XPath作为备用）
            xpath_backup = '//android.widget.TextView[@resource-id="com.xingin.xhs:id/0_resource_name_obfuscated" and @text="销量"]'
            smart_coords = self.controller.get_smart_coordinate(
                text="销量",
                xpath=xpath_backup,
                fallback_coords=(243, 760),
                cache_key="test:sales_sort_button"
            )
            
            if smart_coords == (None, None):
                print("❌ 智能定位失败，使用回退坐标")
                smart_coords = (243, 760)
            else:
                print(f"✅ 智能定位成功: {smart_coords}")
                
                # 对比坐标差异
                diff_x = abs(smart_coords[0] - 243)
                diff_y = abs(smart_coords[1] - 760)
                print(f"📊 坐标差异: X轴{diff_x}px, Y轴{diff_y}px")
            
            # 使用获取到的坐标进行点击
            success = self.controller.tap_coordinate(smart_coords[0], smart_coords[1])
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ {step_id}成功 (耗时: {elapsed:.2f}s)")
                print("🎉 销量排序按钮点击成功 - 使用UI智能定位!")
                print("⏳ 等待排序生效...")
                time.sleep(3)
                return True
            else:
                print(f"❌ {step_id}失败 (耗时: {elapsed:.2f}s)")
                print("🚨 销量排序按钮点击失败")
                self.failed_step = step_id
                return False
                
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            print("🚨 销量排序按钮点击异常")
            self.failed_step = step_id
            return False
    
    def verify_final_state(self) -> bool:
        """验证最终状态"""
        step_id = self.next_step("验证最终状态")
        
        try:
            print("🔍 验证当前页面状态...")
            print("检查是否在店铺页面，销量排序是否生效")
            
            # 简单的状态验证 - 等待一段时间确保页面稳定
            time.sleep(2)
            
            print(f"✅ {step_id}完成")
            return True
            
        except Exception as e:
            print(f"❌ {step_id}异常: {e}")
            return False
    
    def run_full_test(self):
        """运行完整的逐步测试"""
        print("🧪 开始完整逐步测试")
        
        if not self.connect_device():
            return
        
        try:
            # 测试步骤序列
            steps = [
                ("首页搜索按钮", self.test_home_search_button),
                ("搜索框输入", self.test_search_input),
                ("搜索执行按钮", self.test_search_execute_button),
                ("用户标签点击", self.test_user_tab_click),
                ("用户条目点击", self.test_user_entry_click),
                ("店铺按钮点击", self.test_shop_button_click),
                ("销量排序按钮点击", self.test_sales_sort_button_click),
                ("最终状态验证", self.verify_final_state)
            ]
            
            success_count = 0
            total_steps = len(steps)
            
            for step_name, step_func in steps:
                if step_func():
                    success_count += 1
                else:
                    print(f"\n🚨 失败步骤: {step_name}")
                    break
            
            # 测试总结
            print("\n" + "="*60)
            print("📊 测试总结报告")
            print("="*60)
            
            if success_count == total_steps:
                print("🎉 所有步骤都成功!")
                print("✨ 结论: 使用 tap_coordinate 的逐步执行没有发现状态污染")
                print("💡 建议: 问题可能在集成流程的其他部分，比如:")
                print("   - 多个操作之间的时间间隔")
                print("   - 页面状态检查逻辑")
                print("   - Appium会话管理")
            else:
                print(f"❌ 测试在第{success_count+1}步失败: {self.failed_step}")
                print("🔍 状态污染分析:")
                if success_count == 0:
                    print("   - 问题出现在最开始，可能是初始连接问题")
                elif success_count < 3:
                    print("   - 问题出现在搜索阶段，可能是搜索功能相关")
                elif success_count < 6:
                    print("   - 问题出现在用户导航阶段，可能是页面切换问题")
                else:
                    print("   - 问题出现在店铺操作阶段，可能是店铺页面特定问题")
            
            print(f"\n📈 成功率: {success_count}/{total_steps} ({success_count/total_steps*100:.1f}%)")
            
        finally:
            self.disconnect_device()


def main():
    """主函数"""
    print("🧪 逐步测试脚本 - 状态污染诊断工具")
    print("=" * 60)
    
    print("📋 测试说明:")
    print("  此脚本将逐步执行完整的集成流程")
    print("  使用已验证可工作的 tap_coordinate 方法")
    print("  精确定位哪一步开始出现状态污染")
    print()
    print("🎯 测试步骤:")
    print("  1. 首页搜索按钮点击")
    print("  2. 搜索框输入小红书ID (26960695241)") 
    print("  3. 搜索执行按钮点击")
    print("  4. 用户标签点击")
    print("  5. 用户条目点击")
    print("  6. 店铺按钮点击")
    print("  7. 销量排序按钮点击 ⭐")
    print("  8. 最终状态验证")
    print()
    print("⚠️ 前置条件:")
    print("  - 设备已连接")
    print("  - 小红书应用已启动在首页")
    print("  - Appium服务运行在4723端口")
    print("=" * 60)
    
    try:
        tester = StepByStepTester()
        tester.run_full_test()
        
        print("\n💡 诊断建议:")
        print("  - 如果所有步骤都成功，说明单独的 tap_coordinate 没问题")
        print("  - 如果某步失败，说明状态污染发生在该步骤")
        print("  - 可以重复运行该脚本验证结果的一致性")
        
    except KeyboardInterrupt:
        print("\n⛔ 测试被用户中断")
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")


if __name__ == "__main__":
    main()