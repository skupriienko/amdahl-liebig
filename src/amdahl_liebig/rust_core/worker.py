"""Hex-framed subprocess bridge to the pure safe Rust amdahl-liebig-worker binary."""

from __future__ import annotations

import os
import shutil
import subprocess  # nosec B404
from collections.abc import Sequence
from pathlib import Path

from amdahl_liebig.rust_core.fallback import UslFit, fit_usl_python


def _find_worker_binary() -> Path | None:
    """Locate the compiled amdahl-liebig-worker binary if available."""
    env_bin = os.environ.get("AMDAHL_LIEBIG_WORKER_BIN")
    if env_bin:
        candidate = Path(env_bin)
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate

    repo_root = Path(__file__).resolve().parents[3]
    for profile in ("release", "debug"):
        candidate = repo_root / "rust" / "target" / profile / "amdahl-liebig-worker"
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate

    which_bin = shutil.which("amdahl-liebig-worker")
    if which_bin:
        return Path(which_bin)
    return None


def get_worker_backend() -> str:
    """Return 'rust' when the worker binary is available, otherwise 'python'."""
    return "rust" if _find_worker_binary() is not None else "python"


def _run_rust_command(worker_bin: Path, payload: str) -> str:
    """Send a single hex-framed command to amdahl-liebig-worker --worker."""
    hex_in = payload.encode("utf-8").hex() + "\n"
    proc = subprocess.run(  # nosec B603  # noqa: S603
        [str(worker_bin), "--worker"],
        input=hex_in,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Rust worker failed ({proc.returncode}): {proc.stderr.strip()}")
    line = proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else ""
    if not line:
        raise RuntimeError("Rust worker returned empty response")
    return bytes.fromhex(line).decode("utf-8")


def fit_usl(
    raw_points: Sequence[tuple[float, float]],
    *,
    normalize: bool = True,
    prefer_rust: bool = True,
) -> UslFit:
    """Fit Gunther USL via Rust worker when available, with 1:1 Python fallback."""
    if not prefer_rust:
        return fit_usl_python(raw_points, normalize=normalize)

    worker_bin = _find_worker_binary()
    if worker_bin is None:
        return fit_usl_python(raw_points, normalize=normalize)

    norm_flag = "1" if normalize else "0"
    encoded_pts = ",".join(f"{float(n)!r}:{float(c)!r}" for n, c in raw_points)
    payload = f"USL|{norm_flag}|{encoded_pts}"
    try:
        resp = _run_rust_command(worker_bin, payload)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return fit_usl_python(raw_points, normalize=normalize)

    if resp.startswith("ERR|"):
        raise ValueError(resp[4:])
    parts = resp.split("|")
    if len(parts) != 8 or parts[0] != "OK":
        return fit_usl_python(raw_points, normalize=normalize)

    return UslFit(
        alpha=float(parts[1]),
        beta=float(parts[2]),
        n_max=None if parts[3] == "NONE" else float(parts[3]),
        c_max=None if parts[4] == "NONE" else float(parts[4]),
        amdahl_alpha=float(parts[5]),
        r_squared=float(parts[6]),
        rmse=float(parts[7]),
        backend="rust",
    )
