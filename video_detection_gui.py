"""
安全检测系统 - GUI可视化版本
集成: 火灾烟雾检测 + 危险物品检测 + 人体动作识别

功能:
- 可视化界面操作
- 上传视频文件或使用摄像头
- 实时调节检测置信度
- 显示检测结果和统计
- 警报提示
- 保存检测视频

运行方式:
    python video_detection_gui.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import torch
import torch.nn as nn
from torchvision import transforms, models
from ultralytics import YOLO
import numpy as np
from pathlib import Path
import time
from datetime import datetime
from PIL import Image, ImageTk
import threading


# ==================== 配置 ====================
class Config:
    FIRE_MODEL = 'models/fire_smoke_yolo11.pt'
    DANGEROUS_MODEL = 'models/dangerous_items_new.pt'
    ACTION_MODEL = 'models/action_model.pth'
    YOLO_MODEL = 'models/yolov8n.pt'
    OUTPUT_FOLDER = 'video_results'

# 动作类别
ACTION_CLASSES = [
    'calling', 'clapping', 'cycling', 'dancing', 'drinking',
    'eating', 'fighting', 'hugging', 'laughing', 'listening_to_music',
    'running', 'sitting', 'sleeping', 'texting', 'using_laptop'
]

# 动作类别中文映射 - 只保留打架、睡觉、坐着，其他都归类为坐着
ACTION_CLASSES_CN = {
    'calling': '坐着', 'clapping': '坐着', 'cycling': '坐着',
    'dancing': '坐着', 'drinking': '坐着', 'eating': '坐着',
    'fighting': '打架', 'hugging': '坐着', 'laughing': '坐着',
    'listening_to_music': '坐着', 'running': '坐着', 'sitting': '坐着',
    'sleeping': '睡觉', 'texting': '坐着', 'using_laptop': '坐着'
}

DANGEROUS_ACTIONS = ['fighting']

# ==================== 模型加载器 ====================
class ModelLoader:
    def __init__(self, status_callback=None):
        self.status_callback = status_callback
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        self.update_status(f"设备: {self.device}")
        if self.device == 'cuda':
            self.update_status(f"GPU: {torch.cuda.get_device_name(0)}")
        
        self.fire_model = self.load_fire_model()
        self.dangerous_model = self.load_dangerous_model()
        self.yolo_model = self.load_yolo_model()
        self.action_model = self.load_action_model()
        
        self.action_transform = transforms.Compose([
            transforms.ToPILImage(),
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def update_status(self, message):
        if self.status_callback:
            self.status_callback(message)
        print(message)

    
    def load_fire_model(self):
        if Path(Config.FIRE_MODEL).exists():
            try:
                model = YOLO(Config.FIRE_MODEL)
                self.update_status("✓ 火灾烟雾检测模型加载成功")
                return model
            except Exception as e:
                self.update_status(f"✗ 火灾烟雾模型加载失败: {e}")
        else:
            self.update_status("✗ 火灾烟雾模型文件不存在")
        return None
    
    def load_dangerous_model(self):
        if Path(Config.DANGEROUS_MODEL).exists():
            try:
                model = YOLO(Config.DANGEROUS_MODEL)
                self.update_status("✓ 危险物品检测模型加载成功")
                return model
            except Exception as e:
                self.update_status(f"✗ 危险物品模型加载失败: {e}")
        else:
            self.update_status("✗ 危险物品模型文件不存在")
        return None
    
    def load_yolo_model(self):
        if Path(Config.YOLO_MODEL).exists():
            model = YOLO(Config.YOLO_MODEL)
        else:
            model = YOLO('yolov8n.pt')
        self.update_status("✓ 通用检测模型加载成功")
        return model
    
    def load_action_model(self):
        if not Path(Config.ACTION_MODEL).exists():
            self.update_status("✗ 动作识别模型文件不存在")
            return None
        
        try:
            checkpoint = torch.load(Config.ACTION_MODEL, map_location=self.device)
            fc_weight_shape = checkpoint['model_state_dict']['fc.weight'].shape
            
            if fc_weight_shape[1] == 2048:
                model = models.resnet50(weights=None)
            elif fc_weight_shape[1] == 512:
                model = models.resnet18(weights=None)
            else:
                raise ValueError(f"未知的模型类型")
            
            num_features = model.fc.in_features
            model.fc = nn.Linear(num_features, len(ACTION_CLASSES))
            model.load_state_dict(checkpoint['model_state_dict'])
            model = model.to(self.device)
            model.eval()
            
            self.update_status("✓ 动作识别模型加载成功")
            return model
        except Exception as e:
            self.update_status(f"✗ 动作识别模型加载失败: {e}")
            return None


# ==================== 检测器 ====================
class SafetyDetector:
    def __init__(self, model_loader):
        self.ml = model_loader
        self.stats = {
            'fire': 0, 'smoke': 0, 'dangerous': 0,
            'action': 0, 'dangerous_action': 0, 'total_frames': 0
        }
        self.enable_fire = True
        self.enable_dangerous = True
        self.enable_action = True
    
    def predict_action(self, person_img):
        if self.ml.action_model is None:
            return None, 0.0
        try:
            if len(person_img.shape) == 3 and person_img.shape[2] == 3:
                person_rgb = cv2.cvtColor(person_img, cv2.COLOR_BGR2RGB)
            else:
                person_rgb = person_img
            
            image_tensor = self.ml.action_transform(person_rgb).unsqueeze(0).to(self.ml.device)
            with torch.no_grad():
                outputs = self.ml.action_model(image_tensor)
                probabilities = torch.softmax(outputs, dim=1)
                confidence, predicted = probabilities.max(1)
            
            action_class = ACTION_CLASSES[predicted.item()]
            conf = confidence.item()
            
            # 将其他12个动作标签重映射为sitting
            if action_class not in ['fighting', 'sleeping', 'sitting']:
                action_class = 'sitting'
            
            return action_class, conf
        except:
            return None, 0.0
    
    def detect_frame(self, frame, fire_conf, dangerous_conf, action_conf):
        self.stats['total_frames'] += 1
        detections = []
        
        # 火灾烟雾检测
        if self.enable_fire and self.ml.fire_model:
            try:
                results = self.ml.fire_model.predict(source=frame, conf=fire_conf, verbose=False)
                if results and len(results) > 0:
                    for box in results[0].boxes:
                        cls_id = int(box.cls[0])
                        conf = float(box.conf[0])
                        class_name = self.ml.fire_model.names[cls_id]
                        bbox = box.xyxy[0].cpu().numpy().astype(int)
                        
                        class_cn = '火灾' if 'fire' in class_name.lower() else '烟雾'
                        if 'fire' in class_name.lower():
                            self.stats['fire'] += 1
                        else:
                            self.stats['smoke'] += 1
                        
                        detections.append({
                            'type': 'fire', 'class': class_name, 'class_cn': class_cn,
                            'confidence': conf, 'bbox': bbox, 'color': (0, 0, 255), 'priority': 1
                        })
            except:
                pass

        
        # 危险物品检测
        if self.enable_dangerous and self.ml.dangerous_model:
            try:
                results = self.ml.dangerous_model.predict(source=frame, conf=dangerous_conf, verbose=False)
                if results and len(results) > 0:
                    for box in results[0].boxes:
                        cls_id = int(box.cls[0])
                        conf = float(box.conf[0])
                        class_name = self.ml.dangerous_model.names[cls_id]
                        bbox = box.xyxy[0].cpu().numpy().astype(int)
                        
                        cn_map = {'knife': '刀具', 'Knife': '刀具', 'scissors': '剪刀',
                                 'Scissors': '剪刀', 'pistol': '手枪', 'Pistol': '手枪'}
                        self.stats['dangerous'] += 1
                        
                        detections.append({
                            'type': 'dangerous', 'class': class_name,
                            'class_cn': cn_map.get(class_name, class_name),
                            'confidence': conf, 'bbox': bbox, 'color': (0, 165, 255), 'priority': 2
                        })
            except:
                pass
        
        # 人体检测 + 动作识别
        if self.enable_action and self.ml.action_model:
            try:
                results = self.ml.yolo_model.predict(source=frame, conf=0.3, verbose=False)
                if results and len(results) > 0:
                    for box in results[0].boxes:
                        cls_id = int(box.cls[0])
                        if cls_id == 0:  # 检测到人
                            bbox = box.xyxy[0].cpu().numpy().astype(int)
                            x1, y1, x2, y2 = bbox
                            person_img = frame[y1:y2, x1:x2]
                            
                            if person_img.size > 0:
                                action, action_confidence = self.predict_action(person_img)
                                # 只有当置信度超过阈值时才显示动作识别结果
                                if action and action_confidence >= action_conf:
                                    action_cn = ACTION_CLASSES_CN.get(action, action)
                                    is_dangerous = action in DANGEROUS_ACTIONS
                                    
                                    self.stats['action'] += 1
                                    if is_dangerous:
                                        self.stats['dangerous_action'] += 1
                                    
                                    detections.append({
                                        'type': 'action', 'class': action, 'class_cn': action_cn,
                                        'confidence': action_confidence, 'bbox': bbox,
                                        'color': (0, 0, 255) if is_dangerous else (0, 255, 0),
                                        'priority': 1 if is_dangerous else 3, 'is_dangerous': is_dangerous
                                    })
            except:
                pass
        
        return detections

    
    def draw_detections(self, frame, detections):
        detections.sort(key=lambda x: x['priority'])
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            color = det['color']
            # 使用英文标签，避免OpenCV中文显示问题
            label = f"{det['class']} {det['confidence']*100:.1f}%"
            thickness = 3 if det['priority'] == 1 else 2
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
            
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.6
            (text_w, text_h), _ = cv2.getTextSize(label, font, font_scale, 2)
            cv2.rectangle(frame, (x1, y1-text_h-10), (x1+text_w+10, y1), color, -1)
            cv2.putText(frame, label, (x1+5, y1-5), font, font_scale, (255, 255, 255), 2)
        return frame

# ==================== GUI应用 ====================
class VideoDetectionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("安全检测系统 - 视频检测")
        # 设置为全屏或最大化
        self.root.state('zoomed')  # Windows下最大化窗口
        self.root.resizable(True, True)
        
        # 变量
        self.video_source = None
        self.cap = None
        self.is_playing = False
        self.video_writer = None
        self.current_frame = None
        self.available_cameras = []  # 可用摄像头列表
        
        # 置信度变量和标签
        self.fire_conf = tk.DoubleVar(value=0.25)
        self.dangerous_conf = tk.DoubleVar(value=0.30)
        self.action_conf = tk.DoubleVar(value=0.50)  # 提高动作识别阈值，减少误判
        
        self.fire_conf_label = tk.StringVar(value="0.25")
        self.dangerous_conf_label = tk.StringVar(value="0.30")
        self.action_conf_label = tk.StringVar(value="0.50")
        
        # 检测开关
        self.enable_fire = tk.BooleanVar(value=True)
        self.enable_dangerous = tk.BooleanVar(value=True)
        self.enable_action = tk.BooleanVar(value=True)
        
        # 统计变量
        self.fps_var = tk.StringVar(value="FPS: 0.0")
        self.detections_var = tk.StringVar(value="检测数: 0")
        self.alert_var = tk.StringVar(value="状态: 等待中")
        
        self.setup_ui()
        self.detect_cameras()  # 检测可用摄像头
        self.load_models()
    
    def detect_cameras(self):
        """检测可用的摄像头 - 改进版"""
        self.available_cameras = []
        
        self.log("正在检测摄像头...")
        
        # 方法1: 直接尝试打开索引0（最常见的默认摄像头）
        try:
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    self.available_cameras.append(0)
                    self.log("✓ 检测到摄像头 0 (DSHOW)")
                cap.release()
        except Exception as e:
            self.log(f"DSHOW方式失败: {e}")
        
        # 如果DSHOW失败，尝试默认方式打开索引0
        if 0 not in self.available_cameras:
            try:
                cap = cv2.VideoCapture(0)
                if cap.isOpened():
                    ret, _ = cap.read()
                    if ret:
                        self.available_cameras.append(0)
                        self.log("✓ 检测到摄像头 0 (默认方式)")
                    cap.release()
            except Exception as e:
                self.log(f"默认方式失败: {e}")
        
        # 尝试检测其他摄像头（索引1-2）
        if len(self.available_cameras) > 0:
            for i in range(1, 3):
                try:
                    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
                    if cap.isOpened():
                        ret, _ = cap.read()
                        if ret:
                            self.available_cameras.append(i)
                            self.log(f"✓ 检测到摄像头 {i}")
                        cap.release()
                except:
                    pass
        
        if len(self.available_cameras) == 0:
            self.log("✗ 未检测到可用摄像头")
            self.log("提示: 请检查以下事项：")
            self.log("  1. 摄像头是否已连接")
            self.log("  2. 摄像头驱动是否正常")
            self.log("  3. 是否有其他程序占用摄像头")
            self.log("  4. Windows隐私设置是否允许应用访问摄像头")
        else:
            self.log(f"✓ 成功检测到 {len(self.available_cameras)} 个摄像头: {self.available_cameras}")
    
    def setup_ui(self):
        # 主容器
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # ========== 第1列：左侧控制面板 ==========
        control_frame = ttk.LabelFrame(main_frame, text="控制面板", padding="10")
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # 视频源选择
        ttk.Label(control_frame, text="视频源:", font=('Microsoft YaHei', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Button(control_frame, text="打开摄像头", command=self.open_camera, width=20).grid(row=1, column=0, pady=5)
        ttk.Button(control_frame, text="选择视频文件", command=self.open_video, width=20).grid(row=2, column=0, pady=5)

        
        # 播放控制
        ttk.Separator(control_frame, orient='horizontal').grid(row=3, column=0, sticky=(tk.W, tk.E), pady=10)
        ttk.Label(control_frame, text="播放控制:", font=('Microsoft YaHei', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=5)
        ttk.Button(control_frame, text="开始检测", command=self.start_detection, width=20).grid(row=5, column=0, pady=5)
        ttk.Button(control_frame, text="暂停", command=self.pause_detection, width=20).grid(row=6, column=0, pady=5)
        ttk.Button(control_frame, text="停止", command=self.stop_detection, width=20).grid(row=7, column=0, pady=5)
        
        # 检测模块开关
        ttk.Separator(control_frame, orient='horizontal').grid(row=8, column=0, sticky=(tk.W, tk.E), pady=10)
        ttk.Label(control_frame, text="检测模块:", font=('Microsoft YaHei', 10, 'bold')).grid(row=9, column=0, sticky=tk.W, pady=5)
        ttk.Checkbutton(control_frame, text="火灾烟雾检测", variable=self.enable_fire).grid(row=10, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(control_frame, text="危险物品检测", variable=self.enable_dangerous).grid(row=11, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(control_frame, text="动作识别", variable=self.enable_action).grid(row=12, column=0, sticky=tk.W, pady=2)
        
        # 置信度调节
        ttk.Separator(control_frame, orient='horizontal').grid(row=13, column=0, sticky=(tk.W, tk.E), pady=10)
        ttk.Label(control_frame, text="置信度阈值:", font=('Microsoft YaHei', 10, 'bold')).grid(row=14, column=0, sticky=tk.W, pady=5)
        
        ttk.Label(control_frame, text="火灾检测:").grid(row=15, column=0, sticky=tk.W)
        fire_scale = ttk.Scale(control_frame, from_=0.1, to=0.9, variable=self.fire_conf, orient=tk.HORIZONTAL, command=self.update_fire_conf)
        fire_scale.grid(row=16, column=0, sticky=(tk.W, tk.E), pady=2)
        ttk.Label(control_frame, textvariable=self.fire_conf_label, foreground='blue').grid(row=17, column=0, sticky=tk.W)
        
        ttk.Label(control_frame, text="危险物品:").grid(row=18, column=0, sticky=tk.W)
        dangerous_scale = ttk.Scale(control_frame, from_=0.1, to=0.9, variable=self.dangerous_conf, orient=tk.HORIZONTAL, command=self.update_dangerous_conf)
        dangerous_scale.grid(row=19, column=0, sticky=(tk.W, tk.E), pady=2)
        ttk.Label(control_frame, textvariable=self.dangerous_conf_label, foreground='blue').grid(row=20, column=0, sticky=tk.W)
        
        ttk.Label(control_frame, text="动作识别:").grid(row=21, column=0, sticky=tk.W)
        action_scale = ttk.Scale(control_frame, from_=0.1, to=0.9, variable=self.action_conf, orient=tk.HORIZONTAL, command=self.update_action_conf)
        action_scale.grid(row=22, column=0, sticky=(tk.W, tk.E), pady=2)
        ttk.Label(control_frame, textvariable=self.action_conf_label, foreground='blue').grid(row=23, column=0, sticky=tk.W)
        
        # 保存功能
        ttk.Separator(control_frame, orient='horizontal').grid(row=24, column=0, sticky=(tk.W, tk.E), pady=10)
        ttk.Button(control_frame, text="保存当前帧", command=self.save_frame, width=20).grid(row=25, column=0, pady=5)
        ttk.Button(control_frame, text="录制视频", command=self.toggle_recording, width=20).grid(row=26, column=0, pady=5)

        
        # ========== 第2列：中间信息面板 ==========
        info_column = ttk.Frame(main_frame)
        info_column.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # 检测信息
        info_frame = ttk.LabelFrame(info_column, text="检测信息", padding="10")
        info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 状态信息
        status_grid = ttk.Frame(info_frame)
        status_grid.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        ttk.Label(status_grid, text="FPS:", font=('Microsoft YaHei', 10)).grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Label(status_grid, textvariable=self.fps_var, font=('Microsoft YaHei', 10, 'bold')).grid(row=0, column=1, sticky=tk.W)
        
        ttk.Label(status_grid, text="检测数:", font=('Microsoft YaHei', 10)).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Label(status_grid, textvariable=self.detections_var, font=('Microsoft YaHei', 10, 'bold')).grid(row=1, column=1, sticky=tk.W)
        
        # 警报状态
        self.alert_label = ttk.Label(info_frame, textvariable=self.alert_var, font=('Microsoft YaHei', 12, 'bold'), foreground='green')
        self.alert_label.grid(row=1, column=0, pady=10)
        
        # 检测结果列表（中文显示）
        detections_frame = ttk.LabelFrame(info_column, text="检测结果详情", padding="10")
        detections_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.detections_list = tk.Text(detections_frame, height=10, width=40, font=('Microsoft YaHei', 9))
        self.detections_list.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_det = ttk.Scrollbar(detections_frame, orient='vertical', command=self.detections_list.yview)
        scrollbar_det.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.detections_list['yscrollcommand'] = scrollbar_det.set
        
        # 统计信息
        stats_frame = ttk.LabelFrame(info_column, text="统计信息", padding="10")
        stats_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.stats_text = tk.Text(stats_frame, height=8, width=40, font=('Courier', 9))
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # 日志区域
        log_frame = ttk.LabelFrame(info_column, text="系统日志", padding="5")
        log_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.log_text = tk.Text(log_frame, height=6, width=40, font=('Courier', 8))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar = ttk.Scrollbar(log_frame, orient='vertical', command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text['yscrollcommand'] = scrollbar.set
        
        # 配置info_column内部权重
        info_column.rowconfigure(1, weight=1)  # 检测结果可扩展
        info_column.rowconfigure(3, weight=1)  # 日志可扩展
        info_column.columnconfigure(0, weight=1)
        
        # ========== 第3列：右侧视频显示 ==========
        video_column = ttk.Frame(main_frame)
        video_column.grid(row=0, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # 视频显示
        video_frame = ttk.LabelFrame(video_column, text="视频显示", padding="5")
        video_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 使用Canvas来固定视频显示区域大小，防止抖动
        # 增大Canvas尺寸，并添加滚动条以防显示不全
        self.video_canvas = tk.Canvas(video_frame, width=1280, height=720, bg='black', highlightthickness=0)
        self.video_canvas.pack(fill=tk.BOTH, expand=True)  # 使用pack让Canvas填充整个区域
        
        # 在Canvas上创建图像对象
        self.canvas_image = self.video_canvas.create_text(640, 360, text="请选择视频源", 
                                                          fill="white", font=('Microsoft YaHei', 12))
        
        # 保存当前图像引用，防止被垃圾回收
        self.current_imgtk = None
        
        # 配置video_frame内部权重
        video_frame.rowconfigure(0, weight=1)
        video_frame.columnconfigure(0, weight=1)
        video_column.rowconfigure(0, weight=1)
        video_column.columnconfigure(0, weight=1)
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=0)  # 控制面板固定宽度
        main_frame.columnconfigure(1, weight=0)  # 信息面板固定宽度
        main_frame.columnconfigure(2, weight=1)  # 视频显示可扩展
        main_frame.rowconfigure(0, weight=1)

    
    def update_fire_conf(self, value):
        self.fire_conf_label.set(f"{float(value):.2f}")
    
    def update_dangerous_conf(self, value):
        self.dangerous_conf_label.set(f"{float(value):.2f}")
    
    def update_action_conf(self, value):
        self.action_conf_label.set(f"{float(value):.2f}")
    
    def update_conf_label(self):
        pass
    
    def log(self, message):
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def load_models(self):
        self.log("正在加载模型...")
        self.model_loader = ModelLoader(status_callback=self.log)
        self.detector = SafetyDetector(self.model_loader)
        self.log("模型加载完成！")
        Path(Config.OUTPUT_FOLDER).mkdir(exist_ok=True)
    
    def open_camera(self):
        """打开摄像头，支持选择"""
        # 如果之前没检测到摄像头，重新检测一次
        if len(self.available_cameras) == 0:
            self.log("重新检测摄像头...")
            self.detect_cameras()
        
        if len(self.available_cameras) == 0:
            messagebox.showerror("错误", 
                               "未检测到可用摄像头！\n\n可能的原因：\n"
                               "1. 摄像头未连接\n"
                               "2. 摄像头被其他程序占用\n"
                               "3. 没有摄像头访问权限\n\n"
                               "请检查后重试。")
            return
        
        if len(self.available_cameras) == 1:
            # 只有一个摄像头，直接使用
            self.video_source = self.available_cameras[0]
            self.log(f"使用摄像头 {self.video_source}")
            messagebox.showinfo("提示", f"已选择摄像头 {self.video_source}，点击'开始检测'开始")
        else:
            # 多个摄像头，让用户选择
            camera_window = tk.Toplevel(self.root)
            camera_window.title("选择摄像头")
            camera_window.geometry("300x250")
            
            ttk.Label(camera_window, text="请选择摄像头:", font=('Microsoft YaHei', 10)).pack(pady=10)
            
            camera_var = tk.IntVar(value=self.available_cameras[0])
            
            for cam_id in self.available_cameras:
                ttk.Radiobutton(camera_window, text=f"摄像头 {cam_id}", 
                              variable=camera_var, value=cam_id).pack(pady=5)
            
            def select_camera():
                self.video_source = camera_var.get()
                self.log(f"选择摄像头 {self.video_source}")
                messagebox.showinfo("提示", f"已选择摄像头 {self.video_source}，点击'开始检测'开始")
                camera_window.destroy()
            
            ttk.Button(camera_window, text="确定", command=select_camera).pack(pady=10)
    
    def open_video(self):
        filename = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.avi *.mov *.mkv"), ("所有文件", "*.*")]
        )
        if filename:
            self.video_source = filename
            self.log(f"选择视频: {Path(filename).name}")
            messagebox.showinfo("提示", "视频已选择，点击'开始检测'开始")
    
    def start_detection(self):
        if self.video_source is None:
            messagebox.showwarning("警告", "请先选择视频源！")
            return
        
        if self.is_playing:
            messagebox.showinfo("提示", "检测已在运行中")
            return
        
        self.log("正在打开视频源...")
        self.is_playing = True
        
        # 对于摄像头，尝试多种方式打开
        if isinstance(self.video_source, int):
            self.log(f"尝试打开摄像头 {self.video_source}...")
            
            # 方法1: DSHOW后端
            self.cap = cv2.VideoCapture(self.video_source, cv2.CAP_DSHOW)
            if not self.cap.isOpened():
                self.log("DSHOW方式失败，尝试默认方式...")
                # 方法2: 默认方式
                self.cap = cv2.VideoCapture(self.video_source)
            
            if self.cap.isOpened():
                # 验证能否读取帧
                ret, _ = self.cap.read()
                if not ret:
                    self.log("摄像头已打开但无法读取画面")
                    self.cap.release()
                    self.cap = None
                else:
                    self.log("✓ 摄像头打开成功！")
        else:
            # 视频文件
            self.log(f"正在打开视频文件...")
            self.cap = cv2.VideoCapture(self.video_source)
            if self.cap.isOpened():
                self.log("✓ 视频文件打开成功！")
        
        if not self.cap or not self.cap.isOpened():
            error_msg = "无法打开视频源！\n\n"
            if isinstance(self.video_source, int):
                error_msg += "摄像头打开失败，可能原因：\n"
                error_msg += "1. 摄像头被其他程序占用\n"
                error_msg += "2. 摄像头驱动异常\n"
                error_msg += "3. Windows隐私设置未授权\n"
                error_msg += "4. 摄像头硬件故障\n\n"
                error_msg += "建议：\n"
                error_msg += "- 关闭其他可能使用摄像头的程序\n"
                error_msg += "- 检查设备管理器中的摄像头状态\n"
                error_msg += "- 检查Windows设置 > 隐私 > 相机"
            else:
                error_msg += "视频文件打开失败，请检查：\n"
                error_msg += "1. 文件路径是否正确\n"
                error_msg += "2. 文件格式是否支持\n"
                error_msg += "3. 文件是否损坏"
            
            messagebox.showerror("错误", error_msg)
            self.is_playing = False
            return
        
        self.log("开始检测...")
        self.detector.enable_fire = self.enable_fire.get()
        self.detector.enable_dangerous = self.enable_dangerous.get()
        self.detector.enable_action = self.enable_action.get()
        
        # 启动检测线程
        self.detection_thread = threading.Thread(target=self.detection_loop, daemon=True)
        self.detection_thread.start()
    
    def pause_detection(self):
        if self.is_playing:
            self.is_playing = False
            self.log("检测已暂停")
        else:
            if self.cap and self.cap.isOpened():
                self.is_playing = True
                self.log("继续检测")
                self.detection_thread = threading.Thread(target=self.detection_loop, daemon=True)
                self.detection_thread.start()

    
    def stop_detection(self):
        self.is_playing = False
        if self.cap:
            self.cap.release()
            self.cap = None
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        self.log("检测已停止")
        # 清空Canvas并显示提示文字
        self.video_canvas.delete("video_image")
        self.video_canvas.delete(self.canvas_image)
        self.canvas_image = self.video_canvas.create_text(640, 360, text="请选择视频源", 
                                                          fill="white", font=('Microsoft YaHei', 12))
    
    def detection_loop(self):
        frame_count = 0
        start_time = time.time()
        
        while self.is_playing and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                self.log("视频结束")
                self.is_playing = False
                break
            
            frame_count += 1
            
            # 执行检测
            detections = self.detector.detect_frame(
                frame,
                self.fire_conf.get(),
                self.dangerous_conf.get(),
                self.action_conf.get()
            )
            
            # 绘制结果
            frame = self.detector.draw_detections(frame, detections)
            
            # 计算FPS
            elapsed = time.time() - start_time
            fps = frame_count / elapsed if elapsed > 0 else 0
            
            # 更新显示
            self.current_frame = frame.copy()
            self.update_display(frame, detections, fps)
            
            # 保存视频
            if self.video_writer:
                self.video_writer.write(frame)
            
            time.sleep(0.01)
    
    def update_display(self, frame, detections, fps):
        # 转换为PIL图像，按比例缩放以完整显示
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w = frame_rgb.shape[:2]
        
        # Canvas固定尺寸
        canvas_width = 1280
        canvas_height = 720
        
        # 计算缩放比例，保持宽高比 - 确保完整显示
        scale_w = canvas_width / w
        scale_h = canvas_height / h
        scale = min(scale_w, scale_h)  # 选择较小的比例
        
        new_w = int(w * scale)
        new_h = int(h * scale)
        
        # 调试信息：打印缩放信息
        if self.detector.stats['total_frames'] % 30 == 1:  # 每30帧打印一次
            self.log(f"原始尺寸: {w}x{h}, 缩放后: {new_w}x{new_h}, 比例: {scale:.2f}")
        
        # 缩放图像
        frame_resized = cv2.resize(frame_rgb, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        img = Image.fromarray(frame_resized)
        imgtk = ImageTk.PhotoImage(image=img)
        
        # 保存引用防止被垃圾回收
        self.current_imgtk = imgtk
        
        # 在Canvas中央显示图像
        x = canvas_width // 2
        y = canvas_height // 2
        
        # 删除旧图像，创建新图像
        self.video_canvas.delete("video_image")
        self.video_canvas.create_image(x, y, image=imgtk, anchor=tk.CENTER, tags="video_image")
        
        # 更新FPS
        self.fps_var.set(f"FPS: {fps:.1f}")
        
        # 更新检测数
        self.detections_var.set(f"检测数: {len(detections)}")
        
        # 更新警报状态
        has_fire = any(d['type'] == 'fire' for d in detections)
        has_dangerous = any(d['type'] == 'dangerous' for d in detections)
        has_dangerous_action = any(d.get('is_dangerous', False) for d in detections)
        
        if has_fire:
            self.alert_var.set("严重警告: 检测到火灾!")
            self.alert_label.config(foreground='red')
        elif has_dangerous or has_dangerous_action:
            self.alert_var.set("警告: 检测到危险!")
            self.alert_label.config(foreground='orange')
        elif len(detections) > 0:
            self.alert_var.set("检测中...")
            self.alert_label.config(foreground='blue')
        else:
            self.alert_var.set("安全")
            self.alert_label.config(foreground='green')
        
        # 更新检测结果列表（中文）
        self.update_detections_list(detections)
        
        # 更新统计信息
        self.update_stats(detections)


    
    def update_detections_list(self, detections):
        """更新检测结果列表（中文显示）"""
        self.detections_list.delete(1.0, tk.END)
        if len(detections) == 0:
            self.detections_list.insert(tk.END, "暂无检测结果\n")
        else:
            self.detections_list.insert(tk.END, "当前检测结果:\n")
            self.detections_list.insert(tk.END, "-" * 40 + "\n")
            for i, det in enumerate(detections, 1):
                class_cn = det['class_cn']
                conf = det['confidence'] * 100
                det_type = det['type']
                
                # 类型标识
                if det_type == 'fire':
                    type_icon = "[火灾]"
                elif det_type == 'dangerous':
                    type_icon = "[危险物品]"
                else:
                    type_icon = "[动作]"
                
                result_text = f"{i}. {type_icon} {class_cn} - 置信度: {conf:.1f}%"
                
                # 对于动作识别，如果置信度较低，添加警告
                if det_type == 'action' and conf < 70:
                    result_text += " ⚠️可能不准确"
                
                result_text += "\n"
                self.detections_list.insert(tk.END, result_text)
            
            # 添加提示信息
            action_detections = [d for d in detections if d['type'] == 'action']
            if action_detections:
                self.detections_list.insert(tk.END, "\n提示: 动作识别结果仅供参考\n")
                self.detections_list.insert(tk.END, "可通过调节阈值来过滤低置信度结果\n")
    
    def update_stats(self, detections):
        fire_count = sum(1 for d in detections if d['type'] == 'fire')
        dangerous_count = sum(1 for d in detections if d['type'] == 'dangerous')
        action_count = sum(1 for d in detections if d['type'] == 'action')
        
        stats_text = f"""
