#!/bin/bash

# 快速无线连接脚本
# 使用方法: ./quick_connect.sh IP:PORT PAIRING_CODE

ADB="/Users/xiashishi/Library/Android/sdk/platform-tools/adb"

if [ $# -ne 2 ]; then
    echo "使用方法: $0 <IP:端口> <配对码>"
    echo "例如: $0 192.168.1.100:37755 123456"
    exit 1
fi

IP_PORT=$1
PAIRING_CODE=$2

echo "=== 无线调试连接 ==="
echo "IP:端口: $IP_PORT"
echo "配对码: $PAIRING_CODE"
echo ""

# 配对设备
echo "🔗 正在配对设备..."
if echo "$PAIRING_CODE" | $ADB pair $IP_PORT; then
    echo "✅ 配对成功!"
    
    # 等待一会儿
    sleep 2
    
    # 连接设备
    echo "🔌 正在连接设备..."
    if $ADB connect $IP_PORT; then
        echo "✅ 连接成功!"
        
        # 检查设备
        echo ""
        echo "📱 检查连接状态:"
        $ADB devices -l
        
        # 获取设备信息
        echo ""
        echo "📋 设备信息:"
        DEVICE_ID=$($ADB devices | grep -v "List of devices" | head -1 | cut -f1)
        
        if [ ! -z "$DEVICE_ID" ]; then
            MODEL=$($ADB -s $DEVICE_ID shell getprop ro.product.model)
            VERSION=$($ADB -s $DEVICE_ID shell getprop ro.build.version.release)
            API=$($ADB -s $DEVICE_ID shell getprop ro.build.version.sdk)
            
            echo "📱 型号: $MODEL"
            echo "🤖 Android: $VERSION (API $API)"
            
            # 检查小红书App
            if $ADB -s $DEVICE_ID shell pm list packages com.xingin.xhs | grep -q com.xingin.xhs; then
                echo "📱 小红书App: ✅ 已安装"
            else
                echo "📱 小红书App: ❌ 未安装"
            fi
            
            echo ""
            echo "🎉 无线调试连接完成!"
            echo "设备ID: $DEVICE_ID"
        fi
    else
        echo "❌ 设备连接失败"
        exit 1
    fi
else
    echo "❌ 设备配对失败"
    exit 1
fi