#!/bin/bash

# 小红书数据采集系统安装脚本

set -e

echo "=== 小红书数据采集系统安装 ==="

# 检查 Python 版本
echo "检查 Python 版本..."
python_version=$(python3 --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+' || echo "0.0")
required_version="3.8"

if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
    echo "错误: 需要 Python 3.8 或更高版本，当前版本: $python_version"
    exit 1
fi
echo "✓ Python 版本检查通过: $(python3 --version)"

# 检查 pip
if ! command -v pip3 &> /dev/null; then
    echo "错误: 未找到 pip3"
    exit 1
fi
echo "✓ pip3 已安装"

# 创建虚拟环境
echo "创建虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ 虚拟环境创建成功"
else
    echo "✓ 虚拟环境已存在"
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 升级 pip
echo "升级 pip..."
pip install --upgrade pip

# 安装依赖
echo "安装 Python 依赖..."
pip install -r requirements.txt
echo "✓ Python 依赖安装完成"

# 检查 Android SDK
echo "检查 Android 环境..."
if [ -z "$ANDROID_HOME" ]; then
    echo "⚠️  警告: ANDROID_HOME 环境变量未设置"
    echo "   请安装 Android SDK 并设置环境变量"
else
    echo "✓ ANDROID_HOME: $ANDROID_HOME"
fi

# 检查 Java
if ! command -v java &> /dev/null; then
    echo "⚠️  警告: 未找到 Java"
    echo "   Appium 需要 Java 环境"
else
    echo "✓ Java: $(java -version 2>&1 | head -n 1)"
fi

# 检查 Node.js (Appium 需要)
if ! command -v node &> /dev/null; then
    echo "⚠️  警告: 未找到 Node.js"
    echo "   建议安装 Node.js 和 Appium Server"
else
    echo "✓ Node.js: $(node --version)"
    
    # 检查 Appium
    if ! command -v appium &> /dev/null; then
        echo "⚠️  Appium Server 未安装"
        echo "   安装命令: npm install -g appium"
    else
        echo "✓ Appium: $(appium --version)"
    fi
fi

# 检查 Tesseract OCR
if ! command -v tesseract &> /dev/null; then
    echo "⚠️  警告: 未找到 Tesseract OCR"
    echo "   安装命令: brew install tesseract"
    echo "   中文语言包: brew install tesseract-lang"
else
    echo "✓ Tesseract OCR: $(tesseract --version | head -n 1)"
fi

# 创建必要的目录
echo "创建目录结构..."
mkdir -p logs
mkdir -p data
mkdir -p temp
echo "✓ 目录结构创建完成"

# 复制配置文件
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ 环境配置文件已创建 (.env)"
    echo "   请编辑 .env 文件配置相关参数"
else
    echo "✓ 环境配置文件已存在"
fi

# 运行系统测试
echo ""
echo "运行系统测试..."
python3 main.py --test

echo ""
echo "=== 安装完成 ==="
echo "启动命令:"
echo "  source venv/bin/activate  # 激活虚拟环境"
echo "  python3 main.py --help    # 查看帮助"
echo "  python3 main.py --test    # 系统测试"
echo ""
echo "请确保以下环境已正确配置:"
echo "  1. Android SDK 和设备/模拟器"
echo "  2. Appium Server"
echo "  3. Tesseract OCR 和中文语言包"
echo "  4. 编辑 .env 文件设置账号信息"