# OCR商品列表提取功能

本项目新增了基于OCR技术的小红书商品列表信息提取功能，能够从商品排序页面截图中自动提取商品名称、价格、销量、图标等关键信息。

## 🎯 核心功能

### 1. 商品信息提取
- **商品名称**：智能识别商品标题文本
- **单价**：支持多种价格格式（¥199.00、299元等）
- **销量**：识别"X人付款"、"已售X"等格式
- **图标**：自动裁剪并保存商品缩略图

### 2. 批量处理能力
- 自动检测商品条目边界
- 批量提取多个商品信息
- 支持固定分割作为后备方案

### 3. 小红书优化
- 针对小红书界面布局优化
- 专用的正则表达式模式
- 支持中文文本识别（需配置中文语言包）

## 🔧 主要方法

### OCRModule 新增方法

```python
# 商品列表批量提取
def extract_product_list(image: Image.Image, save_icons: bool = True) -> List[ProductData]

# 商品边界检测
def detect_product_boundaries(image: Image.Image) -> List[BoundingBox]

# 单个商品信息提取
def extract_single_product_from_list(product_image: Image.Image, bbox: BoundingBox) -> Dict[str, any]

# 商品图标提取
def extract_product_icon(product_image: Image.Image, product_id: str) -> Optional[str]

# 小红书价格提取
def _extract_xiaohongshu_price(text: str) -> float

# 小红书销量提取
def _extract_xiaohongshu_sales(text: str) -> int
```

## 📊 数据模型扩展

`ProductData` 模型新增字段：
```python
icon_path: Optional[str] = None  # 商品图标本地路径
position_in_list: Optional[int] = None  # 在商品列表中的位置
```

## 🚀 使用示例

### 基本使用
```python
from src.vision.ocr_module import OCRModule
from PIL import Image

# 初始化OCR模块
ocr = OCRModule()

# 加载商品列表截图
image = Image.open("product_list_screenshot.png")

# 提取商品信息
products = ocr.extract_product_list(image)

# 处理结果
for product in products:
    print(f"商品: {product.product_name}")
    print(f"价格: ¥{product.price:.2f}")
    print(f"销量: {product.sales_count}人付款")
    print(f"图标: {product.icon_path}")
```

### 演示脚本
```bash
# 使用测试图像
python demo_ocr_product_list.py

# 使用真实截图
python demo_ocr_product_list.py /path/to/screenshot.png
```

## 🧪 测试验证

```bash
# 运行单元测试
source venv/bin/activate
python tests/unit/test_ocr_product_list.py

# 运行演示脚本
python demo_ocr_product_list.py
```

## ⚙️ 配置说明

### OCR配置 (config.yaml)
```yaml
ocr:
  engine: "tesseract"
  language: "eng"  # "chi_sim" for Chinese (需要中文语言包)
  confidence_threshold: 0.8
  config: "--psm 6"
```

### 中文支持
1. 安装Tesseract中文语言包
2. 设置TESSDATA_PREFIX环境变量
3. 修改配置文件语言为"chi_sim"

## 📁 输出结构

```
data/
├── product_icons/          # 商品图标保存目录
│   ├── product_abc123.png
│   └── product_def456.png
└── ...

output/
└── product_extraction_20250810_150000.json  # 提取结果JSON文件
```

## 🎨 识别模式

### 支持的价格格式
- `¥199.00`
- `¥ 88.88`  
- `299元`
- `价格¥156.50`

### 支持的销量格式
- `1000人付款`
- `3.5万人付款`
- `已售999`
- `已售2千`
- `5k人付款`

## ⚠️ 注意事项

1. **图像质量**：确保截图清晰，文字可读
2. **布局适配**：针对小红书标准商品列表布局优化
3. **语言包**：中文识别需要正确配置tessdata路径
4. **错误处理**：包含完整的异常处理和日志记录

## 🔍 核心算法

### 商品边界检测
1. 图像预处理（灰度化、阈值处理）
2. 轮廓检测和过滤
3. 按面积和宽高比筛选商品区域
4. 固定分割作为后备方案

### 文本提取优化
1. 自适应阈值处理
2. 降噪和形态学操作
3. 分区域OCR识别
4. 置信度过滤

### 商品名称识别
1. 过滤价格和销量行
2. 识别中文字符比例
3. 按长度和内容智能选择
4. 多行文本合并处理

## 📈 性能特点

- **准确性**：针对小红书界面优化的识别算法
- **鲁棒性**：多层错误处理和后备方案
- **扩展性**：模块化设计，易于扩展新功能
- **可测试性**：完整的单元测试覆盖

---

*该功能是小红书数据采集系统的重要组成部分，为自动化商品信息收集提供了强大的OCR支持。*