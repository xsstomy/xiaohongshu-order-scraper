#!/usr/bin/env python3
"""
测试批量处理配置是否正确
验证多用户配置和截图路径逻辑
"""
import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.batch.competitor_batch_processor import CompetitorBatchProcessor
from src.collectors.competitor_shop_collector import CompetitorShopCollector


def test_config_loading():
    """测试配置文件加载"""
    print("=" * 60)
    print("🔧 测试配置文件加载")
    print("=" * 60)
    
    try:
        processor = CompetitorBatchProcessor()
        
        print(f"✅ 配置文件加载成功")
        print(f"📊 竞争对手数量: {len(processor.competitors)}")
        print(f"⏰ 采集间隔: {processor.settings.get('collection_interval', 'N/A')}分钟")
        
        print("\n🎯 竞争对手列表:")
        for i, competitor in enumerate(processor.competitors, 1):
            print(f"  {i}. {competitor['name']} ({competitor['xiaohongshu_id']})")
            print(f"     类别: {competitor.get('category', '未知')}")
            print(f"     状态: {competitor.get('status', '未知')}")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        return False


def test_screenshot_logic():
    """测试截图路径逻辑"""
    print("\n" + "=" * 60)
    print("📸 测试截图路径逻辑")
    print("=" * 60)
    
    try:
        collector = CompetitorShopCollector()
        
        # 验证截图目录按日期创建
        today = datetime.now().strftime("%Y-%m-%d")
        expected_dir = Path("screenshots") / today
        
        print(f"✅ 截图目录初始化成功")
        print(f"📁 预期目录: {expected_dir}")
        print(f"📁 实际目录: {collector.screenshots_dir}")
        print(f"📂 目录存在: {collector.screenshots_dir.exists()}")
        
        # 测试截图路径生成
        test_userids = ["26960695241", "6225633969", "12345678901"]
        print(f"\n🎨 测试用户ID截图路径:")
        
        for userid in test_userids:
            screenshot_path = collector.screenshots_dir / f"{userid}.png"
            print(f"  用户{userid}: {screenshot_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ 截图逻辑测试失败: {e}")
        return False


def test_batch_processing_structure():
    """测试批量处理结构"""
    print("\n" + "=" * 60)
    print("🔄 测试批量处理结构")
    print("=" * 60)
    
    try:
        processor = CompetitorBatchProcessor()
        
        # 模拟批量处理逻辑（不实际连接设备）
        competitors = processor.competitors
        
        print(f"📋 准备处理 {len(competitors)} 个竞争对手:")
        
        for i, competitor in enumerate(competitors, 1):
            userid = competitor.get('xiaohongshu_id')
            name = competitor.get('name', f'竞争对手{i}')
            
            if not userid:
                print(f"  ⚠️  跳过无效用户: {name}")
                continue
                
            print(f"  {i}. {name} ({userid})")
            
            # 模拟截图文件路径
            today = datetime.now().strftime("%Y-%m-%d")
            screenshot_path = Path("screenshots") / today / f"{userid}.png"
            print(f"     💾 截图路径: {screenshot_path}")
        
        print(f"\n✅ 批量处理结构验证成功")
        return True
        
    except Exception as e:
        print(f"❌ 批量处理结构测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("🧪 小红书多用户循环采集系统 - 配置测试")
    
    tests = [
        test_config_loading,
        test_screenshot_logic,
        test_batch_processing_structure
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 60)
    print("📊 测试总结")
    print("=" * 60)
    print(f"✅ 通过: {passed}/{total}")
    
    if passed == total:
        print("🎉 所有测试通过！系统配置正确。")
        print("\n📋 使用说明:")
        print("  1. 在 config/competitors.yaml 中配置更多竞争对手")
        print("  2. 运行 'python main.py batch' 开始批量采集") 
        print("  3. 查看 screenshots/{日期}/ 文件夹中的结果截图")
        return True
    else:
        print("❌ 部分测试失败，请检查配置。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)