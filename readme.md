

# 需求

本功能旨在通过自动化技术，在 Mac 电脑上获取小红书平台上竞争对手店铺的销售数据和运营指标。该系统将通过移动端自动化（Appium）技术，模拟用户浏览行为，收集竞争对手的店铺信息、商品数据、销售表现等关键业务指标，为商家提供市场竞争分析支持。

## 概述

本系统采用混合技术方案，结合 Appium 自动化框架和计算机视觉技术，在 Android 平台上获取小红书竞争对手店铺的销售数据。系统设计重点关注反检测能力、数据准确性和批量处理效率。

## 架构

### 系统架构图

```mermaid
graph TB
    A[调度器 Scheduler] --> B[任务管理器 Task Manager]
    B --> C[数据采集引擎 Data Collection Engine]
    C --> D[Appium 控制器]
    C --> E[计算机视觉模块]
    C --> F[OCR 识别模块]
    D --> G[Android 设备/模拟器]
    E --> H[图像处理]
    F --> I[文本识别]
    C --> J[数据处理器 Data Processor]
    J --> K[数据存储 Database]
    J --> L[报告生成器 Report Generator]
    M[配置管理 Config Manager] --> B
    N[日志系统 Logger] --> C
```

### 核心组件

1. **调度器 (Scheduler)** - 管理定时任务和批量执行
2. **任务管理器 (Task Manager)** - 协调各个采集任务
3. **数据采集引擎 (Data Collection Engine)** - 核心采集逻辑
4. **Appium 控制器** - 处理设备操作和导航
5. **计算机视觉模块** - 图像识别和页面状态检测
6. **OCR 识别模块** - 文本数据提取
7. **数据处理器** - 数据清洗和结构化
8. **数据存储** - 持久化存储和历史数据管理

## 组件和接口

### 1. 数据采集引擎 (DataCollectionEngine)

```python
class DataCollectionEngine:
    def __init__(self, appium_controller, vision_module, ocr_module):
        pass

    def collect_shop_data(self, shop_id: str) -> ShopData:
        """采集单个店铺的完整数据"""
        pass

    def collect_product_data(self, shop_id: str) -> List[ProductData]:
        """采集店铺商品数据"""
        pass

    def collect_content_data(self, shop_id: str) -> List[ContentData]:
        """采集店铺内容数据"""
        pass
```

### 2. Appium 控制器 (AppiumController)

```python
class AppiumController:
    def __init__(self, device_config: DeviceConfig):
        pass

    def launch_app(self) -> bool:
        """启动小红书应用"""
        pass

    def login(self, username: str, password: str) -> bool:
        """用户登录"""
        pass

    def navigate_to_shop(self, shop_id: str) -> bool:
        """导航到指定店铺"""
        pass

    def scroll_page(self, direction: str, distance: int):
        """页面滚动操作"""
        pass

    def take_screenshot(self) -> Image:
        """截取屏幕截图"""
        pass
```

### 3. 计算机视觉模块 (VisionModule)

```python
class VisionModule:
    def __init__(self):
        pass

    def detect_page_type(self, screenshot: Image) -> PageType:
        """识别当前页面类型"""
        pass

    def find_elements(self, screenshot: Image, element_type: str) -> List[BoundingBox]:
        """查找页面元素位置"""
        pass

    def verify_page_loaded(self, screenshot: Image) -> bool:
        """验证页面是否完全加载"""
        pass
```

### 4. OCR 识别模块 (OCRModule)

```python
class OCRModule:
    def __init__(self):
        pass

    def extract_text(self, image: Image, region: BoundingBox = None) -> str:
        """从图像中提取文本"""
        pass

    def extract_numbers(self, image: Image, region: BoundingBox = None) -> List[int]:
        """提取数字信息（销量、价格等）"""
        pass

    def extract_shop_metrics(self, screenshot: Image) -> ShopMetrics:
        """提取店铺指标数据"""
        pass
```

## 数据模型

### 店铺数据模型 (ShopData)

