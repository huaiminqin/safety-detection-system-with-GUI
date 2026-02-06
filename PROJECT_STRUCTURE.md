# 项目结构说明

本文档说明项目的文件组织结构和各文件的作用。

## 📁 完整目录结构

```
GUI视频检测系统/
│
├── 📄 video_detection_gui.py          # 主程序文件
├── 📄 requirements.txt                # Python依赖包列表
├── 📄 启动GUI视频检测.bat             # Windows快速启动脚本
│
├── 📖 README.md                       # 项目主文档
├── 📖 INSTALL.md                      # 安装指南
├── 📖 USAGE.md                        # 使用指南
├── 📖 PROJECT_STRUCTURE.md            # 本文件
├── 📄 LICENSE                         # MIT开源许可证
├── 📄 .gitignore                      # Git忽略文件配置
│
├── 📁 models/                         # 模型文件目录
│   ├── 📖 README.md                   # 模型下载说明
│   ├── 🤖 fire_smoke_yolo11.pt       # 火灾烟雾检测模型（需下载）
│   ├── 🤖 dangerous_items_new.pt     # 危险物品检测模型（需下载）
│   ├── 🤖 action_model.pth           # 动作识别模型（需下载）
│   └── 🤖 yolov8n.pt                 # 人体检测模型（需下载）
│
└── 📁 video_results/                  # 检测结果输出目录
    ├── 🖼️ frame_*.jpg                # 保存的截图
    └── 🎬 video_*.mp4                # 保存的视频
```

## 📄 核心文件说明

### video_detection_gui.py
**主程序文件** - 包含所有功能的实现

**主要组件**:
- `Config`: 配置类，定义模型路径和输出目录
- `ACTION_CLASSES`: 15个动作类别定义
- `ACTION_CLASSES_CN`: 动作类别中文映射
- `ModelLoader`: 模型加载器类
- `SafetyDetector`: 检测器类
- `VideoDetectionGUI`: GUI界面类

**代码结构**:
```python
# 配置和常量定义
class Config: ...
ACTION_CLASSES = [...]
ACTION_CLASSES_CN = {...}

# 模型加载
class ModelLoader:
    - __init__()
    - load_fire_model()
    - load_dangerous_model()
    - load_yolo_model()
    - load_action_model()

# 检测引擎
class SafetyDetector:
    - predict_action()
    - detect_frame()
    - draw_detections()

# GUI界面
class VideoDetectionGUI:
    - __init__()
    - detect_cameras()
    - setup_ui()
    - open_camera()
    - open_video()
    - start_detection()
    - pause_detection()
    - stop_detection()
    - detection_loop()
    - update_display()
    - update_detections_list()
    - update_stats()
    - save_frame()
    - toggle_recording()
```

**代码行数**: 约900行

### requirements.txt
**依赖包列表** - 定义项目所需的Python包

```
torch>=2.0.0              # 深度学习框架
torchvision>=0.15.0       # 图像变换
opencv-python>=4.8.0      # 计算机视觉
ultralytics>=8.0.0        # YOLO模型
Pillow>=10.0.0           # 图像处理
numpy>=1.24.0            # 数值计算
```

### 启动GUI视频检测.bat
**Windows启动脚本** - 一键启动程序

```batch
@echo off
cd /d "%~dp0"
python video_detection_gui.py
pause
```

## 📖 文档文件说明

### README.md
**项目主文档** - 项目概述和快速开始

**内容**:
- 项目简介
- 功能特性
- 系统架构
- 安装说明
- 使用方法
- 常见问题
- 作者信息

### INSTALL.md
**安装指南** - 详细的安装步骤

**内容**:
- 系统要求
- 环境配置
- 依赖安装
- 常见安装问题
- GPU配置

### USAGE.md
**使用指南** - 详细的操作说明

**内容**:
- 界面说明
- 功能使用
- 参数调节
- 使用技巧
- 常见问题

### PROJECT_STRUCTURE.md
**本文件** - 项目结构说明