当前帧检测:
  火灾/烟雾: {fire_count:3d}
  危险物品:  {dangerous_count:3d}
  人体动作:  {action_count:3d}

累计统计:
  总帧数:    {self.detector.stats['total_frames']:5d}
  火灾:      {self.detector.stats['fire']:5d}
  烟雾:      {self.detector.stats['smoke']:5d}
  危险物品:  {self.detector.stats['dangerous']:5d}
  动作:      {self.detector.stats['action']:5d}
  危险动作:  {self.detector.stats['dangerous_action']:5d}
        """
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats_text)
    
    def save_frame(self):
        if self.current_frame is not None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{Config.OUTPUT_FOLDER}/frame_{timestamp}.jpg"
            cv2.imwrite(filename, self.current_frame)
            self.log(f"已保存帧: {filename}")
            messagebox.showinfo("成功", f"帧已保存:\n{filename}")
        else:
            messagebox.showwarning("警告", "没有可保存的帧")
    
    def toggle_recording(self):
        if self.video_writer is None:
            if self.cap and self.cap.isOpened():
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{Config.OUTPUT_FOLDER}/video_{timestamp}.mp4"
                
                fps = int(self.cap.get(cv2.CAP_PROP_FPS)) or 30
                width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                self.video_writer = cv2.VideoWriter(filename, fourcc, fps, (width, height))
                
                self.log(f"开始录制: {filename}")
                messagebox.showinfo("录制", "开始录制视频")
            else:
                messagebox.showwarning("警告", "请先开始检测")
        else:
            self.video_writer.release()
            self.video_writer = None
            self.log("录制已停止")
            messagebox.showinfo("录制", "视频已保存")

# ==================== 主程序 ====================
def main():
    root = tk.Tk()
    app = VideoDetectionGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()
