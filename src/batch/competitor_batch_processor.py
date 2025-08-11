#!/usr/bin/env python3
"""
竞争对手店铺批量采集处理器
支持批量处理多个竞争对手，定时采集，数据对比等功能
"""
import yaml
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor
from loguru import logger

from ..collectors.competitor_shop_collector import CompetitorShopCollector
from ..utils.config import config_manager


class CompetitorBatchProcessor:
    """竞争对手批量处理器"""
    
    def __init__(self, config_path: str = "config/competitors.yaml"):
        """初始化批量处理器"""
        self.config_path = Path(config_path)
        self.results_dir = Path("results/competitors")
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载配置
        self.config = self._load_config()
        self.competitors = self.config.get('competitors', [])
        self.settings = self.config.get('collection_settings', {})
        
        logger.info(f"批量处理器初始化完成，共{len(self.competitors)}个竞争对手")
    
    def _wait_with_countdown(self, seconds: int):
        """带倒计时显示的等待"""
        for remaining in range(seconds, 0, -1):
            print(f"\r⏰ 还剩 {remaining} 秒...", end="", flush=True)
            time.sleep(1)
        print("\r✅ 继续执行...      ")  # 空格用于覆盖之前的文字
    
    def _load_config(self) -> Dict:
        """加载竞争对手配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"✅ 配置文件加载成功: {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"❌ 配置文件加载失败: {e}")
            return {"competitors": [], "collection_settings": {}}
    
    def run_batch_collection(self, parallel: bool = False) -> Dict[str, Any]:
        """执行批量采集"""
        logger.info("🚀 开始批量采集竞争对手数据")
        
        batch_id = f"batch_{int(time.time())}"
        start_time = datetime.now()
        
        results = {
            "batch_id": batch_id,
            "start_time": start_time.isoformat(),
            "competitors_count": len(self.competitors),
            "results": [],
            "summary": {
                "successful": 0,
                "failed": 0,
                "total_products": 0,
                "total_duration": 0
            }
        }
        
        if parallel:
            # 并行处理（需要多个设备或更复杂的设备管理）
            logger.info("🔄 并行处理模式")
            results["results"] = self._parallel_collection()
        else:
            # 顺序处理（推荐，使用单个设备）
            logger.info("📋 顺序处理模式")
            results["results"] = self._sequential_collection()
        
        # 计算统计信息
        end_time = datetime.now()
        total_duration = (end_time - start_time).total_seconds()
        
        for result in results["results"]:
            if result.get("success"):
                results["summary"]["successful"] += 1
                products = result.get("products", [])
                results["summary"]["total_products"] += len(products)
            else:
                results["summary"]["failed"] += 1
        
        results["summary"]["total_duration"] = total_duration
        results["end_time"] = end_time.isoformat()
        
        # 保存批量处理结果
        self._save_batch_results(results)
        
        # 输出摘要
        self._print_batch_summary(results)
        
        return results
    
    def _sequential_collection(self) -> List[Dict]:
        """顺序采集所有竞争对手"""
        results = []
        collector = None
        
        try:
            # 创建单个采集器实例
            collector = CompetitorShopCollector()
            
            # 连接到应用（保持当前状态）
            if not collector.connect_to_current_app():
                logger.error("❌ 无法连接到小红书应用")
                return []
            
            # 逐个处理竞争对手
            for i, competitor in enumerate(self.competitors):
                xiaohongshu_id = competitor.get('xiaohongshu_id')
                name = competitor.get('name', f'竞争对手{i+1}')
                
                if not xiaohongshu_id:
                    logger.warning(f"⚠️ 跳过无效竞争对手: {name}")
                    continue
                
                logger.info(f"📊 采集进度: {i+1}/{len(self.competitors)} - {name} ({xiaohongshu_id})")
                
                try:
                    # 采集单个竞争对手数据
                    result = collector.collect_competitor_shop(xiaohongshu_id)
                    result["competitor_name"] = name
                    result["batch_index"] = i + 1
                    
                    results.append(result)
                    
                    # 成功后等待间隔
                    if result.get("success"):
                        logger.info(f"✅ {name} 采集成功")
                        interval = self.settings.get('collection_interval', 30)
                        if i < len(self.competitors) - 1:  # 不是最后一个
                            logger.info(f"⏰ 等待{interval}秒后继续...")
                            self._wait_with_countdown(interval)
                    else:
                        logger.error(f"❌ {name} 采集失败: {result.get('error_message')}")
                        # 失败后也稍作等待
                        time.sleep(10)
                
                except Exception as e:
                    logger.error(f"❌ 采集{name}时发生异常: {e}")
                    results.append({
                        "xiaohongshu_id": xiaohongshu_id,
                        "competitor_name": name,
                        "batch_index": i + 1,
                        "success": False,
                        "error_message": str(e),
                        "collection_time": datetime.now().isoformat()
                    })
                    time.sleep(5)  # 异常后短暂等待
        
        finally:
            if collector:
                collector.disconnect()
        
        return results
    
    def _parallel_collection(self) -> List[Dict]:
        """并行采集（暂时不实现，需要多设备支持）"""
        logger.warning("⚠️ 并行采集需要多设备支持，当前使用顺序处理")
        return self._sequential_collection()
    
    def _save_batch_results(self, results: Dict):
        """保存批量处理结果"""
        try:
            batch_id = results["batch_id"]
            
            # 保存完整结果
            result_file = self.results_dir / f"{batch_id}.json"
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            # 保存简化的摘要
            summary_file = self.results_dir / f"{batch_id}_summary.json"
            summary = {
                "batch_id": batch_id,
                "timestamp": results["start_time"],
                "summary": results["summary"],
                "competitors": [
                    {
                        "name": r.get("competitor_name"),
                        "xiaohongshu_id": r.get("xiaohongshu_id"),
                        "success": r.get("success"),
                        "products_count": len(r.get("products", [])),
                        "error": r.get("error_message")
                    }
                    for r in results["results"]
                ]
            }
            
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, ensure_ascii=False, indent=2)
            
            logger.info(f"📁 批量结果已保存:")
            logger.info(f"   完整结果: {result_file}")
            logger.info(f"   摘要结果: {summary_file}")
            
        except Exception as e:
            logger.error(f"❌ 保存批量结果失败: {e}")
    
    def _print_batch_summary(self, results: Dict):
        """打印批量处理摘要"""
        logger.info("=" * 80)
        logger.info("📊 批量采集摘要报告")
        logger.info("=" * 80)
        
        summary = results["summary"]
        logger.info(f"批次ID: {results['batch_id']}")
        logger.info(f"开始时间: {results['start_time']}")
        logger.info(f"结束时间: {results['end_time']}")
        logger.info(f"总耗时: {summary['total_duration']:.1f}秒")
        logger.info("")
        logger.info(f"处理统计:")
        logger.info(f"  总竞争对手数: {results['competitors_count']}")
        logger.info(f"  ✅ 成功: {summary['successful']}")
        logger.info(f"  ❌ 失败: {summary['failed']}")
        logger.info(f"  📦 总商品数: {summary['total_products']}")
        
        if results["results"]:
            logger.info("")
            logger.info("详细结果:")
            for result in results["results"]:
                name = result.get("competitor_name", "未知")
                status = "✅" if result.get("success") else "❌"
                products_count = len(result.get("products", []))
                duration = result.get("duration_seconds", 0)
                
                logger.info(f"  {status} {name}: {products_count}个商品, {duration:.1f}秒")
                
                if not result.get("success"):
                    error = result.get("error_message", "未知错误")
                    logger.info(f"     错误: {error}")
        
        logger.info("=" * 80)
    
    def run_scheduled_collection(self, interval_hours: int = 24):
        """定时采集（简单实现）"""
        logger.info(f"🕒 启动定时采集，间隔{interval_hours}小时")
        
        while True:
            try:
                logger.info(f"⏰ 定时采集开始: {datetime.now()}")
                self.run_batch_collection()
                
                # 等待下次采集
                sleep_seconds = interval_hours * 3600
                logger.info(f"😴 等待{interval_hours}小时后进行下次采集...")
                time.sleep(sleep_seconds)
                
            except KeyboardInterrupt:
                logger.info("⛔ 用户中断，停止定时采集")
                break
            except Exception as e:
                logger.error(f"❌ 定时采集出错: {e}")
                logger.info("⏰ 10分钟后重试...")
                time.sleep(600)  # 出错后等待10分钟重试
    
    def generate_comparison_report(self, days: int = 7) -> Dict:
        """生成竞争对手数据对比报告"""
        logger.info(f"📈 生成最近{days}天的对比报告")
        
        # 查找最近的结果文件
        result_files = list(self.results_dir.glob("batch_*.json"))
        result_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        if len(result_files) < 2:
            logger.warning("⚠️ 需要至少2次采集结果才能生成对比报告")
            return {}
        
        # 简单的对比逻辑（可以扩展）
        latest_result = self._load_batch_result(result_files[0])
        previous_result = self._load_batch_result(result_files[1])
        
        comparison = {
            "report_time": datetime.now().isoformat(),
            "latest_batch": latest_result.get("batch_id"),
            "previous_batch": previous_result.get("batch_id"),
            "changes": []
        }
        
        # TODO: 实现详细的数据对比逻辑
        
        logger.info("📊 对比报告生成完成")
        return comparison
    
    def _load_batch_result(self, file_path: Path) -> Dict:
        """加载批量结果文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"❌ 加载结果文件失败: {e}")
            return {}