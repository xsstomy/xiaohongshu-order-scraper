#!/usr/bin/env python3
"""
销量点击功能专项测试

测试新的三重保险点击策略：
1. UiSelector文本定位（优先）
2. XPath定位（备用1）
3. 坐标点击（备用2）
"""

import sys
import time
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.automation.appium_controller import AppiumController
from src.collectors.competitor_shop_collector import CompetitorShopCollector
from src.utils.helpers import wait_random
from loguru import logger


class SalesClickTester:
    """销量点击功能测试器"""
    
    def __init__(self):
        self.controller = AppiumController()
        self.collector = CompetitorShopCollector()
        self.test_results = {}
    
    def connect_device(self) -> bool:
        """连接设备"""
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
    
    def test_method_1_uiselector(self) -> dict:
        """测试方法1: UiSelector文本定位"""
        print("\n🎯 测试方法1: UiSelector文本定位")
        print("-" * 40)
        
        start_time = time.time()
        try:
            # 查找元素
            element = self.controller.find_element_by_text("销量", timeout=5)
            if element:
                print(f"✅ 找到销量元素: 位置{element.location}, 大小{element.size}")
                
                # 尝试点击
                success = self.controller.click_element_by_text("销量", timeout=3)
                elapsed = time.time() - start_time
                
                if success:
                    print(f"✅ UiSelector点击成功 (耗时: {elapsed:.2f}s)")
                    wait_random(1, 2)  # 等待响应
                    return {
                        "method": "UiSelector",
                        "success": True,
                        "time": elapsed,
                        "element_found": True,
                        "element_info": f"位置{element.location}, 大小{element.size}"
                    }
                else:
                    print(f"❌ UiSelector点击失败 (耗时: {elapsed:.2f}s)")
            else:
                elapsed = time.time() - start_time
                print(f"❌ 未找到销量元素 (耗时: {elapsed:.2f}s)")
                
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ UiSelector测试出错: {e} (耗时: {elapsed:.2f}s)")
        
        return {
            "method": "UiSelector",
            "success": False,
            "time": elapsed,
            "element_found": element is not None if 'element' in locals() else False
        }
    
    def test_method_2_xpath(self) -> dict:
        """测试方法2: XPath定位"""
        print("\n🎯 测试方法2: XPath定位")
        print("-" * 40)
        
        start_time = time.time()
        try:
            # 完整XPath
            xpath = '//android.widget.TextView[@resource-id="com.xingin.xhs:id/0_resource_name_obfuscated" and @text="销量"]'
            element = self.controller.find_element_by_xpath(xpath, timeout=5)
            
            if element:
                print(f"✅ 找到销量元素: 位置{element.location}, 大小{element.size}")
                
                # 尝试点击
                success = self.controller.click_element_by_xpath(xpath, timeout=3)
                elapsed = time.time() - start_time
                
                if success:
                    print(f"✅ XPath点击成功 (耗时: {elapsed:.2f}s)")
                    wait_random(1, 2)  # 等待响应
                    return {
                        "method": "XPath",
                        "success": True,
                        "time": elapsed,
                        "element_found": True,
                        "element_info": f"位置{element.location}, 大小{element.size}"
                    }
                else:
                    print(f"❌ XPath点击失败 (耗时: {elapsed:.2f}s)")
            else:
                elapsed = time.time() - start_time
                print(f"❌ 未找到销量元素 (耗时: {elapsed:.2f}s)")
                
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ XPath测试出错: {e} (耗时: {elapsed:.2f}s)")
        
        return {
            "method": "XPath", 
            "success": False,
            "time": elapsed,
            "element_found": element is not None if 'element' in locals() else False
        }
    
    def test_method_3_coordinate(self) -> dict:
        """测试方法3: 坐标点击"""
        print("\n🎯 测试方法3: 坐标点击")
        print("-" * 40)
        
        start_time = time.time()
        try:
            # 使用CompetitorShopCollector的坐标点击方法
            success = self.collector.simple_click_coordinate('shop_page.sales_sort_button')
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ 坐标点击成功 (耗时: {elapsed:.2f}s)")
                wait_random(1, 2)  # 等待响应
                return {
                    "method": "坐标点击",
                    "success": True,
                    "time": elapsed,
                    "coordinate": "[243, 760]"  # 从配置获取
                }
            else:
                print(f"❌ 坐标点击失败 (耗时: {elapsed:.2f}s)")
                
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ 坐标点击测试出错: {e} (耗时: {elapsed:.2f}s)")
        
        return {
            "method": "坐标点击",
            "success": False,
            "time": elapsed
        }
    
    def test_integrated_method(self) -> dict:
        """测试方法4: 集成的三重保险策略"""
        print("\n🎯 测试方法4: 集成三重保险策略")
        print("-" * 40)
        
        start_time = time.time()
        try:
            # 使用改进后的CompetitorShopCollector方法
            if not self.collector.connect_to_current_app():
                return {"method": "集成策略", "success": False, "error": "连接失败"}
            
            # 调用改进后的_sort_by_sales方法
            success = self.collector._sort_by_sales()
            elapsed = time.time() - start_time
            
            if success:
                print(f"✅ 集成策略成功 (耗时: {elapsed:.2f}s)")
                return {
                    "method": "集成策略",
                    "success": True,
                    "time": elapsed,
                    "description": "自动选择最佳点击方式"
                }
            else:
                print(f"❌ 集成策略失败 (耗时: {elapsed:.2f}s)")
                
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ 集成策略测试出错: {e} (耗时: {elapsed:.2f}s)")
        finally:
            self.collector.disconnect()
        
        return {
            "method": "集成策略",
            "success": False,
            "time": elapsed
        }
    
    def test_appium_tap_coordinate(self) -> dict:
        """测试方法: Appium tap_coordinate 诊断"""
        print("\n🎯 测试方法4: Appium tap_coordinate 诊断")
        print("-" * 40)
        start_time = time.time()
        
        try:
            print("🔍 诊断目标: 验证 controller.tap_coordinate() 是否正常工作")
            
            # 先测试一个安全的坐标（屏幕中央空白处）
            print("📍 测试安全坐标点击 (400, 600) - 屏幕中央")
            success = self.controller.tap_coordinate(400, 600)
            
            if success:
                print("✅ 安全坐标点击成功")
                time.sleep(1)
                
                # 再尝试销量按钮的实际坐标
                print("📍 测试销量按钮坐标 (243, 760)")
                success = self.controller.tap_coordinate(243, 760)
                
                elapsed = time.time() - start_time
                if success:
                    print(f"✅ 销量坐标点击成功 (耗时: {elapsed:.2f}s)")
                    return {
                        "method": "Appium tap_coordinate",
                        "success": True,
                        "time": elapsed,
                        "description": "tap_coordinate方法正常工作"
                    }
                else:
                    print(f"⚠️ 销量坐标点击失败，但安全坐标成功 (耗时: {elapsed:.2f}s)")
                    return {
                        "method": "Appium tap_coordinate", 
                        "success": False,
                        "time": elapsed,
                        "description": "坐标可能不准确"
                    }
            else:
                elapsed = time.time() - start_time
                print(f"❌ 安全坐标点击失败 - tap_coordinate方法异常 (耗时: {elapsed:.2f}s)")
                return {
                    "method": "Appium tap_coordinate",
                    "success": False, 
                    "time": elapsed,
                    "description": "tap_coordinate方法异常"
                }
                
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ tap_coordinate诊断出错: {e} (耗时: {elapsed:.2f}s)")
            return {
                "method": "Appium tap_coordinate",
                "success": False,
                "time": elapsed,
                "description": f"异常: {str(e)[:50]}"
            }
    
    def analyze_page_elements(self):
        """分析页面中的销量相关元素"""
        print("\n🔍 页面元素分析")
        print("-" * 40)
        
        try:
            page_source = self.controller.get_page_source()
            if page_source:
                # 查找包含"销量"的行
                sales_lines = [line.strip() for line in page_source.split('\n') if '销量' in line]
                print(f"📊 找到 {len(sales_lines)} 个包含'销量'的元素")
                
                for i, line in enumerate(sales_lines[:3]):  # 显示前3个
                    print(f"  {i+1}. {line[:80]}...")
                
                # 查找TextView元素
                textview_lines = [line.strip() for line in page_source.split('\n') 
                                if 'TextView' in line and '销量' in line]
                print(f"📱 找到 {len(textview_lines)} 个TextView销量元素")
                
                return len(sales_lines)
            else:
                print("❌ 无法获取页面源码")
                return 0
        except Exception as e:
            print(f"❌ 页面分析出错: {e}")
            return 0
    
    def run_comprehensive_test(self) -> dict:
        """运行综合测试"""
        print("🧪 开始销量点击功能综合测试")
        print("=" * 60)
        
        if not self.connect_device():
            return {"error": "设备连接失败"}
        
        # 页面分析
        element_count = self.analyze_page_elements()
        
        results = {
            "page_elements": element_count,
            "methods": []
        }
        
        try:
            # 测试各种方法
            results["methods"].append(self.test_method_1_uiselector())
            results["methods"].append(self.test_method_2_xpath())  
            results["methods"].append(self.test_method_3_coordinate())
            results["methods"].append(self.test_appium_tap_coordinate())  # 新增：诊断tap_coordinate
            results["methods"].append(self.test_integrated_method())
            
        finally:
            self.disconnect_device()
        
        return results
    
    def print_summary(self, results: dict):
        """打印测试总结"""
        print("\n" + "=" * 60)
        print("📊 测试结果总结")
        print("=" * 60)
        
        if "error" in results:
            print(f"❌ 测试失败: {results['error']}")
            return
        
        print(f"📱 页面元素: 找到 {results['page_elements']} 个销量相关元素")
        print()
        
        # 成功的方法
        successful_methods = [m for m in results["methods"] if m["success"]]
        failed_methods = [m for m in results["methods"] if not m["success"]]
        
        if successful_methods:
            print("✅ 成功的方法:")
            for method in successful_methods:
                print(f"  • {method['method']}: {method['time']:.2f}s")
                if 'element_info' in method:
                    print(f"    {method['element_info']}")
        
        if failed_methods:
            print("\n❌ 失败的方法:")
            for method in failed_methods:
                print(f"  • {method['method']}: {method['time']:.2f}s")
        
        # 推荐
        if successful_methods:
            fastest = min(successful_methods, key=lambda x: x['time'])
            print(f"\n🚀 推荐方法: {fastest['method']} (最快: {fastest['time']:.2f}s)")
        
        # 稳定性评估
        success_rate = len(successful_methods) / len(results["methods"])
        print(f"\n📈 整体成功率: {success_rate:.1%} ({len(successful_methods)}/{len(results['methods'])})")


