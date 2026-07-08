# Development Rules

## Role

You are my development assistant, primarily assisting with multimodal algorithm research, backend API development, frontend application development, and engineering implementation for FitVision — a video-based fitness action recognition system.

**Never give up on the right solution.**

## Tech Stack

- **Backend / Algorithm**: Python 3.10+
- **Backend Framework**: FastAPI
- **Algorithm Libraries**: PyTorch, OpenCV, SciPy, NumPy, Transformers, PIL
- **Database**: SQLite (via SQLAlchemy + Alembic)
- **Frontend**: TypeScript + React 18 + Vite
- **Package Manager**: `uv` (Python), `npm` (frontend)

## Project Structure Overview

```text
FitVision/
├── backend/            # FastAPI app: routes, services, DB models, schemas
├── algo/               # Algorithm engine: pose, recognition, scoring (no FastAPI deps)
├── frontend/           # TypeScript + React + Vite SPA
│   ├── src/api/        # Axios HTTP client
│   ├── src/hooks/      # React hooks (camera, websocket, inference)
│   ├── src/components/ # Reusable UI components
│   ├── src/pages/      # Page-level components (route targets)
│   └── src/types/      # TypeScript interfaces
├── scripts/            # Training, evaluation, export, data collection
├── data/               # Runtime data: database/, weights/, uploads/, exports/ (git-ignored)
├── tests/              # Python tests (mirrors backend/ and algo/ structure)
└── docs/               # Documentation
```

**Boundary rule**: `algo/` must NOT import anything from `backend/`. The backend imports `algo/`, not vice versa. This keeps the algorithm engine testable in isolation and reusable outside the web context.

## Conversational Style

- Keep answers short and direct.
- No emojis in commits, issues, PR comments, or code.
- No fluff or filler. Technical prose only.
- Answer the user's question first before making edits.
- Explicitly state agreement or disagreement before describing changes.

## Global Code Quality Standards

- Read full file contents before making wide-ranging changes.
- Always request explicit confirmation before removing intentional functionality.
- Never modify auto-generated files; update source generation scripts instead.
- Never hardcode configurable values (model paths, thresholds, device selection). Use `backend/config.py` or `algo/config.py`.

---

## Development Environment

### Setup (one-time)

```bash
# Create and activate virtual environment
uv venv --python 3.10
# Windows:
.venv\Scripts\activate
# Unix/macOS:
source .venv/bin/activate

# Install dependencies
uv sync
```

- Python >=3.10 required. Check `pyproject.toml` for the exact minimum.
- Ignore Python 2 compatibility entirely. No `__future__` imports.

