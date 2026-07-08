# 算法架构说明

## 模块总览

```text
algo/
├── pipeline.py              # 推理管道：姿态 → 平滑 → 角度 → 识别 → 计数 → 评分
├── config.py                # 全局配置：设备、窗口大小、平滑参数
├── types.py                 # 核心类型：DetectionResult, PipelineResult 等
├── pose/                    # 姿态估计
│   ├── base.py              # 抽象基类 PoseEstimator
│   ├── registry.py          # 工厂函数 create_pose_estimator()
│   ├── yolo11.py            # YOLO11s/m-Pose 实现
│   └── vitpose.py           # ViTPose-Base 实现
├── recognition/             # 动作识别
│   ├── base.py              # 抽象基类 ActionRecognizer
│   ├── classifier.py        # 规则分类器（Phase 1）
│   └── sliding_window.py    # 滑动窗口缓冲
├── scoring/                 # 评分与计数
│   ├── angles.py            # 关节角度计算
│   ├── counter.py           # 动作计数（相位检测）
│   ├── quality.py           # 质量评分（三维度）
│   └── smoothing.py         # 卡尔曼滤波平滑
├── utils/                   # 工具函数
│   ├── keypoint_schema.py   # COCO 17 关键点定义
│   ├── image_ops.py         # 图像预处理
│   └── device.py            # GPU/CPU/MPS 检测
└── templates/               # 动作模板
    ├── loader.py            # JSON 模板加载
    └── *.json               # 15+ 动作定义
```

## 推理管道

`InferencePipeline` 是核心编排类，每帧处理流程：

```text
1. 姿态估计 → 检测人体，输出 17 个关键点 (x, y, confidence)
2. 卡尔曼滤波 → 平滑关键点，消除时序抖动
3. 关节角度 → 计算膝/肘/髋关节角度 + 躯干倾斜角
4. 动作识别 → 规则分类器判断当前动作类型
5. 滑动窗口 → 累积关键点序列
6. 动作计数 → 基于角度相位的计数逻辑
7. 质量评分 → 角度达标度 + 肢体对齐 + 运动幅度
```

`process_frame()` 返回 `PipelineResult`，包含所有中间结果。

## 姿态估计

### 统一接口

所有姿态估计模型继承自 `PoseEstimator`：

```python
class PoseEstimator(ABC):
    @abstractmethod
    def predict(self, image: np.ndarray) -> DetectionResult: ...

    @abstractmethod
    def release(self) -> None: ...
```

通过工厂函数创建：

```python
from algo.pose.registry import create_pose_estimator

estimator = create_pose_estimator("yolo11s", config=cfg)
```

### 支持模型

| 名称 | 类 | 依赖 | 说明 |
|------|-----|------|------|
| `yolo11s` | UltralyticsPoseEstimator | ultralytics | 实时默认，轻量 |
| `yolo11m` | UltralyticsPoseEstimator | ultralytics | 高精度，稍重 |
| `vitpose` | ViTPoseEstimator | transformers | 离线最高精度 |

### 输出格式

```python
DetectionResult(
    keypoints=np.array((17, 3), dtype=np.float32),  # x, y, confidence
    bbox=(x1, y1, x2, y2),
    detection_confidence=0.95,
    person_count=1,
)
```

无人检测时返回 `person_count=0`、全零关键点，不会抛出异常。

## 动作识别

### Phase 1：规则分类器

`RuleBasedClassifier` 基于关节角度统计特征做规则匹配：

```python
classifier = RuleBasedClassifier(history_size=30)
classifier.update(joint_angles)  # 每帧调用
action, confidence = classifier.classify()
```

识别逻辑：

- 检测关节角度变化范围（如膝角 > 60 度摆动 = 深蹲）
- 检测角度方差（低方差 = 静止/平板支撑）
- 检测特定角度组合（如肘角最大 > 160 度 = 推举）

当前可识别：squat, pushup, plank, deadlift, overhead_press, rest

### Phase 2：ST-GCN（规划中）

将替换规则分类器，基于骨架序列的图卷积网络，输入 32 帧 COCO 17 关键点序列。

## 计数逻辑

基于相位检测（非峰值检测）：

```python
counter = ExerciseCounter()
result = counter.update("squat", joint_angles, frame_index)
```

每个动作定义上下阈值：

- 角度 < min_angle 进入 "down" 相位
- 角度 > max_angle 且前一相位为 "down" 时计数 +1

## 质量评分

三维度加权评分（0-100）：

```python
scorer = QualityScorer()
score = scorer.score(action_name, joint_angles, keypoints)
```

```text
total_score = angle_score * 0.4
            + alignment_score * 0.3
            + amplitude_score * 0.3
```

| 维度 | 权重 | 说明 |
|------|------|------|
| angle | 0.4 | 关节角度是否达到目标范围 |
| alignment | 0.3 | 躯干姿态 + 左右对称性 |
| amplitude | 0.3 | 运动幅度是否充分 |

## 卡尔曼滤波

`KeypointSmoother` 为每个关键点的 x/y 坐标维护独立的 1D 卡尔曼滤波器（34 个滤波器）。

```python
smoother = KeypointSmoother(config)
smoothed = smoother.smooth(keypoints)  # (17, 3) → (17, 3)
```

低置信度关键点（confidence < 0.3）会跳过滤波器更新，保持前一帧估计值。

## 动作模板

JSON 文件定义每个动作的参数：

```json
{
  "action_name": "squat",
  "display_name": "深蹲",
  "counting": { "key": "left_knee", "min_angle": 60.0, "max_angle": 160.0 },
  "quality_ranges": { "knee": [85.0, 120.0], "hip": [80.0, 110.0] },
  "score_weights": { "angle": 0.4, "alignment": 0.3, "amplitude": 0.3 },
  "calorie_per_min": 8.0
}
```

通过 `algo/templates/loader.py` 加载。

## 配置

`AlgoConfig` 数据类管理所有参数：

```python
# 实时模式（默认）
config = AlgoConfig.realtime()

# 离线高精度模式
config = AlgoConfig.offline_high_precision()
```

关键配置项：`device`、`pose_model`、`window_size`、`smoothing_method`、`use_fp16`。
