# Changelog

All notable changes to `amdahl-liebig` are documented in this file.

## [1.0.1] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.0.0] - 2026-12-09

### Added
- Pure Safe Rust worker (`amdahl-liebig-worker --worker`) with `#![forbid(unsafe_code)]` and hex-framed single-line stdin/stdout protocol, plus 1:1 Python fallback.
- Deterministic Amdahl's Law and Gunther Universal Scalability Law (`C(N) = N / (1 + alpha*(N-1) + beta*N*(N-1))`) fitter computing contention `alpha`, coherency penalty `beta`, and retrograde ceiling `N_max`.
- Liebig's Law of the Minimum multi-resource bottleneck solver across CPU, I/O, token-quota, and review-bandwidth.
- S-curve diminishing-returns plateau detector.
- Debye thermal specific-heat file-contention scorer, Uniformitarian architectural creep detector, and Critical-Period early lock-in auditor.
- Zero-dependency CLI (`amdahl-liebig`: `usl`, `liebig`, `thermal`, `audit`, `mcp`) and 6-tool Stdio JSON-RPC 2.0 MCP server (`amdahl-liebig-mcp`, `MAX_MCP_CHARS=8000`).
- 5-tier test suite (unit, integration, property, fuzz, mutation), 3 runnable examples, and full documentation.