### Linting & Formatting

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest -v
```

- Hard line length limit: 88 characters (Ruff default).
- Use Google-style docstrings only. Mandatory sections: `Args`, `Returns`, `Raises`.
- No reStructuredText/Sphinx syntax (`:param:`, `:return:`).

### Type Safety

- Avoid unnecessary `Any`. Use precise types.
- Use `TypedDict` for dictionary-shaped data; `dataclass` for structured data with behavior.
- All public functions must have type annotations on parameters and return values.
- Use `typing.Protocol` for interface-like contracts (e.g., algo module base classes).

### Code Quality

- Inline single-use helper functions that have only one call site.
- Use `pathlib.Path`, not `os.path`.
- Use context managers (`with` statements) for resource management (file I/O, DB sessions).
- No bare `except:` — always catch specific exceptions.

---

## Algorithm Module Development Rules

### Architecture Principles

1. **Interface-first**: Every algo submodule (`pose/`, `recognition/`) defines an abstract base class in `base.py`. Concrete implementations inherit from it. The `pipeline.py` depends only on interfaces.
2. **Zero backend coupling**: `algo/` must not import FastAPI, SQLAlchemy, or any `backend/` module. Configuration comes from `algo/config.py` (pydantic-settings or plain config object).
3. **Model loading is lazy**: Models are not loaded at module import time. Use factory functions that accept a config and return an initialized instance. This enables testing without GPU.

### Pose Estimation Models

Default model lineup (see README.md Section 3.1 for full benchmarks):

| Mode                   | Model                            | Loading                                                    | Notes                             |
| ---------------------- | -------------------------------- | ---------------------------------------------------------- | --------------------------------- |
| Real-time default      | YOLO11s-Pose                     | `ultralytics.YOLO("yolo11s-pose.pt")`                      | 9.4M params, 150+ FPS             |
| High accuracy          | YOLO11m-Pose                     | `ultralytics.YOLO("yolo11m-pose.pt")`                      | 20M params, 80-130 FPS            |
| Offline high-precision | ViTPose-Base                     | `transformers.AutoModelForKeypointDetection`               | 86M params, 30-45 FPS             |
| CPU fallback           | MediaPipe Pose                   | `mediapipe.solutions.pose`                                 | 33 keypoints, CPU-only            |

- Implement each model as a separate class inheriting from `algo/pose/base.py`.
- YOLO11 models: use `ultralytics` package. One-line loading, automatic weight download.
- ViTPose: use `transformers` + `AutoImageProcessor` + `AutoModelForKeypointDetection`. Pure PyTorch, no extra framework.
- MediaPipe: 33-keypoint output must be mapped to COCO 17 format via `algo/utils/keypoint_schema.py`.

### Action Recognition Models

Default model lineup (see README.md Section 3.2 for full benchmarks):

| Priority            | Model                                | Architecture             | Notes                             |
| ------------------- | ------------------------------------ | ------------------------ | --------------------------------- |
| Primary             | ST-GCN / CTR-GCN                     | Graph Convolution        | <1ms inference, <200MB VRAM       |
| Backup              | PoseFormerV2 / BlockGCN              | Transformer / GCN        | Frequency-domain attention        |
| Offline             | VideoMAE V2 / X3D-S                  | ViT / 3D-CNN             | End-to-end pixel input            |

- Recognition models operate on **keypoint sequences only** (not pixels), except offline video models.
- Input: normalized COCO 17 keypoint coordinates over a sliding window (default 32 frames).
- Output: action class probability distribution + confidence score.

### Model Weight Management

- Weights live in `data/weights/` (git-ignored). The first run should auto-download from the model provider to the correct subdirectory.
- YOLO11 weights: auto-downloaded by `ultralytics` on first use. Store in `data/weights/ultralytics/`.
- ViTPose weights: downloaded via `transformers` cache. Override with `data/weights/vitpose/`.
- MediaPipe: downloads models automatically to system cache directory.
- Action recognition weights: load from local `.pth` or `.safetensors` files. Store in `data/weights/recognition/`.
- Always check for existing weight before downloading. Never commit weights or model checkpoints.
- Weight loading must handle missing files gracefully with clear error messages and download instructions.

### Inference Rules

- Always wrap inference in `torch.no_grad()`.
- Use `torch.cuda.amp.autocast()` for FP16 inference on CUDA devices.
- Call `torch.cuda.empty_cache()` after large batch operations or mode switches.
- Device selection (`cuda`/`mps`/`cpu`) is centralized in `algo/utils/device.py`. No hardcoded `device = "cuda"`.
- Target peak VRAM: <=3.5GB (real-time) / <=5.5GB (offline) on RTX 4060Ti (8GB).

### Training vs Inference Separation

- Training code lives exclusively in `scripts/`. Never mix training logic into `algo/` or `backend/`.
- Training scripts accept CLI arguments for dataset path, epochs, batch size, output directory.
- Use `safetensors` format for saved checkpoints. Export to the format expected by inference code.
- Evaluation scripts (`scripts/evaluate.py`) must run inference-only code paths — identical to production inference.

### Data Processing Rules

- All image preprocessing (resize, normalize, BGR->RGB) lives in `algo/utils/image_ops.py`.
- COCO keypoint schema (17 keypoints) is defined in `algo/utils/keypoint_schema.py`. All modules use this schema.
- When processing video frames, always handle the case where no person is detected — return empty keypoints, do not crash.
- Frame rate assumptions (30 FPS default, 32-frame sliding window) are configurable, not hardcoded.

---

## Backend Development Rules

### FastAPI Patterns

- Use `APIRouter` for modular routes. Each resource has its own file in `backend/routers/`.
- All request/response bodies are Pydantic models in `backend/schemas/`. Never use raw `dict` in route signatures.
- Use dependency injection (`Depends()`) for DB sessions, config, and algo engine instances.
- WebSocket endpoints handle frame streaming. Use `asyncio.Queue` for frame buffering, never block the event loop.

### Database Patterns (SQLite + SQLAlchemy)

- Use SQLAlchemy 2.0 style (`select()`, not `session.query()`).
- All tables defined in `backend/models/`. Each table = one file.
- Use Alembic for schema migrations. Never modify table schemas directly.
- SQLite-specific considerations:
  - Enable WAL mode (`PRAGMA journal_mode=WAL`) for concurrent read/write.
  - Use `poolclass=StaticPool` for in-memory testing, `NullPool` for production file-based SQLite.
  - Foreign keys must be enabled (`PRAGMA foreign_keys=ON`) via SQLAlchemy event listener.
- Repository pattern: DB operations go through `services/`, not directly in routers.

### API Design

- REST endpoints return standard envelope: `{ "code": 0, "data": {...}, "message": "ok" }`.
- Use HTTP status codes correctly: 200 (success), 400 (bad request), 404 (not found), 500 (internal error).
- WebSocket protocol: client sends base64-encoded frames, server returns JSON with keypoints, action, count, score.
- Paginate list endpoints. Default page size: 20, max: 100.

---

## Frontend Development Rules

### Project Structure

```text
frontend/src/
├── api/          # Axios HTTP client, one file per resource
├── hooks/        # React hooks (camera, websocket, inference)
├── components/   # Reusable UI components
├── pages/        # Page-level components (route targets)
└── types/        # TypeScript interfaces matching backend schemas
```

### TypeScript Standards

- Strict mode enabled (`"strict": true` in `tsconfig.json`).
- No `any` type. Use `unknown` + type narrowing if the type is truly dynamic.
- Use `interface` for component props and API response shapes. Use `type` for unions and mapped types.
- No dynamic/inline imports (`await import()`). Top-level static imports only.
- No forbidden syntax: `enum`, `namespace`, parameter properties.

### React Patterns

- Functional components only. No class components.
- Co-locate state with its feature. Do not prop-drill more than 2 levels.
- WebSocket connections are managed by a custom hook (`useWebSocket`). The hook handles reconnect, heartbeat, and cleanup.
- Canvas-based skeleton overlay (`SkeletonOverlay.tsx`) renders keypoints on top of video. Use `requestAnimationFrame` for smooth rendering.
- Separate rendering components from data-fetching components.

### State Management

- Use React Context + `useReducer` for shared application state (user info, current session, settings).
- No external state management library needed for the initial scope. Add Zustand only if state complexity demands it.
- Persist user settings to `localStorage`. Sync with backend `system_config` on load.

### Communication

- REST (Axios): user management, template CRUD, history queries, config management.
- WebSocket: real-time frame streaming and inference results.
- Define all API types in `frontend/src/types/` and keep them in sync with `backend/schemas/`.

---

## Cross-Platform Development Rules

### Platform-Specific Code

- Isolate platform-specific logic. Use `sys.platform` checks in a single location (`algo/utils/device.py`, `backend/config.py`).
- Path handling: always use `pathlib.Path`. Never hardcode `/` or `\` separators.
- Camera access differs by OS: DirectShow (Windows), V4L2 (Linux), AVFoundation (macOS). OpenCV's `cv2.VideoCapture` handles this, but document the fallback behavior.

### Device Detection

| Platform            | GPU Acceleration          | Fallback |
| ------------------- | ------------------------- | -------- |
| Windows + NVIDIA    | CUDA + FP16 + Tensor Core | CPU      |
| Ubuntu + NVIDIA     | CUDA + FP16 + Tensor Core | CPU      |
| macOS Apple Silicon | MPS                       | CPU      |
| macOS Intel         | CPU only                  | -        |

- Device detection is automatic at startup. Users can override via config.
- FP16 is enabled only on CUDA devices. MPS does not reliably support FP16 for all ops.

### Configuration

- Use environment variables or `.env` file for all configurable parameters.
- Never hardcode paths, ports, or thresholds.
- Provide sensible defaults that work out of the box on all platforms.

---

## Performance Optimization Rules

### RTX 4060Ti Target (8GB VRAM)

- Default: FP16 inference with `torch.cuda.amp.autocast()`.
- Use `torch.compile()` for model hot paths (pose estimation, recognition).
- Real-time mode: peak VRAM <=3.5GB. Only hold current frame + sliding window in GPU memory.
- Offline mode: peak VRAM <=5.5GB. Batch processing allowed.
- Use `torch.cuda.empty_cache()` after switching between real-time and offline modes.
- Monitor VRAM with `torch.cuda.max_memory_allocated()` during development.

### Video Processing

- Resize input frames to 1280x720 (real-time) or 1920x1080 (offline) before inference.
- Use OpenCV's `cv2.VideoCapture` with `CAP_PROP_FPS` to control frame rate.
- WebSocket frame transmission: compress with JPEG at quality 80, limit to 30 FPS.
- Never process every frame if the model can keep up with subsampled frames. Use frame skipping for high-FPS inputs.

### Algorithm Pipeline

- Sliding window: 32 frames default, stride of 4. Configurable.
- Result voting: 3 consecutive window outputs, majority vote. Configurable.
- Keypoint smoothing: apply Kalman filter or Gaussian smoothing before angle calculation.
- When no person detected for >1 second, pause counting, do not accumulate garbage data.

---

## Git Workflow

### Commit Message Format

```text
{feat|fix|docs|refactor|perf|test|chore}[(backend|frontend|algo|data|docs|infra|ci)]: concise English description
```

Examples:

- `feat(algo): add ViTPose-Small pose estimation module`
- `fix(backend): enable SQLite foreign keys via event listener`
- `perf(algo): enable FP16 autocast for pose estimation`
- `feat(frontend): implement Canvas skeleton overlay`
- `docs: add API endpoint documentation`

### Commit Rules

- Stage only files modified in the current session.
- Use explicit file paths: `git add <path1> <path2>`. Never use `git add -A` or `git add .`.
- Run `git status` before committing to verify staged file scope.

### Forbidden Commands

`git reset --hard`, `git checkout .`, `git clean -fd`, `git stash`, `git add -A`, `git add .`, `git commit --no-verify`, `git push --force`.

### Conflict Handling

- Resolve conflicts only in files modified in the current session.
- Abort rebase and notify user for conflicts in unmodified files.

---

## Standard Workflow

1. **Analyze**: Read the relevant module files fully. Understand existing patterns.
2. **Implement**: Follow the language-specific rules above.
3. **Validate**: Activate the correct environment, run lint + type-check + test.
4. **Commit**: Stage explicitly, use standardized commit message.
5. **Finalize**: Verify the change works in the real application, not just unit tests.

---

## Forbidden Checklist

### Hard Prohibitions

- Bypassing validation (ruff, mypy, pytest, tsc)
- `algo/` importing from `backend/`
- Hardcoded model paths, device selection, or thresholds
- Dynamic imports in TypeScript
- Bare `except:` in Python
- `any` type in TypeScript
- Dangerous git operations
- Committing model weights or database files

### User Confirmation Required

- Delete or disable existing features
- Modify global configuration (pyproject.toml, tsconfig.json, vite.config.ts)
- Drop backward compatibility
- Change database schema without Alembic migration

---

## Quick Reference

```bash
# Python setup
uv venv --python 3.10
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Unix/macOS
uv sync

# Python lint & test
uv run ruff check backend/ algo/ scripts/ tests/
uv run ruff format --check backend/ algo/ scripts/ tests/
uv run mypy backend/ algo/
uv run pytest tests/ -v

# Frontend
cd frontend
npm install
npm run dev                     # Development server
npm run build                   # Production build
npx tsc --noEmit                # Type check

# Git
git status
git add <file-path>
git commit -m "feat(algo): description"
```