```python
@dataclass
class ShopData:
    shop_id: str
    shop_name: str
    follower_count: int
    like_count: int
    note_count: int
    description: str
    avatar_url: str
    collection_time: datetime
    products: List[ProductData]
    contents: List[ContentData]
```

### 商品数据模型 (ProductData)

```python
@dataclass
class ProductData:
    product_id: str
    product_name: str
    price: float
    sales_count: int  # 实际销量
    like_count: int
    comment_count: int
    image_url: str
    product_url: str
    collection_time: datetime
```

### 内容数据模型 (ContentData)

```python
@dataclass
class ContentData:
    content_id: str
    title: str
    content_type: str  # note, video
    publish_time: datetime
    like_count: int
    comment_count: int
    collect_count: int
    view_count: int  # 视频播放量
    is_pinned: bool
    linked_products: List[str]
    collection_time: datetime
```

## 错误处理

### 反检测策略

1. **行为模拟**

    - 随机延迟：操作间隔 2-8 秒随机延迟
    - 滑动轨迹：模拟真实用户的滑动曲线
    - 浏览模式：随机浏览无关内容，降低目标性

2. **设备伪装**

    - 使用真实设备参数配置
    - 定期更换设备指纹信息
    - 模拟不同的网络环境

3. **异常处理**
    - 验证码检测：暂停执行，通知人工处理
    - 限流检测：自动降低操作频率
    - 账号异常：切换备用账号或暂停任务

### 错误恢复机制

```python
class ErrorHandler:
    def handle_network_error(self, error: NetworkError):
        """处理网络错误，重试机制"""
        pass

    def handle_element_not_found(self, error: ElementNotFoundError):
        """处理元素未找到，使用OCR备用方案"""
        pass

    def handle_captcha_detected(self, screenshot: Image):
        """处理验证码，暂停并通知"""
        pass

    def handle_rate_limit(self, error: RateLimitError):
        """处理限流，调整执行频率"""
        pass
```

## 测试策略

### 单元测试

1. **OCR 准确性测试**

    - 使用标准测试图片验证文本识别准确率
    - 测试不同分辨率和光照条件下的识别效果

2. **视觉识别测试**

    - 测试页面类型识别的准确性
    - 验证元素定位的精确度

3. **数据处理测试**
    - 验证数据清洗和格式化逻辑
    - 测试异常数据的处理能力

### 集成测试

1. **端到端流程测试**

    - 完整的店铺数据采集流程
    - 批量处理多个店铺的稳定性

2. **错误场景测试**
    - 网络中断恢复测试
    - 应用崩溃恢复测试
    - 验证码处理测试

### 性能测试

1. **采集效率测试**

    - 单个店铺数据采集时间
    - 批量处理的并发能力

2. **资源使用测试**
    - 内存使用情况监控
    - CPU 使用率分析

## 部署和配置

### 环境要求

-   **操作系统**: macOS 10.15+
-   **Python**: 3.8+
-   **Android SDK**: API Level 28+
-   **设备**: Android 8.0+ 真机或模拟器

### 依赖库

```txt
appium-python-client==2.11.1
opencv-python==4.8.1.78
pytesseract==0.3.10
pillow==10.0.1
selenium==4.15.2
pandas==2.1.3
sqlalchemy==2.0.23
schedule==1.2.0
```

### 配置文件结构

批量采集默认读取 `config/competitors.yaml`。

```yaml
# config.yaml
device:
    platform: "Android"
    device_name: "Android Emulator"
    app_package: "com.xingin.xhs"
    app_activity: ".index.v2.IndexActivityV2"

ocr:
    engine: "tesseract"
    language: "chi_sim"
    confidence_threshold: 0.8

collection:
    delay_range: [2, 8] # 操作延迟范围（秒）
    retry_count: 3
    batch_size: 10

storage:
    database_url: "sqlite:///xiaohongshu_data.db"
    backup_enabled: true

logging:
    level: "INFO"
    file_path: "logs/collector.log"
```
