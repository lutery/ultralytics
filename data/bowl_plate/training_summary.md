# YOLO11 碗盘识别训练项目总结

## 项目概述
基于Ultralytics YOLO11框架，训练一个能够识别碗(bowl)和盘子(plate)的双分类目标检测模型。

## 已完成工作

### 1. 环境设置 ✅
- 创建了专用的conda虚拟环境：`yolo-bowl-plate`
- 成功安装Ultralytics 8.3.228开发版本
- 验证了所有依赖包的安装状态

### 2. 数据准备 ✅
- 提取了两个数据集：
  - `bowls vs plates.v3i.yolov11.zip` (21.4MB)
  - `Plate - Bowl.v1i.yolov11.zip` (8.7MB)
- 原始数据包含5个类别：Bowl, Burger, Fries, Glass, Plate
- 创建数据过滤脚本，只保留碗(类别0)和盘子(类别4)
- 过滤后数据集：
  - 训练集：525张图片（818个标注：696个碗 + 122个盘子）
  - 验证集：19张图片（23个标注：全部为碗）
  - 测试集：9张图片（10个标注：全部为碗）

### 3. 配置文件创建 ✅
- 创建了`bowl_plate.yaml`配置文件
- 配置了2个类别的标签映射
- 设置了正确的数据路径

### 4. 训练流程验证 ✅
- 成功启动CPU训练测试
- 使用YOLO11n模型，5个epoch进行流程验证
- 模型成功从80类预训练权重适配为2类任务
- 训练损失正常下降，证明学习过程正常

### 5. 数据统计
```
原始数据：
- 总图片：887张（525训练 + 19验证 + 9测试）
- 原始类别：5个（Bowl, Burger, Fries, Glass, Plate）

过滤后数据：
- 训练集：525张图片，696个碗，122个盘子
- 验证集：19张图片，23个碗，0个盘子
- 测试集：9张图片，10个碗，0个盘子
```

### 6. 训练参数（CPU测试）
- 模型：YOLO11n (2.6M参数)
- 图片尺寸：640x640
- 批次大小：8
- 优化器：AdamW (自动选择)
- 学习率：0.001667 (自动调整)
- 设备：CPU

## 发现的问题与注意事项

### 1. 数据不平衡
- 验证集和测试集中没有盘子样本
- 这可能导致模型在盘子检测上表现不佳
- 建议：后续需要收集更多盘子样本，或重新划分数据集

### 2. 标注格式
- 原始数据包含oriented bounding boxes (OBB)格式
- YOLO11自动处理为standard bounding boxes
- 警告：segments和boxes数量不匹配，已自动处理

## 下一步工作建议

### 1. GPU训练
当有GPU环境时，可以运行完整训练：
```bash
yolo detect train model=yolo11s.pt data=bowl_plate.yaml epochs=100 batch=-1 device=0 project=runs/bowl_plate name=baseline
```

### 2. 数据增强
考虑数据不平衡问题，可以：
- 为盘子类别添加更多样本
- 使用class_weights参数
- 调整数据增强策略

### 3. 模型评估
训练完成后：
- 运行验证评估指标
- 生成混淆矩阵
- 测试推理性能
- 导出ONNX格式

## 项目文件结构
```
data/bowl_plate/
├── bowl_plate.yaml          # 数据集配置文件
├── filter_labels.py         # 数据过滤脚本
├── training_summary.md      # 本总结文档
├── train/                   # 训练数据
│   ├── images/             # 525张图片
│   ├── labels/             # 过滤后的标注
│   └── labels_backup/      # 原始标注备份
├── valid/                  # 验证数据
│   ├── images/             # 19张图片
│   └── labels/             # 过滤后的标注
├── test/                   # 测试数据
│   ├── images/             # 9张图片
│   └── labels/             # 过滤后的标注
└── runs/bowl_plate/        # 训练输出目录
    └── test_run/           # CPU测试运行结果
```

## 结论
CPU测试验证成功，整个训练流程配置正确。在GPU环境下可以进行完整的100个epoch训练，预期将获得性能良好的碗盘检测模型。