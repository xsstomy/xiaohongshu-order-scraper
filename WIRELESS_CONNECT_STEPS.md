# 无线调试连接步骤

## 当前信息
- IP和端口: `192.168.3.4:40235`
- 配对码: `481481`

## 手动连接步骤

### 第一步：配对设备
打开一个新的终端窗口，运行以下命令：

```bash
/Users/xiashishi/Library/Android/sdk/platform-tools/adb pair 192.168.3.4:39385
```

当提示输入配对码时，输入：`481481`

### 第二步：连接设备
配对成功后，运行：

```bash
/Users/xiashishi/Library/Android/sdk/platform-tools/adb connect 192.168.3.4:39385
```

### 第三步：验证连接
检查设备是否连接成功：

```bash
/Users/xiashishi/Library/Android/sdk/platform-tools/adb devices
```

应该看到类似这样的输出：
```
List of devices attached
192.168.3.4:40235    device
```

## 如果遇到问题

### 问题1：配对码过期
- 在手机上重新生成配对码
- 无线调试页面 → 使用配对码配对设备 → 获取新的配对码

### 问题2：网络连接问题
- 确保手机和电脑在同一WiFi网络
- 检查WiFi网络是否稳定
- 尝试重启手机的无线调试功能

### 问题3：ADB协议错误
- 运行：`adb kill-server && adb start-server`
- 重新尝试配对

## 连接成功后
一旦连接成功，回到我们的项目继续测试！