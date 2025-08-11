#!/bin/bash

# Android环境配置脚本

echo "=== Android开发环境配置 ==="

# 设置Android SDK路径
export ANDROID_HOME=/Users/xiashishi/Library/Android/sdk
export PATH=$PATH:$ANDROID_HOME/platform-tools
export PATH=$PATH:$ANDROID_HOME/emulator
export PATH=$PATH:$ANDROID_HOME/tools
export PATH=$PATH:$ANDROID_HOME/tools/bin

# 添加到shell配置文件
echo "添加Android SDK到shell配置..."
if ! grep -q "ANDROID_HOME" ~/.zshrc; then
    echo "" >> ~/.zshrc
    echo "# Android SDK Configuration" >> ~/.zshrc
    echo "export ANDROID_HOME=/Users/xiashishi/Library/Android/sdk" >> ~/.zshrc
    echo "export PATH=\$PATH:\$ANDROID_HOME/platform-tools" >> ~/.zshrc
    echo "export PATH=\$PATH:\$ANDROID_HOME/emulator" >> ~/.zshrc
    echo "export PATH=\$PATH:\$ANDROID_HOME/tools" >> ~/.zshrc
    echo "export PATH=\$PATH:\$ANDROID_HOME/tools/bin" >> ~/.zshrc
    echo "✓ Android SDK环境变量已添加到 ~/.zshrc"
else
    echo "✓ Android SDK环境变量已存在"
fi

# 检查SDK安装
echo ""
echo "检查Android SDK安装..."
if [ -f "$ANDROID_HOME/platform-tools/adb" ]; then
    echo "✓ ADB工具: $($ANDROID_HOME/platform-tools/adb --version | head -n 1)"
else
    echo "✗ ADB工具未找到"
    exit 1
fi

if [ -d "$ANDROID_HOME/platforms" ]; then
    echo "✓ Android平台: $(ls $ANDROID_HOME/platforms | wc -l) 个已安装"
else
    echo "✗ Android平台未找到"
fi

if [ -f "$ANDROID_HOME/emulator/emulator" ]; then
    echo "✓ Android模拟器已安装"
else
    echo "⚠️  Android模拟器未安装"
fi

# 检查设备连接
echo ""
echo "检查Android设备连接..."
$ANDROID_HOME/platform-tools/adb devices -l

device_count=$($ANDROID_HOME/platform-tools/adb devices | grep -v "List of devices" | grep -c "device")
if [ $device_count -gt 0 ]; then
    echo "✓ 找到 $device_count 个Android设备"
else
    echo "⚠️  未找到Android设备"
    echo ""
    echo "请确认:"
    echo "1. 手机已通过USB连接到电脑"
    echo "2. 手机已启用开发者选项"
    echo "3. 手机已开启USB调试"
    echo "4. 手机已授权USB调试连接"
    echo ""
    echo "设置步骤:"
    echo "- 设置 → 关于手机 → 连续点击'版本号'7次启用开发者选项"
    echo "- 设置 → 开发者选项 → 开启'USB调试'"
    echo "- 连接USB后在手机上点击'允许USB调试'"
fi

# 检查Java环境
echo ""
echo "检查Java环境..."
if command -v java >/dev/null 2>&1; then
    echo "✓ Java: $(java -version 2>&1 | head -n 1)"
else
    echo "⚠️  Java未安装，Appium需要Java环境"
fi

# 检查Node.js和Appium
echo ""
echo "检查Appium环境..."
if command -v node >/dev/null 2>&1; then
    echo "✓ Node.js: $(node --version)"
else
    echo "✗ Node.js未安装"
fi

if command -v appium >/dev/null 2>&1; then
    echo "✓ Appium: $(appium --version)"
else
    echo "✗ Appium未安装"
fi

echo ""
echo "=== 配置完成 ==="
echo "重新打开终端或运行 'source ~/.zshrc' 来应用环境变量"