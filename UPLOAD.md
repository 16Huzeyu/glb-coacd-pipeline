# 上传 GitHub 与本地运行指南

## 一、本地 Git 状态（已完成）

- 仓库已初始化，分支：`main`
- 首次提交已创建（workflow、脚本、测试、filelist 等）

> **注意**：若终端里 `git commit` 报错 `unknown option trailer`，请用完整路径：
> ```powershell
> & "C:\Program Files\Git\cmd\git.exe" status
> ```
> 或重启 Cursor 后再试。

---

## 二、上传到 GitHub

### 步骤 1：登录 GitHub CLI（只需一次）

```powershell
gh auth login
```

按提示选择：

- GitHub.com
- HTTPS
- 浏览器登录（或 token）

### 步骤 2：创建远程仓库并推送

在 `E:\Code\workspace\project1` 目录执行：

```powershell
cd E:\Code\workspace\project1

# 创建公开仓库并推送（仓库名可改）
gh repo create glb-coacd-pipeline --public --source=. --remote=origin --push
```

若仓库已在 GitHub 上创建好，改为：

```powershell
& "C:\Program Files\Git\cmd\git.exe" remote add origin https://github.com/<你的用户名>/<仓库名>.git
& "C:\Program Files\Git\cmd\git.exe" push -u origin main
```

---

## 三、触发 GitHub Actions Workflow

推送成功后：

1. 打开 `https://github.com/<用户名>/<仓库名>/actions`
2. 左侧选 **Process GLB (Y-up to Z-up + CoACD)**
3. 点 **Run workflow** → 选 `main` → **Run workflow**
4. 运行完成后，在页面底部 **Artifacts** 下载 **`coacd-results`**

命令行触发（需已 `gh auth login`）：

```powershell
gh workflow run "Process GLB (Y-up to Z-up + CoACD)"
gh run list --workflow="Process GLB (Y-up to Z-up + CoACD)"
gh run watch
```

---

## 四、本地执行 Workflow（推荐）

本地脚本与 CI 步骤一致：安装依赖 → 单元测试 → 处理 GLB → 校验 CoACD 输出 → 复制结果到 `coacd-results-local/`。

### PowerShell（Windows）

```powershell
cd E:\Code\workspace\project1
.\scripts\run_local.ps1
```

### 手动逐步执行（等价于 CI）

```powershell
cd E:\Code\workspace\project1
pip install -r scripts/requirements.txt
pytest tests/ -v
python scripts/process_models.py --filelist filelist.txt --work-dir output --cache-dir .cache/glb --threshold 0.05
```

CoACD 结果位置：

- 完整输出：`output/<模型名>/coacd_hulls/hull_*.obj`
- 本地 artifact 副本：`coacd-results-local/<模型名>/coacd_hulls/`

### 仅跑单元测试（最快，无网络）

```powershell
pytest tests/ -v
```

---

## 五、用 act 跑真实 GHA（可选，需 Docker）

若安装了 [act](https://github.com/nektos/act) 和 Docker，可在本地模拟 GitHub Actions：

```powershell
act workflow_dispatch -W .github/workflows/process-glb.yml
```

Windows 上配置较繁琐，**一般直接用 `.\scripts\run_local.ps1` 即可**。