## 📁 目录说明

### models/
**模型文件目录** - 存放深度学习模型

**文件**:
- `fire_smoke_yolo11.pt`: YOLOv11火灾烟雾检测模型 (~50MB)
- `dangerous_items_new.pt`: YOLOv8危险物品检测模型 (~6MB)
- `action_model.pth`: ResNet50动作识别模型 (~100MB)
- `yolov8n.pt`: YOLOv8 Nano人体检测模型 (~6MB)

**注意**: 
- 模型文件不包含在Git仓库中
- 需要单独下载并放置在此目录
- 参考 `models/README.md` 获取下载链接

### video_results/
**输出目录** - 存放检测结果

**文件类型**:
- `frame_YYYYMMDD_HHMMSS.jpg`: 保存的截图
- `video_YYYYMMDD_HHMMSS.mp4`: 保存的视频

**注意**:
- 此目录不包含在Git仓库中
- 程序首次运行时会自动创建
- 可以定期清理以释放空间

## 🔧 配置文件说明

### .gitignore
**Git忽略配置** - 定义不上传到Git的文件

**忽略内容**:
- 模型文件 (*.pt, *.pth)
- 视频文件 (*.mp4, *.avi, *.mov, *.mkv)
- 检测结果 (video_results/)
- Python缓存 (__pycache__/)
- 虚拟环境 (venv/, env/)
- IDE配置 (.vscode/, .idea/)

### LICENSE
**开源许可证** - MIT License

**权限**:
- ✅ 商业使用
- ✅ 修改
- ✅ 分发
- ✅ 私人使用

**条件**:
- 📋 包含许可证和版权声明

## 📊 文件大小统计

| 文件/目录 | 大小 | 说明 |
|----------|------|------|
| video_detection_gui.py | ~50KB | 主程序 |
| requirements.txt | ~1KB | 依赖列表 |
| README.md | ~15KB | 主文档 |
| INSTALL.md | ~8KB | 安装指南 |
| USAGE.md | ~12KB | 使用指南 |
| models/ | ~162MB | 模型文件（需下载） |
| **总计** | **~162MB** | 不含视频和结果 |

## 🔄 版本控制

### Git仓库结构

```
.git/
├── HEAD
├── config
├── description
├── hooks/
├── info/
├── objects/
└── refs/
```

### 提交历史建议

```bash
# 初始提交
git add .
git commit -m "Initial commit: Safety Detection System v1.0.0"

# 功能更新
git commit -m "feat: Add new detection feature"

# Bug修复
git commit -m "fix: Fix camera detection issue"

# 文档更新
git commit -m "docs: Update README and usage guide"
```

## 📦 发布清单

### 上传到GitHub前的检查清单

- [ ] 删除所有视频文件
- [ ] 删除所有模型文件
- [ ] 清空 video_results/ 目录
- [ ] 确认 .gitignore 配置正确
- [ ] 更新 README.md 中的GitHub链接
- [ ] 添加模型下载链接
- [ ] 测试启动脚本
- [ ] 检查代码中的敏感信息
- [ ] 添加 LICENSE 文件
- [ ] 编写 Release Notes

### 推荐的GitHub仓库设置

**仓库名称**: `safety-detection-system`

**描述**: 
```
A real-time safety detection system with fire/smoke detection, 
dangerous items detection, and human action recognition.
```

**标签 (Topics)**:
- computer-vision
- deep-learning
- yolo
- pytorch
- opencv
- safety-detection
- fire-detection
- action-recognition

**README Badges**:
- Python版本
- License
- Stars
- Forks
- Issues

## 🔗 相关链接

- **PyTorch**: https://pytorch.org/
- **Ultralytics YOLO**: https://github.com/ultralytics/ultralytics
- **OpenCV**: https://opencv.org/
- **Python**: https://www.python.org/

## 📧 联系方式

**作者**: huaiminqin  
**邮箱**: 1773242617@qq.com

---

最后更新: 2024-02-06
