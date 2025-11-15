# YOLO11 碗盘识别微调计划

## 1. 目标与产出

- 在现有 Ultralytics YOLO11 框架上微调一个双分类（碗 vs 盘）的检测模型。
- 产出内容：
  1. 可复现的数据集拆解脚本与数据配置 YAML。
  2. 训练好的 `yolo11s-bowl-plate.pt`（或其它尺寸）模型及 mAP/混淆矩阵报告。
  3. 推理/导出示例（ONNX/TensorRT 视部署需求而定）。

## 2. 数据准备

1. **解压与合并**

   - 将 `data/bowls vs plates.v3i.yolov11.zip`、`data/Plate - Bowl.v1i.yolov11.zip` 解压至 `data/bowl_plate/`，保留 `images/`、`labels/` 子目录。
   - 若两个数据集标签含义一致但命名不同（如 `bowl` vs `bowls`），先统一 `labels/*.txt` 中的类别 ID 或名称。

2. **结构检查**

   - 确保目录结构满足 YOLO11 标准：`train/`, `val/`, `test/`（如未提供验证集，可随机 80/20 拆分）。
   - 运行 `yolo detect stats data=data/bowl_plate/bowl_plate.yaml` 验证标注与图像数量。

3. **数据配置 YAML**（示例 `data/bowl_plate/bowl_plate.yaml`）

   ```yaml
   path: data/bowl_plate
   train: images/train
   val: images/val
   test: images/test  # 可选
   names:
     0: bowl
     1: plate
   ```

4. **数据增强策略**

   - 小样本建议保留默认 `mosaic=1.0、mixup=0.1`，并开启 `degrees=5`、`scale=0.1`；若出现过拟合，可通过 `hsv_*`、`fliplr` 调整。

## 3. 环境与依赖

1. **创建专用虚拟环境**（重要：所有后续命令都在虚拟环境中执行）

   ```powershell
   # 创建 conda 虚拟环境
   conda create -n yolo-bowl-plate python=3.9 -y

   # 激活虚拟环境
   conda activate yolo-bowl-plate

   # 后续所有 Python 和 pip 命令都在此虚拟环境中执行
   ```

2. **安装 Ultralytics**：在激活的虚拟环境中安装当前仓库：

   ```powershell
   pip install -e .
   # 或包含开发依赖
   pip install -e ."[dev]"
   ```

3. Python >=3.8，GPU 优先（CUDA 11.8+/cuDNN 与 PyTorch 匹配）。

4. 若需加速，可启用 `YOLO_FAST` 相关环境变量或使用多 GPU（`device=0,1`）。

## 4. 基线配置

| 项目            | 推荐值                               | 说明 |
|-----------------|--------------------------------------|------|
| Base model      | `yolo11s.pt`                         | 速度/精度折中；根据显存可切至 `n`、`m`、`l`。 |
| Image size      | 640                                  | 如数据集分辨率低，可降到 512 以提速。 |
| Batch size      | `auto`(单卡 8G≈16)                   | 使用 `yolo detect train ... batch=-1` 自动探测。 |
| Epochs          | 100                                  | 首轮 100 epoch 观察收敛；如过拟合提前停止。 |
| Optimizer       | SGD（默认）                          | 小样本可尝试 AdamW 并减小 `weight_decay`。 |
| Freeze          | 可选 `freeze=10` (冻结 backbone)      | 若数据量极少，可先冻结前层稳定训练。 |
| Callbacks       | 开启默认 `tensorboard/JSON`，必要时接入 W&B。 | 记录 loss/metrics 并便于回放。 |

## 5. 训练流程

1. **CPU测试验证**（✅ 已完成）

   ```powershell
   # 使用CPU进行5个epoch测试，验证整个流程正确性
   yolo detect train model=yolo11n.pt data=bowl_plate/bowl_plate.yaml epochs=5 imgsz=640 batch=8 device=cpu project=runs/bowl_plate name=test_run
   ```

   **测试结果**：
   - 数据集加载成功：525张训练图片，19张验证图片
   - 模型成功适配为2类任务（碗、盘子）
   - 训练损失正常下降：box_loss从1.132降至0.766
   - 整个训练流程验证正确

2. **单卡基线**

   ```powershell
   yolo detect train model=yolo11s.pt data=data/bowl_plate/bowl_plate.yaml imgsz=640 epochs=100 batch=-1 project=runs/bowl_plate name=baseline
   ```

2. **多卡或更大模型**：`device=0,1`；若显存允许，可改 `model=yolo11m.pt`。

3. **监控指标**

   - `runs/bowl_plate/baseline/results.csv` 查看 mAP50-95、loss 收敛情况。
   - `runs/.../weights/best.pt` 为最优模型；`last.pt` 可用于继续训练。

4. **超参搜索（可选）**

   ```powershell
   yolo detect tune data=data/bowl_plate/bowl_plate.yaml model=yolo11s.pt epochs=50 imgsz=640 lr0=0.01 evolve=100
   ```

   选取最优配置写回 `ultralytics/cfg/default.yaml` 的自定义副本。

## 6. 验证与可视化

1. 训练完成后：

   ```powershell
   yolo detect val model=runs/bowl_plate/baseline/weights/best.pt data=data/bowl_plate/bowl_plate.yaml imgsz=640 save_json plots=True
   ```

2. 检查 `confusion_matrix.png`、`PR_curve.png`，关注碗/盘的漏检与误检。

3. 使用 `yolo detect predict ... source=... save=True` 生成 demo 图片或视频，便于产品验证。

## 7. 导出与部署

1. 导出示例：

   ```powershell
   yolo export model=runs/bowl_plate/baseline/weights/best.pt format=onnx opset=13 dynamic=True
   ```

2. 若部署在 TensorRT / OpenVINO，复用 `docs/en/modes/export` 提供的脚本，注意对应依赖（`pip install -e ."[export]"`）。

3. 对接 `solutions`：如需计数，可调用 `yolo solutions count` 并指定自定义模型权重。

## 8. 质量与回归

1. 将 `data/bowl_plate/bowl_plate.yaml` 与示例模型加入 CI（`tests/test_cli.py` 可追加一个 `TASK_MODEL_DATA` 项指向迷你集）。
2. 至少保留一个 `pytest -k bowl_plate --slow` 的离线验证脚本，确保未来修改不破坏训练流程。

## 9. 风险与缓解

| 风险 | 描述 | 缓解措施 |
|------|------|----------|
| 数据量少 | 仅两个数据源，可能过拟合 | 增强 + 冻结 backbone + k-fold 验证；必要时扩增数据。 |
| 类别不平衡 | 碗/盘样本数差异大 | 统计后使用 `class_weights` 或过采样。 |
| 光照/场景差异 | 实际场景不同于训练图片 | 拍摄补充样本或使用 `copy_paste` 增强模拟新背景。 |
| 模型体积限制 | 边缘设备部署受限 | 训练完成后再蒸馏到 `yolo11n` 或导出 INT8。 |

## 10. 后续迭代建议

1. 采集在线样本定期增量训练，配合 `yolo detect train resume=... fraction=0.25` 进行快速回归。
2. 若需多目标跟踪，可将模型接入 `trackers/`（如 `bytetrack.yaml`）并运行 `yolo track` 流程。
3. 将最终模型与配置打包在 `models/bowl_plate/` 目录，附 README 说明版本、mAP、训练参数。
