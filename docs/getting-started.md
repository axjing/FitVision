# 快速开始

从零开始搭建 FitVision 开发环境并运行项目。

## 环境要求

| 组件 | 最低版本 | 推荐版本 |
|------|----------|----------|
| Python | 3.10 | 3.10+ |
| Node.js | 18 | 20+ |
| uv | 0.4+ | 最新 |
| npm | 9 | 10+ |

GPU 加速需要 NVIDIA GPU + CUDA 12.x（可选，CPU 也可运行）。

## 后端启动

### 1. 创建虚拟环境并安装依赖

```bash
# 在项目根目录执行
uv venv --python 3.10

# Windows 激活
.venv\Scripts\activate

# Unix/macOS 激活
source .venv/bin/activate

# 安装全部依赖
uv sync
```

### 2. 安装姿态估计模型（可选）

YOLO11 模型会在首次推理时自动下载。如需提前安装：

```bash
uv pip install ultralytics
```

### 3. 启动 FastAPI 服务

```bash
uv run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

启动成功后访问：

- 健康检查：http://localhost:8000/api/health
- API 文档：http://localhost:8000/docs

## 前端启动

```bash
cd frontend
npm install
npm run dev
```

启动后访问 http://localhost:5173。

前端开发服务器会自动将 API 请求代理到后端 8000 端口。

## 运行测试

```bash
# 全部 Python 测试
uv run pytest tests/ -v

# 前端类型检查
cd frontend
npx tsc --noEmit
```

## 常见问题

### torch 未安装

确保在虚拟环境中执行 `uv sync`，不要在系统 Python 中安装。

### 端口占用

后端默认 8000，前端默认 5173。可通过参数修改：

```bash
# 后端换端口
uv run uvicorn backend.main:app --port 8080
```

### 摄像头无法访问

- Windows: 确保浏览器有摄像头权限
- Linux: 确保用户有 `/dev/video0` 访问权限
- 需要 HTTPS 或 localhost 才能调用 `getUserMedia`
