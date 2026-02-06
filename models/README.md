# 模型文件说明

本目录用于存放检测模型文件。由于模型文件较大，未包含在Git仓库中，需要单独下载。

## 📥 所需模型文件

请将以下模型文件放置在此目录下：

### 1. fire_smoke_yolo11.pt
- **用途**: 火灾和烟雾检测
- **模型**: YOLOv11
- **大小**: 约 50MB
- **下载链接**: [待补充]

### 2. dangerous_items_new.pt
- **用途**: 危险物品检测（刀具、剪刀、手枪等）
- **模型**: YOLOv8
- **大小**: 约 6MB
- **下载链接**: [待补充]

### 3. action_model.pth
- **用途**: 人体动作识别
- **模型**: ResNet50
- **大小**: 约 100MB
- **下载链接**: [待补充]

### 4. yolov8n.pt
- **用途**: 人体检测（用于动作识别）
- **模型**: YOLOv8 Nano
- **大小**: 约 6MB
- **下载链接**: https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt

## 📂 目录结构

下载完成后，目录结构应如下：

```
models/
├── README.md                  # 本文件
├── fire_smoke_yolo11.pt      # 火灾烟雾检测模型
├── dangerous_items_new.pt    # 危险物品检测模型
├── action_model.pth          # 动作识别模型
└── yolov8n.pt               # 人体检测模型
```

## ⚠️ 注意事项

1. 所有模型文件必须放在此目录下，否则程序无法运行
2. 请勿修改模型文件名
3. 确保下载的模型文件完整，未损坏
4. 模型文件较大，下载可能需要一些时间

## 🔍 验证模型

下载完成后，可以通过以下方式验证模型是否正确：

```python
import torch
from ultralytics import YOLO

# 验证YOLO模型
fire_model = YOLO('fire_smoke_yolo11.pt')
dangerous_model = YOLO('dangerous_items_new.pt')
yolo_model = YOLO('yolov8n.pt')

# 验证动作识别模型
action_model = torch.load('action_model.pth')
print("所有模型加载成功！")
```

## 📧 联系方式

如果模型下载链接失效或有其他问题，请联系：
- Email: 1773242617@qq.com
