# 安全检测系统 - GUI视频检测

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-red.svg)](https://opencv.org/)
[![YOLOv8](https://img.shields.io/badge/YOLO-v8%2Fv11-yellow.svg)](https://github.com/ultralytics/ultralytics)

一个基于深度学习的实时安全检测系统，集成了火灾烟雾检测、危险物品检测和人体动作识别功能。

## 📋 目录

- [功能特性](#功能特性)
- [系统架构](#系统架构)
- [安装说明](#安装说明)
- [使用方法](#使用方法)
- [模型说明](#模型说明)
- [项目结构](#项目结构)
- [常见问题](#常见问题)
- [作者信息](#作者信息)
- [许可证](#许可证)

## ✨ 功能特性

### 🔥 火灾烟雾检测
- 实时检测视频中的火焰和烟雾
- 基于YOLOv11模型
- 支持自定义置信度阈值调节

### 🔪 危险物品检测
- 检测刀具、剪刀、手枪等危险物品
- 基于YOLOv8模型
- 多类别危险物品识别

### 🏃 人体动作识别
- 识别人体动作：打架、睡觉、坐着
- 基于ResNet模型
- 危险动作（打架）自动标红警报

### 🎨 可视化界面
- 友好的图形用户界面（Tkinter）
- 实时视频显示和检测结果
- 支持摄像头和视频文件输入
- 实时FPS显示和统计信息
- 可调节的检测置信度滑块
- 检测结果详情列表

### 💾 录制功能
- 保存检测后的视频
- 保存当前帧截图
- 自动生成时间戳文件名

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    GUI界面 (Tkinter)                     │
├─────────────────────────────────────────────────────────┤
│  控制面板  │  信息显示  │       视频显示区域            │
│  - 视频源  │  - FPS     │    (1280x720 Canvas)         │
│  - 播放控制│  - 检测数  │                              │
│  - 检测开关│  - 警报    │                              │
│  - 置信度  │  - 结果    │                              │
│  - 保存    │  - 统计    │                              │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                    检测引擎                              │
├──────────────┬──────────────┬──────────────────────────┤
│ 火灾烟雾检测  │ 危险物品检测  │    人体动作识别          │
│  YOLOv11     │   YOLOv8     │  ResNet50 + YOLO人体检测 │
└──────────────┴──────────────┴──────────────────────────┘
```

## 📦 安装说明

### 环境要求

- Python 3.8 或更高版本
- Windows 10/11（推荐）或 Linux
- 摄像头（可选，用于实时检测）
- GPU（可选，用于加速推理）

### 安装步骤

1. **克隆仓库**

```bash
git clone https://github.com/yourusername/safety-detection-system.git
cd safety-detection-system
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

3. **下载模型文件**

由于模型文件较大，需要单独下载并放置在 `models/` 目录下：

```
models/
├── fire_smoke_yolo11.pt      # 火灾烟雾检测模型
├── dangerous_items_new.pt    # 危险物品检测模型
├── action_model.pth          # 动作识别模型
└── yolov8n.pt               # 人体检测模型
```

**模型下载链接：** [待补充]

4. **创建输出目录**

```bash
mkdir video_results
```

## 🚀 使用方法

### Windows用户

双击运行 `启动GUI视频检测.bat`

### 命令行运行

```bash
python video_detection_gui.py
```

### 使用流程

1. **选择视频源**
   - 点击"打开摄像头"使用电脑摄像头
   - 点击"选择视频文件"上传视频文件（支持 mp4, avi, mov, mkv）

2. **调节检测参数**
   - 使用滑块调节各检测模块的置信度阈值
   - 勾选/取消勾选检测模块开关

3. **开始检测**
   - 点击"开始检测"按钮
   - 实时查看检测结果和统计信息

4. **保存结果**
   - 点击"保存当前帧"保存截图
   - 点击"录制视频"保存检测后的视频

## 🤖 模型说明

### 火灾烟雾检测模型
- **模型架构**: YOLOv11
- **检测类别**: Fire（火焰）、Smoke（烟雾）
- **默认置信度**: 0.25
- **输入尺寸**: 640x640

### 危险物品检测模型
- **模型架构**: YOLOv8
- **检测类别**: Knife（刀具）、Scissors（剪刀）、Pistol（手枪）
- **默认置信度**: 0.30
- **输入尺寸**: 640x640

### 人体动作识别模型
- **模型架构**: ResNet50 + YOLOv8（人体检测）
- **识别动作**: Fighting（打架）、Sleeping（睡觉）、Sitting（坐着）
- **默认置信度**: 0.50
- **输入尺寸**: 224x224

## 📁 项目结构

```
GUI视频检测系统/
├── video_detection_gui.py      # 主程序
├── requirements.txt            # 依赖包列表
├── 启动GUI视频检测.bat         # Windows启动脚本
├── README.md                   # 项目说明文档
├── models/                     # 模型文件目录（需自行下载）
│   ├── fire_smoke_yolo11.pt
│   ├── dangerous_items_new.pt
│   ├── action_model.pth
│   └── yolov8n.pt
└── video_results/              # 检测结果输出目录
    ├── frame_*.jpg            # 保存的截图
    └── video_*.mp4            # 保存的视频
```

## ❓ 常见问题

### 1. 摄像头无法打开

**问题**: 点击"打开摄像头"后提示"未检测到可用摄像头"

**解决方案**:
- 检查摄像头是否已连接
- 确认摄像头驱动是否正常
- 检查Windows隐私设置：设置 > 隐私 > 相机 > 允许应用访问相机
- 关闭其他可能占用摄像头的程序（如Zoom、Teams等）

### 2. 模型加载失败

**问题**: 启动时提示"模型文件不存在"

**解决方案**:
- 确认已下载所有模型文件
- 检查模型文件是否放置在 `models/` 目录下
- 确认模型文件名称正确

### 3. 检测速度慢

**问题**: FPS很低，视频卡顿

**解决方案**:
- 关闭不需要的检测模块
- 降低视频分辨率
- 使用GPU加速（需要安装CUDA版本的PyTorch）
- 提高置信度阈值，减少检测框数量

### 4. 动作识别不准确

**问题**: 动作识别结果与实际不符

**解决方案**:
- 提高动作识别的置信度阈值（推荐0.5-0.7）
- 确保人体在画面中清晰可见
- 避免遮挡和模糊
- 注意：模型对某些动作的识别可能不够准确，这是模型本身的局限性

### 5. 内存占用过高

**问题**: 程序运行时内存占用很大

**解决方案**:
- 关闭不需要的检测模块
- 不要同时录制视频
- 定期重启程序

## 🔧 配置说明

### 修改默认置信度

编辑 `video_detection_gui.py`，找到以下代码：

```python
self.fire_conf = tk.DoubleVar(value=0.25)        # 火灾检测
self.dangerous_conf = tk.DoubleVar(value=0.30)   # 危险物品
self.action_conf = tk.DoubleVar(value=0.50)      # 动作识别
```

### 修改视频显示尺寸

编辑 `video_detection_gui.py`，找到以下代码：

```python
self.video_canvas = tk.Canvas(video_frame, width=1280, height=720, ...)
```

### 添加新的动作类别

如果需要添加新的动作识别类别，需要重新训练模型。

## 📊 性能指标

| 检测模块 | 平均FPS | GPU占用 | 内存占用 |
|---------|---------|---------|---------|
| 仅火灾检测 | 25-30 | ~2GB | ~1GB |
| 仅危险物品 | 25-30 | ~2GB | ~1GB |
| 仅动作识别 | 20-25 | ~3GB | ~1.5GB |
| 全部开启 | 10-15 | ~4GB | ~2GB |

*测试环境: RTX 4060, Intel i7-13700, 16GB RAM*

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📝 更新日志

### v1.0.0 (2026-02-06)
- ✨ 初始版本发布
- 🔥 集成火灾烟雾检测
- 🔪 集成危险物品检测
- 🏃 集成人体动作识别
- 🎨 完整的GUI界面
- 💾 视频录制和截图功能

## 👨‍💻 作者信息

**作者**: huaiminqin  
**邮箱**: 1773242617@qq.com  

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) - 目标检测框架
- [PyTorch](https://pytorch.org/) - 深度学习框架
- [OpenCV](https://opencv.org/) - 计算机视觉库

## 📮 联系方式

如有问题或建议，请通过以下方式联系：

- 📧 Email: 1773242617@qq.com
- 🐛 Issues: [GitHub Issues](https://github.com/huaiminqin/safety-detection-system/issues)

---

⭐ 如果这个项目对你有帮助，请给个Star支持一下！
