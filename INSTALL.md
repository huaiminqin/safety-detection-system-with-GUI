# 安装指南

本文档提供详细的安装步骤和环境配置说明。

## 📋 系统要求

### 最低配置
- **操作系统**: Windows 10/11, Ubuntu 18.04+, macOS 10.14+
- **Python**: 3.8 或更高版本
- **内存**: 8GB RAM
- **存储**: 5GB 可用空间

### 推荐配置
- **操作系统**: Windows 11
- **Python**: 3.9+
- **内存**: 16GB RAM
- **显卡**: NVIDIA GPU (支持CUDA)
- **存储**: 10GB 可用空间

## 🔧 安装步骤

### 1. 安装Python

#### Windows
1. 访问 [Python官网](https://www.python.org/downloads/)
2. 下载Python 3.9或更高版本
3. 安装时勾选 "Add Python to PATH"

#### Linux
```bash
sudo apt update
sudo apt install python3.9 python3-pip
```

#### macOS
```bash
brew install python@3.9
```

### 2. 克隆项目

```bash
git clone https://github.com/yourusername/safety-detection-system.git
cd safety-detection-system
```

### 3. 创建虚拟环境（推荐）

#### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

#### Linux/macOS
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. 安装依赖包

```bash
pip install -r requirements.txt
```

如果安装速度慢，可以使用国内镜像：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 5. 下载模型文件

请参考 `models/README.md` 下载所需的模型文件，并放置在 `models/` 目录下。

### 6. 创建输出目录

```bash
mkdir video_results
```

## 🚀 运行程序

### Windows
双击运行 `启动GUI视频检测.bat`

或在命令行中：
```bash
python video_detection_gui.py
```

### Linux/macOS
```bash
python3 video_detection_gui.py
```

## 🐛 常见安装问题

### 问题1: pip安装失败

**错误信息**: `ERROR: Could not find a version that satisfies the requirement...`

**解决方案**:
```bash
# 升级pip
python -m pip install --upgrade pip

# 重新安装
pip install -r requirements.txt
```

### 问题2: OpenCV安装失败

**错误信息**: `ERROR: Failed building wheel for opencv-python`

**解决方案**:
```bash
# Windows
pip install opencv-python-headless

# Linux需要先安装依赖
sudo apt-get install python3-opencv
pip install opencv-python
```

### 问题3: PyTorch安装失败或速度慢

**解决方案**:

访问 [PyTorch官网](https://pytorch.org/get-started/locally/) 选择合适的版本：

```bash
# CPU版本（较小）
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# GPU版本（需要CUDA）
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### 问题4: 缺少系统库（Linux）

**错误信息**: `ImportError: libGL.so.1: cannot open shared object file`

**解决方案**:
```bash
sudo apt-get install libgl1-mesa-glx
sudo apt-get install libglib2.0-0
```

### 问题5: 权限问题（Linux/macOS）

**错误信息**: `Permission denied`

**解决方案**:
```bash
chmod +x video_detection_gui.py
```

## 🎮 GPU加速配置（可选）

如果你有NVIDIA显卡，可以安装CUDA版本的PyTorch以获得更好的性能。

### 1. 检查CUDA版本

```bash
nvidia-smi
```

### 2. 安装对应版本的PyTorch

访问 [PyTorch官网](https://pytorch.org/get-started/locally/) 选择对应的CUDA版本。

例如，CUDA 11.8:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### 3. 验证GPU可用

```python
import torch
print(torch.cuda.is_available())  # 应该输出 True
print(torch.cuda.get_device_name(0))  # 显示GPU名称
```

## 📦 依赖包说明

主要依赖包及其用途：

| 包名 | 版本 | 用途 |
|------|------|------|
| opencv-python | ≥4.8.0 | 图像处理和视频读取 |
| torch | ≥2.0.0 | 深度学习框架 |
| torchvision | ≥0.15.0 | 图像变换和模型 |
| ultralytics | ≥8.0.0 | YOLO模型 |
| numpy | ≥1.24.0 | 数值计算 |
| Pillow | ≥10.0.0 | 图像处理 |

## 🔍 验证安装

运行以下命令验证安装是否成功：

```python
python -c "import cv2, torch, ultralytics; print('安装成功！')"
```

如果没有错误信息，说明安装成功。

## 📧 获取帮助

如果遇到其他问题，请：

1. 查看 [常见问题](README.md#常见问题)
2. 提交 [GitHub Issue](https://github.com/yourusername/safety-detection-system/issues)
3. 发送邮件至: 1773242617@qq.com

---

安装完成后，请查看 [README.md](README.md) 了解使用方法。
