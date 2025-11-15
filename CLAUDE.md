# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Ultralytics is a state-of-the-art YOLO (You Only Look Once) computer vision framework supporting object detection, segmentation, classification, pose estimation, oriented bounding boxes, and tracking. The codebase follows a unified architecture where all tasks share a common interface.

## Common Development Commands

### Installation & Setup
```bash
# Standard installation
pip install ultralytics

# Development mode (recommended for contributing)
pip install -e .

# Install with development dependencies
pip install -e ".[dev]"
```

### Core Usage Commands
```bash
# Training
yolo train data=coco8.yaml model=yolo11n.pt epochs=100

# Prediction/Inference
yolo predict model=yolo11n.pt source=image.jpg

# Validation
yolo val model=yolo11n.pt data=coco8.yaml

# Export models to different formats
yolo export model=yolo11n.pt format=onnx
```

### Development & Testing
```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=ultralytics

# Code formatting (uses Ruff + YAPF)
ruff check .
ruff format .

# Run slow tests only when needed
pytest --slow
```

## High-Level Architecture

### Unified Model Interface
The framework uses an elegant unified interface where all models inherit from a base `Model` class:

- **`ultralytics/models/yolo/model.py`**: Main `YOLO` class that automatically detects task type from model filenames
- **`ultralytics/engine/model.py`**: Base `Model` class with core methods (`train()`, `val()`, `predict()`, `export()`, `track()`)
- Task-specific models are in `ultralytics/models/yolo/{detect,segment,classify,pose,obb}/`

### Core Package Structure
```
ultralytics/
├── cfg/           # Configuration management & CLI entrypoint
├── models/        # Model implementations (YOLO, SAM, RTDETR, FastSAM, NAS)
├── nn/            # Neural network modules, tasks, and backends
├── engine/        # Core training/prediction/export engines
├── data/          # Data loading, augmentation, and processing
├── utils/         # Utilities, callbacks, metrics, plotting
├── hub/           # Ultralytics HUB integration
├── solutions/     # High-level application solutions
└── trackers/      # Object tracking implementations
```

### Key Architecture Patterns

1. **Task-Driven Architecture**: Models automatically detect their task from filenames (e.g., `yolo11n-seg.pt` → segmentation)

2. **Configuration System**: All operations driven by YAML configs with type-safe overrides in `ultralytics/cfg/`

3. **Export System**: Extensible multi-format export in `ultralytics/engine/exporter.py` supporting ONNX, TensorRT, CoreML, TFLite, etc.

4. **Callback Architecture**: Pluggable callbacks for experiment tracking (W&B, TensorBoard, MLflow, etc.)

### Neural Network Components
- **`ultralytics/nn/tasks.py`**: Model loading and task-specific model creation
- **`ultralytics/nn/modules/`**: Reusable network components (backbones, heads, layers)
- **`ultralytics/nn/autobackend.py`**: Multi-framework model loading (PyTorch, ONNX, TensorRT)

### Configuration System
- **Primary config**: `ultralytics/cfg/default.yaml` - master configuration template
- **CLI entrypoint**: `ultralytics/cfg/__init__.py` - handles command-line argument parsing
- **Task/Mode Matrix**: Automatic configuration mapping based on task and mode

### Engine Components (`ultralytics/engine/`)
- **`trainer.py`**: Base training logic with task-specific trainers
- **`predictor.py`**: Inference pipeline with batch processing
- **`validator.py`**: Model validation and comprehensive metrics
- **`exporter.py`**: Model conversion to various deployment formats
- **`results.py`**: Unified results representation across all tasks

### Solutions Layer (`ultralytics/solutions/`)
High-level application solutions for common use cases:
- **Object counting**: Region-based counting with visualization
- **Heatmaps**: Activity density visualization
- **Speed estimation**: Object velocity calculation
- **Queue management**: Line monitoring and management

## Development Guidelines

### Task Detection Logic
The framework automatically determines task type from model filenames:
- `yolo11n.pt` → detection
- `yolo11n-seg.pt` → segmentation
- `yolo11n-cls.pt` → classification
- `yolo11n-pose.pt` → pose estimation
- `yolo11n-obb.pt` → oriented bounding boxes

### Model Development
When adding new models or modifying existing ones:
1. Inherit from base `Model` class in `ultralytics/engine/model.py`
2. Follow the task-specific directory structure in `ultralytics/models/yolo/`
3. Update configuration mappings in `ultralytics/cfg/`
4. Add comprehensive tests in the `tests/` directory

### Configuration Management
- All configs should extend the default YAML structure
- Use type hints and validation for new configuration options
- Maintain backward compatibility when modifying existing configs

### Testing Strategy
- Unit tests cover individual components
- Integration tests cover full training/validation/prediction workflows
- Use pytest markers: `@pytest.mark.slow` for computationally intensive tests
- Test both CLI and Python API interfaces

## Key Dependencies (from pyproject.toml)

### Core Dependencies
- `torch>=1.8.0` and `torchvision>=0.9.0` - Deep learning framework
- `opencv-python>=4.6.0` - Computer vision operations
- `numpy>=1.23.0` - Numerical computing
- `matplotlib>=3.3.0` - Plotting and visualization

### Development Dependencies
- `pytest` - Testing framework
- `mkdocs>=1.6.0` - Documentation generation
- `ruff` - Linting and formatting
- `yapf` - Code formatting

### Optional Dependencies
- `export` group: ONNX, CoreML, OpenVINO, TensorFlow for model export
- `logging` group: W&B, TensorBoard, MLflow for experiment tracking
- `solutions` group: Streamlit, Flask for deployment solutions

## Important Notes

- **Windows Compatibility**: PyTorch 2.4.0 is excluded on Windows due to CPU errors
- **macOS Limitations**: Some export formats have version restrictions on macOS
- **Model Downloads**: Models are automatically downloaded from Ultralytics releases on first use
- **License**: AGPL-3.0 with commercial licensing options available