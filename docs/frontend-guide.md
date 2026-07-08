# 前端开发指南

## 项目结构

```text
frontend/
├── package.json
├── vite.config.ts
├── tsconfig.json
└── src/
    ├── main.tsx                  # 入口：React 渲染
    ├── App.tsx                   # 路由定义
    ├── api/index.ts              # Axios HTTP 客户端
    ├── types/index.ts            # TypeScript 接口定义
    ├── hooks/
    │   ├── useCamera.ts          # 摄像头采集
    │   └── useInference.ts       # WebSocket 推理连接（自动重连）
    ├── components/
    │   ├── SkeletonOverlay.tsx   # Canvas 骨骼关键点叠加渲染
    │   └── ScorePanel.tsx        # 实时评分面板
    └── pages/
        ├── RealtimeTraining.tsx  # 实时训练页面
        ├── OfflineAnalysis.tsx   # 离线分析页面
        └── Statistics.tsx        # 数据统计页面
```

## 数据流

```text
摄像头 → useCamera.captureFrame() → base64 JPEG
                                    ↓
                            WebSocket send
                                    ↓
                       后端 InferenceService 推理
                                    ↓
              useInference.onmessage → InferenceResult
                                    ↓
        SkeletonOverlay（骨骼叠加）+ ScorePanel（评分展示）
```

## WebSocket 通信

`useInference` hook 管理连接生命周期：

```typescript
const { connected, result, error, connect, disconnect, sendFrame, sendReset } =
  useInference();

// 连接
connect();

// 发送帧（base64 字符串）
sendFrame(base64Data);

// 断开
disconnect();
```

特性：

- 自动重连（断线 2 秒后重试）
- 心跳协议（ping/pong）
- 清理函数自动关闭

## 前端类型

关键接口在 `frontend/src/types/index.ts`：

```typescript
interface InferenceResult {
  frame_index: number;
  timestamp: number;
  keypoints: KeypointArray | null; // [x, y, conf][] 格式
  action: string;
  confidence: number;
  count: number;
  quality_score: number | null;
  error_tags: string[];
}

type KeypointArray = [number, number, number][]; // 17 个关键点
```

## 骨架渲染

`SkeletonOverlay` 使用 Canvas 2D 在视频上方叠加绘制 COCO 17 个关键点和骨骼连线。

关键点格式为 `[x, y, confidence]` 数组，坐标已归一化到 `[0, 1]` 范围。

## 开发命令

```bash
cd frontend
npm install        # 安装依赖
npm run dev        # 开发服务器（默认 5173 端口）
npm run build      # 生产构建
npx tsc --noEmit   # 类型检查
```

## API 调用

`api/index.ts` 封装了 Axios 请求：

```typescript
import { fetchTemplates, fetchRecords } from "./api";

const templates = await fetchTemplates();
const records = await fetchRecords(page, pageSize);
```

所有请求自动走代理到后端 8000 端口。

## 关键设计决策

- 无状态管理库（React 原生 Context + useState 足够）
- WebSocket 连接由 hook 管理，自动处理重连和清理
- Canvas 骨骼叠加与视频分离，便于独立优化
- 所有 API 类型与后端 Pydantic schemas 保持一致