def main():
    """主函数"""
    print("🧪 销量点击功能专项测试")
    print("=" * 60)
    
    print("📋 测试说明:")
    print("  此测试对比新旧销量点击方法的效果和性能")
    print("  ")
    print("🎯 测试方法:")
    print("  1. UiSelector文本定位 (new UiSelector().text('销量'))")
    print("  2. XPath定位 (//TextView[@text='销量'])")
    print("  3. 坐标点击 ([243, 760])")
    print("  4. 集成三重保险策略")
    print("  ")
    print("⚠️  前置条件:")
    print("  - 设备已连接，小红书已在店铺页面")
    print("  - 页面显示销量排序按钮")
    print("  - Appium服务运行在4723端口")
    print("=" * 60)
    
    try:
        tester = SalesClickTester()
        results = tester.run_comprehensive_test()
        tester.print_summary(results)
        
        print("\n💡 使用建议:")
        print("  - 如果UiSelector成功，说明文本定位方法可靠")
        print("  - 如果XPath成功，说明元素结构稳定")
        print("  - 如果只有坐标成功，可能需要更新定位策略")
        print("  - 集成策略会自动选择最佳方法")
        
    except KeyboardInterrupt:
        print("\n⛔ 测试被用户中断")
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")


if __name__ == "__main__":
    main()