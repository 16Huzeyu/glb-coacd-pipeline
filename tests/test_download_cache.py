"""Tests for GLB download cache."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from process_models import download, url_cache_path  # noqa: E402


def test_url_cache_path_is_stable() -> None:
    cache_dir = Path(".cache/glb")
    url = "https://example.com/model.glb"
    assert url_cache_path(cache_dir, url) == url_cache_path(cache_dir, url)


def test_download_uses_cache(tmp_path: Path) -> None:
    url = "https://example.com/cached.glb"
    cache_dir = tmp_path / "cache"
    dest = tmp_path / "dest.glb"

    cached = url_cache_path(cache_dir, url)
    cached.parent.mkdir(parents=True)
    cached.write_bytes(b"cached-glb")

    download(url, dest, cache_dir=cache_dir)
    assert dest.read_bytes() == b"cached-glb"
