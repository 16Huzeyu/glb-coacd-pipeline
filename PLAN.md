# GLB Y-up → Z-up + CoACD CI 方案

> 状态：**已确认，可执行**  
> 日期：2026-06-14

## 1. 目标

在 sandbox 仓库中建立 GitHub Actions CI，对 `filelist.txt` 里列出的每个 GLB URL：

1. 下载模型（带 URL 缓存）
2. 将 mesh 从 **Y-up** 转为 **Z-up**
3. 安装并运行 **CoACD** 凸分解
4. 上传 **CoACD 凸分解结果**（`coacd_hulls/*.obj`）为 GitHub Actions artifact

---

## 2. 已确认需求

| 编号 | 决策 |
|---|---|
| **Q1** | 绕 X 轴 **+90°**；仅变换 mesh 顶点 |
| **Q2** | 输出 **OBJ** 凸包；`threshold = 0.05` |
| **Q3** | **仅手动触发**（`workflow_dispatch`）；结果上传 **artifact**（7 天） |
| **Q4** | 约 **10 条** URL；**需要 GLB 下载缓存** |
| **Q5** | 多 mesh **合并**后处理；CI 可接受 **~10 分钟** |

### 技术选型

| 项 | 值 |
|---|---|
| CoACD | [SarahWeiii/CoACD](https://github.com/SarahWeiii/CoACD) via `pip install coacd` |
| 输入 | `filelist.txt`（每行一个 GLB URL，`#` 注释） |
| Y→Z | 矩阵见 `scripts/process_models.py`，`(0,1,0) → (0,0,1)` |
| Runner | `ubuntu-latest`，job timeout 15 分钟 |
| 缓存 | 本地/CI 共用 `.cache/glb/`（按 URL SHA256 存文件） |

### 输出结构

```
output/<ModelName>/
├── <ModelName>_yup.glb       # 原始（从缓存或网络获取）
├── <ModelName>_zup.glb       # Z-up 转换后
└── coacd_hulls/
    ├── hull_000.obj
    └── ...
```

---

## 3. 执行流程

```mermaid
flowchart LR
  A[手动触发 workflow] --> B[Restore .cache/glb]
  B --> C[pip install + pytest]
  C --> D[process_models.py]
  D --> E{缓存命中?}
  E -->|是| F[复制 GLB]
  E -->|否| G[下载并写入缓存]
  F --> H[Y-up to Z-up]
  G --> H
  H --> I[CoACD threshold=0.05]
  I --> J[上传 coacd_hulls/ artifact]
```

### 本地运行

```bash
pip install -r scripts/requirements.txt
python scripts/process_models.py \
  --filelist filelist.txt \
  --work-dir output \
  --cache-dir .cache/glb \
  --threshold 0.05
```

### GitHub Actions

工作流：`.github/workflows/process-glb.yml`

1. 手动触发（Actions → Process GLB → Run workflow）
2. 恢复 `.cache/glb`（key = `glb-v1-{filelist.txt hash}`）
3. 单元测试 + 处理全部模型
4. 校验 `output/*/coacd_hulls/hull_*.obj` 存在
5. 上传 CoACD 结果为 artifact **`coacd-results`**（仅 `coacd_hulls/` 目录，保留 7 天）

---

## 4. 目录结构

```
project1/
├── filelist.txt
├── PLAN.md
├── .github/workflows/process-glb.yml
├── scripts/
│   ├── process_models.py
│   └── requirements.txt
├── tests/
│   └── test_y_up_to_z_up.py
├── .cache/glb/          # GLB 下载缓存（gitignore）
└── output/              # 处理产物（gitignore）
```

---

## 5. 测试

### 单元测试（无网络）

```bash
pytest tests/test_y_up_to_z_up.py -v
```

### 端到端冒烟（1 条 BoomBox URL）

```bash
python scripts/process_models.py --filelist filelist.txt --work-dir output --cache-dir .cache/glb
```

第二次运行应看到 `Cache hit:`，跳过下载。

---

## 6. 参考

- CoACD: https://github.com/SarahWeiii/CoACD
- glTF Y-up: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#coordinate-system-and-units
