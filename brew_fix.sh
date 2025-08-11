#!/bin/bash
# macOS 15 + 国内镜像 一键修复脚本
# 保存为 brew_fix.sh，执行：bash brew_fix.sh

echo "🚀 开始修复 Homebrew 版本识别和加速下载..."

# ===== 1. 让 Homebrew 识别 macOS 15 =====
echo "📦 伪装 Homebrew 为 macOS 14..."
export HOMEBREW_MACOS_VERSION=14.0
if ! grep -q "HOMEBREW_MACOS_VERSION" ~/.zshrc; then
    echo 'export HOMEBREW_MACOS_VERSION=14.0' >> ~/.zshrc
fi

# ===== 2. 切换 Homebrew 镜像到清华源 =====
echo "🌏 切换 Homebrew 源为清华镜像..."
git -C "$(brew --repo)" remote set-url origin https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git
git -C "$(brew --repo homebrew/core)" remote set-url origin https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles' >> ~/.zshrc

# ===== 3. 更新 Homebrew =====
echo "🔄 更新 Homebrew..."
brew update --force --quiet
brew upgrade

echo "✅ 修复完成！请重新打开终端后运行："
echo "   brew reinstall tesseract-lang"
