#!/usr/bin/env bash
# 本地执行与 CI workflow 相同的处理流程
# 用法: bash scripts/run_local.sh

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Install dependencies"
pip install -r scripts/requirements.txt

echo "==> Run unit tests"
pytest tests/ -v

echo "==> Process GLBs"
python scripts/process_models.py \
  --filelist filelist.txt \
  --work-dir output \
  --cache-dir .cache/glb \
  --threshold 0.05

echo "==> Verify CoACD outputs"
shopt -s nullglob
hulls=(output/*/coacd_hulls/hull_*.obj)
if [ ${#hulls[@]} -eq 0 ]; then
  echo "No CoACD hull OBJ files found under output/*/coacd_hulls/"
  exit 1
fi
echo "Found ${#hulls[@]} CoACD hull file(s)"

artifact_dir="$ROOT/coacd-results-local"
rm -rf "$artifact_dir"
mkdir -p "$artifact_dir"
for dir in output/*/coacd_hulls; do
  model_name="$(basename "$(dirname "$dir")")"
  mkdir -p "$artifact_dir/$model_name"
  cp -r "$dir" "$artifact_dir/$model_name/"
done

echo "==> Done. CoACD results copied to: $artifact_dir"
