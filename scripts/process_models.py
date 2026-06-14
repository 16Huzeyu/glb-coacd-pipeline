#!/usr/bin/env python3
"""Download GLBs from filelist.txt, convert Y-up -> Z-up, run CoACD."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import urllib.request
from pathlib import Path

import coacd
import numpy as np
import trimesh

# Y-up (glTF) -> Z-up: rotate +90° about X. Maps (0,1,0) to (0,0,1).
Y_UP_TO_Z_UP = np.array(
    [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, -1.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ],
    dtype=np.float64,
)


def read_filelist(path: Path) -> list[str]:
    urls: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        urls.append(line)
    return urls


def url_cache_path(cache_dir: Path, url: str) -> Path:
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return cache_dir / f"{digest}.glb"


def download(url: str, dest: Path, cache_dir: Path | None = None) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)

    if cache_dir is not None:
        cached = url_cache_path(cache_dir, url)
        if cached.is_file():
            print(f"Cache hit: {url}")
            shutil.copy2(cached, dest)
            return

    print(f"Downloading {url}")
    urllib.request.urlretrieve(url, dest)

    if cache_dir is not None:
        cached = url_cache_path(cache_dir, url)
        cached.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dest, cached)


def y_up_to_z_up(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    converted = mesh.copy()
    converted.apply_transform(Y_UP_TO_Z_UP)
    return converted


def run_coacd(mesh: trimesh.Trimesh, threshold: float) -> list[trimesh.Trimesh]:
    coacd_mesh = coacd.Mesh(mesh.vertices, mesh.faces)
    parts = coacd.run_coacd(coacd_mesh, threshold=threshold)
    return [
        trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
        for vertices, faces in parts
    ]


def stem_from_url(url: str) -> str:
    name = Path(url.rstrip("/").split("?")[0]).stem
    return name or "model"


def process_one(
    url: str,
    work_dir: Path,
    threshold: float,
    cache_dir: Path | None = None,
) -> tuple[Path, list[Path]]:
    stem = stem_from_url(url)
    model_dir = work_dir / stem
    model_dir.mkdir(parents=True, exist_ok=True)

    raw_glb = model_dir / f"{stem}_yup.glb"
    zup_glb = model_dir / f"{stem}_zup.glb"
    coacd_dir = model_dir / "coacd_hulls"

    download(url, raw_glb, cache_dir=cache_dir)

    mesh = trimesh.load(raw_glb, force="mesh")
    if not isinstance(mesh, trimesh.Trimesh):
        mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))

    zup_mesh = y_up_to_z_up(mesh)
    zup_mesh.export(zup_glb)

    hulls = run_coacd(zup_mesh, threshold=threshold)
    if not hulls:
        raise RuntimeError(f"CoACD returned no hulls for {url}")

    coacd_dir.mkdir(parents=True, exist_ok=True)
    hull_paths: list[Path] = []
    for index, hull in enumerate(hulls):
        hull_path = coacd_dir / f"hull_{index:03d}.obj"
        hull.export(hull_path)
        hull_paths.append(hull_path)

    print(f"Done: {stem} -> {len(hulls)} convex hull(s)")
    return zup_glb, hull_paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--filelist",
        type=Path,
        default=Path("filelist.txt"),
        help="Path to filelist.txt (one GLB URL per line)",
    )
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=Path("output"),
        help="Directory for downloaded and processed assets",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.05,
        help="CoACD concavity threshold (0.01~1)",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=None,
        help="Cache downloaded GLBs by URL hash (reused across CI runs)",
    )
    args = parser.parse_args()

    if not args.filelist.is_file():
        print(f"Filelist not found: {args.filelist}", file=sys.stderr)
        return 1

    urls = read_filelist(args.filelist)
    if not urls:
        print(f"No URLs in {args.filelist}", file=sys.stderr)
        return 1

    args.work_dir.mkdir(parents=True, exist_ok=True)
    for url in urls:
        process_one(url, args.work_dir, threshold=args.threshold, cache_dir=args.cache_dir)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
