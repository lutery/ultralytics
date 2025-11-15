# Copilot 指南

## 快速掌握
1. Ultralytics 是统一的 YOLO 框架，CLI 入口在 `ultralytics/cfg:entrypoint`（`pyproject.toml` 的 `yolo` 脚本）。
2. 绝大多数任务都通过 `YOLO` 类（`ultralytics/models/yolo/model.py`）或 CLI 命令 `yolo TASK MODE args` 驱动，注意 TASK 可省略但 MODE 必填。
3. 任何新特性都要继承 `ultralytics/engine/model.py` 中的基类能力（train/val/predict/export/track），并复用对应的 Trainer/Validator/Predictor。

## 架构骨架
4. `ultralytics/models/yolo/{detect,segment,classify,pose,obb}/` 存放任务专属模型封装，文件名映射任务：如 `*-seg.pt` 自动切到 segmentation。
5. `ultralytics/nn/` 下的 `tasks.py` 和 `modules/` 负责骨干、头部与导出后端，新增层时同步在这里注册并更新导出逻辑。
6. `ultralytics/engine/` 包含 `trainer.py`、`predictor.py`、`validator.py`、`exporter.py`，任何流程修改需同时考虑回调与多设备支持。
7. `ultralytics/utils/` 提供日志、环境检测、asset 常量（`ASSETS`、`WEIGHTS_DIR`），扩展功能时尽量用现有工具函数，否则需要在 utils 中集中封装。
8. 解决方案层（`ultralytics/solutions/`）包装了常见业务（count、speed、queue 等），CLI 入口统一为 `yolo solutions <name>`，保持配置键与模板同步。

## 配置与数据
9. 默认配置位于 `ultralytics/cfg/default.yaml`，CLI/Python 形参都通过 `ultralytics/cfg/__init__.py` 解析；新增字段时必须在此声明默认值。
10. 数据集 YAML 放在 `ultralytics/cfg/datasets/`（以及 `ultralytics/data` 内的数据增强），测试和示例统一用 `coco8*.yaml` 等迷你配置。
11. 任何需要下载的模型或素材先检查 `ultralytics/assets` 与 release URL，遵循自动缓存逻辑，避免硬编码本地路径。

## 常用工作流
12. 安装：`pip install -e .`（或 `pip install -e ".[dev]"`）；Windows 禁用 PyTorch 2.4.0（见 CLAUDE.md）。
13. 快速回归：`yolo train data=coco8.yaml model=yolo11n.pt imgsz=32 epochs=1`；推理与导出分别用 `yolo predict`、`yolo export format=torchscript`。
14. 统一测试命令是 `pytest`，其中 CLI 覆盖用例在 `tests/test_cli.py`（含多任务参数化），慢测加 `--slow` 或依赖 CUDA（markers`slow`、`pytest.skipif`）。
15. 代码风格：先 `ruff check .` 再 `ruff format .`，必要时用 `yapf`（配置见 `pyproject.toml`）；保持 120 列宽。
16. 文档构建通过 `python docs/build_docs.py` 生成站点（脚本会调用 MkDocs），站内内容放在 `docs/en/**`，翻译文件保持同步。
17. Docker/部署在 `docker/` 目录有多种镜像模板（CPU、Jetson、Export 等），编辑时同步 README 与 `Dockerfile-*` 参数说明。

## 贡献约定
18. 所有 Python 文件保留头部版权行 “Ultralytics 🚀 AGPL-3.0 License…”，新增脚本也要遵循。
19. 复用 `ultralytics.utils.LOGGER` 与 `checks` 工具打印信息/探测环境，直接 `logging.getLogger` 会破坏统一日志格式。
20. 任何新任务或模型需要在 `__init__.py`、`nn/tasks.py`、`cfg/__init__.py` 三处保持注册一致，否则 CLI 无法自动识别。
21. CLI 流程大量依赖参数化测试（`tests/test_cli.py`），新增命令时记得补充最小化数据集（通常用 `imgsz=32`、`epochs=1`）以缩短 CI。
22. 若编辑多语言示例或跨平台脚本，优先放进 `examples/` 对应子目录，并在 README 中写明依赖（很多示例有独立 requirements.txt）。
