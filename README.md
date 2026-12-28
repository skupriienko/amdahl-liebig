# amdahl-liebig

`amdahl-liebig` pinpoints why parallel systems stall, turn retrograde, or burn review and token budgets. Combining Gunther's Universal Scalability Law, Liebig's Barrel, S-curve plateaus, Debye file-contention heat, Uniformitarian creep, and Critical-Period lock-in, it runs with zero runtime dependencies and a pure safe Rust worker.

## The Problem

- **Adding more workers slows everything down:** Fits Amdahl contention (`alpha`) and Gunther coherency (`beta`) to expose the exact retrograde ceiling `N_max` before you over-provision runners or agents.
- **Upgrading the wrong bottleneck:** Solves Liebig's Law of the Minimum across CPU, I/O, LLM token quota, and human review bandwidth so you stop scaling abundant resources while a single scarce stave caps throughput.
- **Sunk-cost iteration past diminishing returns:** Detects S-curve plateaus (`detect_plateau`) and tells you the earliest effort point where marginal gain collapses.
- **Merge-conflict hot spots and silent rot:** Scores file-contention saturation with a Debye thermal model, flags gradual Uniformitarian complexity creep, and audits premature Critical-Period API lock-in.

## Installation

```bash
pip install -e .
# Optional: compile the pure safe Rust worker for native speed
cargo build --release --manifest-path rust/Cargo.toml
```

## Quickstart

Run `amdahl-liebig` via the CLI, Python SDK, or MCP server below.

## Quick Start: CLI, SDK, and MCP

Choose your preferred integration surface below.

### CLI

```bash
amdahl-liebig usl --points "1:100,2:185,4:320,8:480,16:510,32:420"
amdahl-liebig liebig --resources "cpu=64:2,io=1000:50,token_quota=200000:8000,review=12:1"
amdahl-liebig thermal --events "src/core.py:35:980,src/db.py:22:450,src/cli.py:4:40"
```

### Python SDK

```python
from amdahl_liebig import analyze_scalability

report = analyze_scalability(
    usl_points=[(1, 100), (2, 185), (4, 320), (8, 480), (16, 510), (32, 420)],
    resources={"cpu": (64.0, 2.0), "token_quota": (200000.0, 8000.0), "review": (12.0, 1.0)},
    plateau_series=[(1, 10), (2, 42), (3, 78), (4, 92), (5, 93), (6, 93.2)],
    file_events=[("src/core.py", 35, 980.0), ("src/cli.py", 4, 40.0)],
)
print(report.usl.n_max, report.liebig.limiting_resource)
```

### Stdio MCP Server

```bash
amdahl-liebig-mcp
```

Exposes 6 bounded tools (`MAX_MCP_CHARS = 8000`): `scalability_fit_usl`, `scalability_liebig_minimum`, `scalability_plateau`, `scalability_debye_heat`, `scalability_critical_period`, and `scalability_report`.

## Competitive Comparison Matrix

| Capability | `amdahl-liebig` | `SciPy` Notebooks | `PyMC` | `Grafana` / `Datadog` | `py-spy` / `perf` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| USL `N_max` fit (`alpha`, `beta`) | **Yes** (CLI + MCP) | Manual `curve_fit` | Custom model | No | No |
| Liebig limiting resource | **Yes** (`cpu`/`io`/`token`/`review`) | Manual | Manual | Dashboards only | No |
| Debye file-contention heat | **Yes** | No | No | No | No |
| Runtime dependencies | **0 (Python + Safe Rust)** | NumPy/SciPy | NumPy/PyTensor | Agents / SaaS | Native binary |
| Native `stdio` MCP (`<=8000c`) | **Yes** (6 tools) | No | No | External | No |

## When NOT to Use

- **Do not use `amdahl-liebig` for static repository token/budget/context-window packing.** Use [`flowtoc`](https://github.com/skupriienko/flowtoc) when you need AST-aware source condensation or context-budget table-of-contents generation.
- **Do not use it as a live APM or distributed tracer.** `amdahl-liebig` models deterministic benchmark series, resource staves, and repository telemetry snapshots offline rather than scraping live production spans.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
