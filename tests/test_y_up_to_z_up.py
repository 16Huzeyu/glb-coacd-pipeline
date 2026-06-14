"""Minimal tests for the Y-up -> Z-up conversion (no network, no CoACD)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from process_models import Y_UP_TO_Z_UP, y_up_to_z_up  # noqa: E402


def test_y_axis_maps_to_z_axis() -> None:
    mesh = trimesh.Trimesh(vertices=[[0.0, 1.0, 0.0]], faces=[])
    converted = y_up_to_z_up(mesh)
    expected = np.array([0.0, 0.0, 1.0])
    np.testing.assert_allclose(converted.vertices[0], expected, atol=1e-6)


def test_x_axis_unchanged() -> None:
    mesh = trimesh.Trimesh(vertices=[[1.0, 0.0, 0.0]], faces=[])
    converted = y_up_to_z_up(mesh)
    np.testing.assert_allclose(converted.vertices[0], [1.0, 0.0, 0.0], atol=1e-6)


def test_transform_matrix_is_orthonormal() -> None:
    rotation = Y_UP_TO_Z_UP[:3, :3]
    identity = rotation @ rotation.T
    np.testing.assert_allclose(identity, np.eye(3), atol=1e-6)
