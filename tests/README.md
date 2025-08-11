# 测试文件组织说明

## 目录结构

```
tests/
├── README.md                     # 本文件
├── run_coordinate_tests.py       # 运行坐标测试
├── run_flow_tests.py            # 运行流程测试
├── coordinates/                 # 坐标测试
│   ├── test_home_search_button.py       # 首页搜索按钮坐标测试
│   └── test_search_page_button.py       # 搜索页面按钮坐标测试
├── flow/                        # 流程测试
│   └── test_input_function.py           # 输入功能测试
├── integration/                 # 集成测试
│   └── test_complete_search_flow.py     # 完整搜索流程测试
├── manual/                      # 手动测试工具
│   └── test_step_by_step.py            # 分步测试工具
└── unit/                        # 单元测试
```

## 测试类型说明

### 🎯 坐标测试 (`coordinates/`)
测试UI元素坐标的准确性，生成带红色标记的截图用于验证。

**运行方式：**
```bash
# 运行所有坐标测试
python3 tests/run_coordinate_tests.py

# 运行单个坐标测试
python3 tests/coordinates/test_home_search_button.py
python3 tests/coordinates/test_search_page_button.py
```

### 🔄 流程测试 (`flow/`)
测试特定功能流程，如输入、点击等操作。

**运行方式：**
```bash
# 运行所有流程测试
python3 tests/run_flow_tests.py

# 运行单个流程测试
python3 tests/flow/test_input_function.py
```

### 🔗 集成测试 (`integration/`)
测试完整的端到端功能，涉及多个组件协作。

**运行方式：**
```bash
python3 tests/integration/test_complete_search_flow.py
```

### 🛠️ 手动测试工具 (`manual/`)
提供交互式测试工具，方便手动调试。

**运行方式：**
```bash
python3 tests/manual/test_step_by_step.py
```

## 使用指南

### 1. 坐标调试流程
1. 运行坐标测试：`python3 tests/coordinates/test_home_search_button.py`
2. 查看生成的截图文件（带红色标记）
3. 确认红色标记是否准确指向目标UI元素
4. 如果位置不准确，修改`config/config.yaml`中的坐标值
5. 重复测试直到准确

### 2. 功能验证流程
1. 确保设备连接和Appium服务运行
2. 手动设置应用到所需页面状态
3. 运行对应的流程测试
4. 查看测试结果和生成的截图

### 3. 完整流程测试
1. 确保应用在首页状态
2. 运行集成测试验证完整流程
3. 检查每个步骤的截图确认正确性

## 注意事项

- 所有测试都使用`connect_to_current_app()`方法，不会重启应用
- 测试前确保应用在正确的页面状态
- 调试模式会生成带坐标标记的截图
- 测试结果保存在`logs/screenshots/`目录下