# Architecture and Rationale

## Design Goals
1. **Zero Runtime Dependencies:** Core Python modules use only the Python standard library so `amdahl-liebig` installs cleanly in air-gapped or minimal CI containers.
2. **Pure Safe Rust + 1:1 Python Parity:** The USL solver runs in a `#![forbid(unsafe_code)]` Rust worker (`amdahl-liebig-worker --worker`) over hex-framed single-line stdio, with an identical Python fallback (`rust_core/fallback.py`) when no compiled binary is present. No `ctypes`, `pyo3`, or `cdylib` FFI is used.
3. **Bounded Deterministic Outputs:** Every solver is pure, deterministic, and bounded. MCP tool outputs enforce `MAX_MCP_CHARS = 8000`.

## Module Map
- `rust/src/lib.rs`, `rust/src/main.rs`: Pure safe Rust USL NNLS fitter and hex-framed worker loop.
- `src/amdahl_liebig/rust_core/`: Subprocess worker bridge (`worker.py`) and 1:1 Python fallback (`fallback.py`).
- `src/amdahl_liebig/liebig.py`: Liebig's Law of the Minimum solver and S-curve plateau detector.
- `src/amdahl_liebig/thermal.py`: Debye thermal file-contention scorer, Uniformitarian creep detector, and Critical-Period lock-in auditor.
- `src/amdahl_liebig/analyzer.py`: Unified `analyze_scalability` entry point.
- `src/amdahl_liebig/cli.py`: `amdahl-liebig` CLI.
- `src/amdahl_liebig/mcp_server.py`: `amdahl-liebig-mcp` Stdio JSON-RPC 2.0 server.
