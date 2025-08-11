#!/usr/bin/env python3
"""
端到端完整数据采集流程测试

从小红书首页开始，自动化执行完整的竞争对手数据采集流程：
1. 首页 → 点击搜索按钮
2. 搜索页面 → 输入用户ID → 点击搜索
3. 搜索结果页 → 点击"用户"标签 
4. 用户搜索结果页 → 点击用户条目
5. 用户主页 → 点击店铺按钮
6. 店铺页面 → 点击销量排序按钮
7. 数据采集 → ADB截图获取商品销量数据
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

def test_end_to_end_data_collection():
    """端到端完整数据采集流程测试"""
    
    print("🎯📊 端到端完整数据采集流程测试")
    print("=" * 60)
    
    collector = CompetitorShopCollector()
    
    try:
        # 用户输入要搜索的用户ID
        print("📋 数据采集目标设置：")
        print("请输入要采集数据的小红书用户ID")
        print("（例如：26960695241）")
        user_id = input("用户ID: ").strip()
        
        if not user_id:
            print("❌ 用户ID不能为空")
            return False
        
        print(f"✅ 目标用户ID: {user_id}")
        print()
        
        # 步骤0: 连接到应用
        print("📱 步骤0: 连接到小红书应用...")
        if not collector.connect_to_current_app():
            print("❌ 连接失败")
            print("请确保:")
            print("  - Android设备已连接") 
            print("  - Appium服务运行在端口4723")
            print("  - 小红书应用已在首页")
            return False
        
        print("✅ 连接成功")
        
        # 验证坐标配置
        required_coords = [
            ('search_flow.search_button', '首页搜索按钮'),
            ('search_flow.search_execute_button', '搜索页面搜索按钮'),
            ('search_flow.user_tab', '用户标签'),
            ('search_flow.user_entry', '用户条目'),
            ('user_profile.shop_button', '店铺按钮'),
            ('shop_page.sales_sort_button', '销量排序按钮')
        ]
        
        print("🔧 验证坐标配置...")
        for coord_path, desc in required_coords:
            coord = config_manager.get_coordinate(coord_path)
            if not coord:
                print(f"❌ 缺少坐标配置: {coord_path} ({desc})")
                return False
            print(f"   ✅ {desc}: {coord}")
        
        print()
        
        # ========== 第一阶段：搜索阶段 ==========
        print("🔍 第一阶段：搜索阶段")
        print("-" * 40)
        
        # 步骤1: 点击首页搜索按钮
        print("🎯 步骤1: 点击首页搜索按钮...")
        success = collector.simple_click_coordinate('search_flow.search_button')
        if not success:
            print("❌ 首页搜索按钮点击失败")
            return False
        
        print("✅ 首页搜索按钮点击成功")
        time.sleep(2)  # 等待页面切换
        
        # 步骤2: 输入用户ID
        print(f"⌨️ 步骤2: 输入用户ID: {user_id}")
        if collector._adb_input_text(user_id):
            print("✅ 输入用户ID成功")
        else:
            print("❌ 输入用户ID失败")
            return False
        
        time.sleep(1)
        
        # 步骤3: 点击搜索页面搜索按钮
        print("🎯 步骤3: 点击搜索页面搜索按钮...")
        success = collector.simple_click_coordinate('search_flow.search_execute_button')
        if not success:
            print("❌ 搜索页面搜索按钮点击失败")
            return False
        
        print("✅ 搜索执行成功")
        print("⏳ 等待搜索结果加载...")
        time.sleep(3)
        
        print("✅ 第一阶段完成：成功执行搜索")
        print()
        
        # ========== 第二阶段：用户访问阶段 ==========
        print("👤 第二阶段：用户访问阶段")
        print("-" * 40)
        
        # 步骤4: 点击"用户"标签
        print("🎯 步骤4: 点击'用户'标签...")
        success = collector.simple_click_coordinate('search_flow.user_tab')
        if not success:
            print("❌ 用户标签点击失败")
            return False
        
        print("✅ 用户标签点击成功")
        time.sleep(2)  # 等待用户搜索结果加载
        
        # 步骤5: 点击用户条目
        print("🎯 步骤5: 点击用户条目...")
        success = collector.simple_click_coordinate('search_flow.user_entry')
        if not success:
            print("❌ 用户条目点击失败")
            return False
        
        print("✅ 用户条目点击成功")
        print("⏳ 等待用户主页加载...")
        time.sleep(3)
        
        print("✅ 第二阶段完成：成功进入用户主页")
        print()
        
        # ========== 第三阶段：店铺访问阶段 ==========
        print("🏪 第三阶段：店铺访问阶段")  
        print("-" * 40)
        
        # 步骤6: 点击店铺按钮
        print("🎯 步骤6: 点击店铺按钮...")
        success = collector.simple_click_coordinate('user_profile.shop_button')
        if not success:
            print("❌ 店铺按钮点击失败")
            print("💡 可能原因：该用户未开通店铺功能")
            return False
        
        print("✅ 店铺按钮点击成功")
        print("⏳ 等待店铺页面加载...")
        time.sleep(3)
        
        print("✅ 第三阶段完成：成功进入店铺页面")
        print()
        
        # ========== 第四阶段：数据采集阶段 ==========
        print("📊 第四阶段：数据采集阶段")
        print("-" * 40)
        
        # 步骤7: 数据采集前截图
        print("📸 步骤7: 采集前截图（记录原始商品排序）...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        try:
            before_filename = f"end_to_end_before_sort_{timestamp}.png"
            before_path = collector.screenshots_dir / before_filename
            before_screenshot = collector._adb_screenshot(str(before_path))
            
            if before_screenshot:
                print(f"✅ 保存采集前截图: {before_filename}")
            else:
                print("⚠️ 采集前截图失败，但继续执行")
        except Exception as e:
            print(f"⚠️ 采集前截图出错: {e}")
        
        # 步骤8: 点击销量排序按钮
        print("🎯 步骤8: 点击销量排序按钮...")
        success = collector.simple_click_coordinate('shop_page.sales_sort_button')
        if not success:
            print("❌ 销量排序按钮点击失败")
            return False
        
        print("✅ 销量排序按钮点击成功")
        print("⏳ 等待商品按销量重新排序...")
        time.sleep(3)
        
        # 步骤9: 数据采集截图
        print("📸 步骤9: 数据采集截图（获取销量排序商品信息）...")
        
        data_collection_success = False
        try:
            data_filename = f"end_to_end_sales_data_{timestamp}.png"
            data_path = collector.screenshots_dir / data_filename
            data_screenshot = collector._adb_screenshot(str(data_path))
            
            if data_screenshot:
                print(f"✅ 数据采集截图成功: {data_filename}")
                data_collection_success = True
            else:
                print("❌ 数据采集截图失败")
        except Exception as e:
            print(f"❌ 数据采集截图出错: {e}")
        
        print("✅ 第四阶段完成：数据采集执行完毕")
        print()
        
        # ========== 测试结果总结 ==========
        print("🎉 端到端完整流程测试结果")
        print("=" * 60)
        
        if data_collection_success:
            print("✅ 数据采集成功！")
            print(f"📂 截图保存位置: {collector.screenshots_dir}")
            print("📄 生成的数据文件:")
            print(f"   - {before_filename} (排序前商品列表)")
            print(f"   - {data_filename} (按销量排序的商品数据)")
            print()
            print("🔍 数据验证要点:")
            print("   - 对比两张截图，确认商品顺序发生变化")
            print("   - 按销量排序后，销量高的商品应排在前面")
            print("   - 商品信息清晰可见，便于后续数据分析")
            print()
            print("📊 后续数据处理:")
            print("   - 使用OCR技术提取商品名称、价格、销量")
            print("   - 进行竞争对手分析和市场研究")
            print("   - 整理数据用于商业决策")
        else:
            print("❌ 数据采集失败")
            print("💡 尽管流程执行完毕，但未能获取到数据截图")
            print("请检查:")
            print("   - 应用是否卡住或网络问题")
            print("   - 店铺商品是否足够多")
            print("   - 设备存储是否充足")
        
        return data_collection_success
        
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断测试")
        return False
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        collector.disconnect()
        print("\n📱 连接已断开")

def main():
    """主函数"""
    
    print("📋 端到端完整数据采集流程说明:")
    print("  此测试将自动化执行完整的竞争对手数据采集流程")
    print("  从小红书首页开始，最终获取店铺商品的销量排序数据")
    print()
    print("  完整流程:")
    print("  首页 → 搜索 → 用户标签 → 用户条目 → 用户主页")
    print("  → 店铺按钮 → 销量排序 → 数据采集截图")
    print()
    print("  前置条件:")
    print("  - Android设备已连接，ADB可用")
    print("  - Appium服务运行在4723端口")
    print("  - 小红书应用已登录并在首页")
    print("  - 目标用户已开通店铺功能")
    print()
    print("  数据采集目标:")
    print("  - 获取竞争对手店铺的热销商品信息")
    print("  - 分析商品名称、价格、销量数据")
    print("  - 用于市场竞争分析和商业决策")
    print("=" * 60)
    print()
    
    success = test_end_to_end_data_collection()
    
    if success:
        print("\n🎉 端到端数据采集流程测试成功！")
        print("🚀 已成功获取竞争对手商品销量数据")
        print("💡 可以开始进行数据分析和商业研究")
    else:
        print("\n❌ 端到端数据采集流程测试失败")
        print("💡 请检查:")
        print("   - 设备和应用状态")
        print("   - 网络连接稳定性")
        print("   - 坐标配置准确性")
        print("   - 目标用户是否有店铺")

if __name__ == "__main__":
    main()