# 后端开发指南

## 项目结构

```text
backend/
├── main.py              # FastAPI 应用入口、lifespan、路由注册
├── config.py            # 配置：端口、数据库路径、CORS
├── database.py          # SQLAlchemy 引擎、会话工厂、init_db
├── models/              # ORM 模型
│   ├── user.py
│   ├── training_record.py
│   ├── action_detail.py
│   ├── action_template.py
│   └── system_config.py
├── schemas/             # Pydantic 请求/响应模型
│   ├── user.py
│   ├── training.py
│   └── inference.py
├── routers/             # API 路由
│   ├── users.py         # GET/POST /api/users
│   ├── templates.py     # GET /api/templates
│   └── records.py       # GET /api/records（分页）
├── services/            # 业务服务
│   ├── inference_service.py   # 算法管道封装
│   └── video_stream.py        # WebSocket 帧处理
└── alembic/             # 数据库迁移
    └── env.py
```

## API 端点

### REST

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| GET | `/api/users` | 用户列表 |
| POST | `/api/users` | 创建用户 |
| GET | `/api/users/{user_id}` | 用户详情 |
| GET | `/api/templates` | 动作模板列表 |
| GET | `/api/templates/{action_name}` | 单个模板详情 |
| GET | `/api/records` | 训练记录列表（分页） |
| GET | `/api/records/{record_id}` | 训练记录详情（含明细） |

### WebSocket

| 路径 | 说明 |
|------|------|
| `/ws/inference` | 实时帧推理 |

客户端发送 base64 编码的 JPEG 帧，服务端返回 JSON：

```json
{
  "frame_index": 42,
  "timestamp": 1.4,
  "keypoints": [[x, y, conf], ...],
  "action": "squat",
  "confidence": 0.85,
  "count": 5,
  "quality_score": 78.5,
  "error_tags": ["knee_too_large"]
}
```

特殊命令：

- 发送 `"reset"` 重置计数
- 发送 `"ping"` 返回 `{"status": "pong"}`

## 数据库

### 表结构

5 张表：`user`、`training_record`、`action_detail`、`action_template`、`system_config`。

### 迁移

```bash
# 生成迁移
uv run alembic revision --autogenerate -m "description"

# 应用迁移
uv run alembic upgrade head
```

## 新增路由

在 `backend/routers/` 下新建文件：

```python
from fastapi import APIRouter, Depends, Session
from backend.database import get_db

router = APIRouter(prefix="/api/resource", tags=["resource"])


@router.get("")
def list_resource(db: Session = Depends(get_db)):
    return {"items": []}
```

然后在 `backend/main.py` 中注册：

```python
from backend.routers import resource

app.include_router(resource.router)
```

## 关键设计决策

- `algo/` 不导入任何 `backend/` 模块。后端通过 `InferenceService` 调用算法管道。
- SQLite 启用 `PRAGMA foreign_keys=ON`、`check_same_thread=False`。
- `InferenceService` 全局唯一实例，在应用 lifespan 中初始化/释放。
- `error_tags` 数据库存逗号分隔字符串，Pydantic schema 通过 `field_validator` 转为 `list[str]`。
