# 🍓 小红书竞争对手店铺数据采集系统使用指南

## 📋 系统概述

这是一个专门用于采集小红书竞争对手店铺数据的自动化系统。基于你提供的手动操作流程开发，可以自动完成：搜索用户 → 进入主页 → 进入店铺 → 采集数据的完整流程。

## 🎯 核心功能

### 1. 单个竞争对手采集
- 根据小红书号自动搜索用户
- 进入用户店铺页面  
- 采集店铺基本信息和商品数据
- 生成详细的采集报告

### 2. 批量采集处理
- 读取配置文件中的竞争对手列表
- 自动逐个采集所有竞争对手
- 智能间隔控制，避免被检测
- 生成批量处理报告

### 3. 数据结构化存储
- JSON格式保存详细数据
- 包含时间戳和采集元数据
- 支持数据对比和趋势分析

## 📁 系统架构

```
getproductsdata/
├── main.py                           # 主程序入口
├── config/
│   ├── config.yaml                   # 基础配置
│   └── competitors.yaml              # 竞争对手配置
├── src/
│   ├── collectors/
│   │   └── competitor_shop_collector.py  # 核心采集器
│   ├── batch/
│   │   └── competitor_batch_processor.py # 批量处理器
│   └── (其他模块...)
├── logs/                             # 日志和截图
├── results/competitors/              # 采集结果
└── test_competitor_collector.py     # 测试脚本
```

## 🚀 使用方法

### 准备工作

1. **确保设备连接正常**
   ```bash
   # 检查设备状态
   adb devices
   
   # 启动Appium服务器
   appium --address 127.0.0.1 --port 4723
   ```

2. **配置竞争对手列表**
   
   编辑 `config/competitors.yaml`：
   ```yaml
   competitors:
     - xiaohongshu_id: "26960695241"
       name: "竞争对手A"
       category: "美妆"
       priority: 1
       status: "active"
   ```

### 基本使用

#### 1. 采集单个竞争对手
```bash
# 采集指定小红书号的店铺数据
python main.py single 26960695241
```

#### 2. 批量采集所有竞争对手
```bash
# 采集配置文件中的所有竞争对手
python main.py batch
```

#### 3. 运行系统测试
```bash
# 测试系统功能是否正常
python main.py test
```

## 📊 采集数据说明

### 店铺基本信息
- 小红书号
- 店铺名称
- 店铺描述
- 粉丝数、获赞数、笔记数等运营指标

### 商品数据
- 商品名称
- 商品价格
- 销量信息
- 商品图片（URL）
- 采集时间戳

### 采集元数据
- 任务ID
- 采集时间
- 执行状态
- 耗时统计
- 错误信息（如果有）

## 📁 结果文件说明

### 详细结果文件
位置：`results/competitors/batch_[timestamp].json`

```json
{
  "batch_id": "batch_1691234567",
  "start_time": "2025-08-09T15:30:00",
  "competitors_count": 1,
  "results": [
    {
      "xiaohongshu_id": "26960695241",
      "success": true,
      "shop_data": {
        "shop_name": "测试店铺",
        "follower_count": 1000,
        "collection_time": "2025-08-09T15:35:00"
      },
      "products": [
        {
          "product_name": "测试商品",
          "price": "¥99.9",
          "sales": "已售100件"
        }
      ],
      "duration_seconds": 45.2
    }
  ]
}
```

### 截图文件
位置：`logs/screenshots/[task_id]/`
- 包含采集过程的关键截图
- 用于调试和验证采集准确性

## ⚙️ 配置说明

### 竞争对手配置 (competitors.yaml)

```yaml
# 竞争对手列表
competitors:
  - xiaohongshu_id: "26960695241"    # 小红书号（必需）
    name: "竞争对手A"                # 显示名称
    category: "美妆"                 # 类别标签
    priority: 1                      # 优先级
    status: "active"                 # 状态：active/inactive
    notes: "主要竞争对手"            # 备注

# 采集设置
collection_settings:
  collection_interval: 60           # 采集间隔（秒）
  max_products: 50                  # 最多采集商品数
  max_contents: 20                  # 最多采集内容数
  scroll_attempts: 10               # 最大滚动次数
  output_format: "json"             # 输出格式
  save_screenshots: true            # 是否保存截图
```

### 基础配置 (config.yaml)

重要设置已优化：
```yaml
device:
  no_reset: true                    # 保持登录状态
  dont_stop_app_on_reset: true      # 不停止应用
```

## 🔧 故障排除

### 常见问题

1. **设备连接失败**
   - 检查无线调试是否开启
   - 尝试重新配对或使用USB连接
   - 确认Appium服务器正在运行

2. **小红书需要重新登录**
   - 已通过 `no_reset: true` 配置解决
   - 如果仍有问题，检查应用是否被系统清理

3. **搜索找不到用户**
   - 确认小红书号是否正确
   - 检查网络连接
   - 查看截图文件了解具体情况

4. **采集数据不完整**
   - 调整滚动次数和等待时间
   - 检查页面布局是否发生变化
   - 查看日志了解具体错误

### 调试方法

1. **查看详细日志**
   ```bash
   tail -f logs/collector.log
   ```

2. **检查截图文件**
   ```bash
   ls -la logs/screenshots/[task_id]/
   ```

3. **运行单步测试**
   ```bash
   python test_competitor_collector.py
   ```

## 📈 扩展功能

### 添加新竞争对手
直接编辑 `config/competitors.yaml` 文件，添加新的竞争对手信息。

### 自定义采集逻辑
修改 `src/collectors/competitor_shop_collector.py` 中的相关方法。

### 数据导出
系统默认保存为JSON格式，可以轻松转换为Excel或CSV：

```python
import json
import pandas as pd

# 读取结果文件
with open('results/competitors/batch_xxx.json', 'r') as f:
    data = json.load(f)

# 转换为DataFrame并导出
df = pd.DataFrame(data['results'])
df.to_excel('competitor_data.xlsx', index=False)
```

## 🎉 系统特色

1. **基于真实手动流程** - 严格按照验证的操作步骤实现
2. **智能反检测机制** - 随机延迟、人类行为模拟
3. **完整错误处理** - 详细的异常捕获和恢复
4. **结构化数据输出** - 便于后续分析和处理
5. **可扩展架构** - 易于添加新功能和优化

## 📞 技术支持

如果遇到问题：
1. 查看日志文件了解详细错误信息
2. 检查截图文件确认页面状态
3. 尝试手动操作验证流程是否改变
4. 根据错误信息调整配置参数

---

**🎯 现在系统已完全开发完成，等待设备重新连接后即可开始测试！**