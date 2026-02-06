# GitHub上传指南

本文档指导如何将项目上传到GitHub。

## 📋 准备工作

### 1. 清理项目

在上传前，需要删除不应上传的文件：

```bash
# 删除所有视频文件
rm *.mp4 *.avi *.mov *.mkv

# 清空输出目录
rm -rf video_results/*

# 删除模型文件（太大）
# 注意：保留 models/README.md
rm models/*.pt models/*.pth
```

### 2. 检查文件

确认以下文件存在：

- ✅ video_detection_gui.py
- ✅ requirements.txt
- ✅ 启动GUI视频检测.bat
- ✅ README.md
- ✅ INSTALL.md
- ✅ USAGE.md
- ✅ PROJECT_STRUCTURE.md
- ✅ LICENSE
- ✅ .gitignore
- ✅ models/README.md

### 3. 更新文档

在 README.md 中更新以下内容：

- [ ] GitHub仓库链接
- [ ] 模型下载链接
- [ ] 作者GitHub用户名
- [ ] Issues链接

## 🚀 上传步骤

### 方法一：使用GitHub Desktop（推荐新手）

1. **下载并安装 GitHub Desktop**
   - 访问: https://desktop.github.com/
   - 下载并安装

2. **登录GitHub账号**
   - 打开GitHub Desktop
   - File > Options > Accounts
   - 登录你的GitHub账号

3. **创建新仓库**
   - File > New Repository
   - Name: `safety-detection-system`
   - Description: `A real-time safety detection system`
   - Local Path: 选择项目所在目录
   - Initialize with README: 不勾选（我们已有README）
   - Git Ignore: Python
   - License: MIT

4. **添加文件**
   - 所有文件会自动显示在Changes列表
   - 检查要提交的文件
   - 在Summary中输入: `Initial commit: Safety Detection System v1.0.0`
   - 点击 "Commit to main"

5. **发布到GitHub**
   - 点击 "Publish repository"
   - 取消勾选 "Keep this code private"（如果要公开）
   - 点击 "Publish Repository"

### 方法二：使用命令行

1. **初始化Git仓库**

```bash
cd GUI视频检测系统
git init
```

2. **添加文件**

```bash
git add .
```

3. **提交**

```bash
git commit -m "Initial commit: Safety Detection System v1.0.0"
```

4. **在GitHub创建仓库**

- 访问: https://github.com/new
- Repository name: `safety-detection-system`
- Description: `A real-time safety detection system with fire/smoke detection, dangerous items detection, and human action recognition.`
- Public/Private: 选择Public
- 不要勾选 "Initialize this repository with a README"
- 点击 "Create repository"

5. **关联远程仓库**

```bash
git remote add origin https://github.com/你的用户名/safety-detection-system.git
```

6. **推送到GitHub**

```bash
git branch -M main
git push -u origin main
```

## 📝 创建Release

### 1. 准备Release

在GitHub仓库页面：

1. 点击 "Releases"
2. 点击 "Create a new release"

### 2. 填写Release信息

**Tag version**: `v1.0.0`

**Release title**: `Safety Detection System v1.0.0`

**Description**:

```markdown
## 🎉 首次发布

这是安全检测系统的第一个正式版本。

### ✨ 主要功能

- 🔥 火灾烟雾检测
- 🔪 危险物品检测
- 🏃 人体动作识别
- 🎨 友好的GUI界面
- 💾 视频录制和截图功能

### 📦 安装

请参考 [INSTALL.md](INSTALL.md) 进行安装。

### 📥 模型下载

由于模型文件较大，请从以下链接下载：

- [模型文件下载](链接待补充)

### 🐛 已知问题

- 动作识别在某些角度下可能不够准确
- 摄像头检测在某些系统上可能需要手动配置

### 📧 反馈

如有问题或建议，请：
- 提交 [Issue](https://github.com/你的用户名/safety-detection-system/issues)
- 发送邮件至: 1773242617@qq.com

---

**完整更新日志**: https://github.com/你的用户名/safety-detection-system/commits/v1.0.0
```

3. 点击 "Publish release"

## 🎨 美化仓库

### 1. 添加Topics

在仓库主页，点击设置图标，添加以下topics：

```
computer-vision
deep-learning
yolo
pytorch
opencv
python
safety-detection
fire-detection
action-recognition
object-detection
gui
tkinter
```

### 2. 添加About

在仓库主页右侧，点击设置图标：

- **Description**: `A real-time safety detection system with fire/smoke detection, dangerous items detection, and human action recognition.`
- **Website**: 如果有的话
- **Topics**: 已在上面添加

### 3. 创建Issues模板

创建 `.github/ISSUE_TEMPLATE/bug_report.md`:

```markdown
---
name: Bug报告
about: 报告一个问题
title: '[BUG] '
labels: bug
assignees: ''
---

**问题描述**
简要描述遇到的问题。

**复现步骤**
1. 
2. 
3. 

**期望行为**
描述你期望发生什么。

**实际行为**
描述实际发生了什么。

**环境信息**
- 操作系统: [例如 Windows 11]
- Python版本: [例如 3.9.0]
- GPU: [有/无]

**截图**
如果可能，添加截图。

**额外信息**
其他相关信息。
```

### 4. 添加README徽章

在README.md顶部添加：

```markdown
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/你的用户名/safety-detection-system)](https://github.com/你的用户名/safety-detection-system/stargazers)
[![Issues](https://img.shields.io/github/issues/你的用户名/safety-detection-system)](https://github.com/你的用户名/safety-detection-system/issues)
```

## 📤 上传模型文件

由于GitHub单文件限制100MB，模型文件需要使用其他方式分享：

### 选项1: GitHub Releases

如果模型文件<2GB，可以上传到Release：

1. 创建Release
2. 在Assets区域上传模型文件
3. 在README中添加下载链接

### 选项2: Git LFS

```bash
# 安装Git LFS
git lfs install

# 追踪大文件
git lfs track "*.pt"
git lfs track "*.pth"

# 提交
git add .gitattributes
git add models/
git commit -m "Add model files with Git LFS"
git push
```

### 选项3: 第三方云存储

- Google Drive
- 百度网盘
- OneDrive
- Dropbox

在README中提供下载链接。

## ✅ 上传后检查清单

- [ ] 仓库可以正常访问
- [ ] README显示正常
- [ ] 所有文档链接正确
- [ ] .gitignore生效（模型和视频未上传）
- [ ] LICENSE文件存在
- [ ] Topics已添加
- [ ] About信息完整
- [ ] Release已创建
- [ ] 模型下载链接可用

## 🔄 后续维护

### 更新代码

```bash
# 修改代码后
git add .
git commit -m "feat: Add new feature"
git push
```

### 发布新版本

```bash
# 创建新tag
git tag -a v1.1.0 -m "Version 1.1.0"
git push origin v1.1.0

# 在GitHub创建新Release
```

### 处理Issues

1. 及时回复用户问题
2. 标记Issue类型（bug, enhancement, question）
3. 关闭已解决的Issue

### 接受Pull Request

1. Review代码
2. 测试功能
3. Merge或Request Changes

## 📧 获取帮助

如果在上传过程中遇到问题：

- 📖 GitHub文档: https://docs.github.com/
- 💬 GitHub社区: https://github.community/
- 📧 联系作者: 1773242617@qq.com

---

祝你上传顺利！🎉
