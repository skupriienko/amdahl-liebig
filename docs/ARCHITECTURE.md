# `amdahl-liebig` Architecture

`amdahl-liebig` is a zero-dependency **scalability and bottleneck diagnostic suite** backed by a Pure Safe Rust worker (`#![forbid(unsafe_code)]`). It combines six quantitative models—**Amdahl/Gunther Universal Scalability Law (USL)**, **Liebig's Law of the Minimum**, **S-curve plateau detection** (`detect_plateau`), **Debye file-contention thermal scoring**, **Uniformitarian complexity creep**, and **Critical-Period API lock-in**—exposed via CLI (`amdahl-liebig`), Python SDK (`analyze_scalability`), and a bounded 6-tool `stdio` MCP server (`amdahl-liebig-mcp`, `MAX_MCP_CHARS = 8000`).

## 1. Six-Model Diagnostic Pipeline

```text
  Throughput Points | Resource Capacities | Plateau Series | File-Edit Events
        |                    |                    |                |
        v                    v                    v                v
  USL Fit (alpha, beta)  Liebig Barrel      detect_plateau()  Debye Heat Model
  (retrograde N_max)     (limiting stave)   (diminishing pts) (contention hot spots)
        |                    |                    |                |
        +--------------------+--------------------+----------------+
                                     |
                                     v
             analyze_scalability()  [Python fallback OR Safe Rust worker]
                                     |
                                     v
  amdahl-liebig CLI  |  Python SDK  |  amdahl-liebig-mcp (6 tools, <= 8000 chars)
```

## 2. Core Components & Real API Surface

| Surface | Symbol / Command | Purpose | Invariant |
| :--- | :--- | :--- | :--- |
| **Combined Report** | `amdahl_liebig.analyze_scalability()` | Runs USL, Liebig, plateau, and thermal models together | Returns typed `report.usl.n_max`, `report.liebig.limiting_resource` |
| **USL CLI** | `amdahl-liebig usl --points "1:100,2:185,..."` | Fits contention (`alpha`) & coherency (`beta`) | Surfaces retrograde peak `N_max` |
| **Liebig CLI** | `amdahl-liebig liebig --resources "cpu=64:2,..."` | Identifies single scarce limiting stave | Prevents scaling abundant resources |
| **Thermal CLI** | `amdahl-liebig thermal --events "src/core.py:35:980,..."` | Debye contention heat scoring | Highlights merge-conflict hot spots |
| **Plateau Detector** | `detect_plateau()` | Pinpoints diminishing-return effort point | Curbs sunk-cost iteration |
| **Rust Worker** | `rust/Cargo.toml` (`#![forbid(unsafe_code)]`) | Native acceleration for fits & scoring | Bit-identical Python fallback |
| **MCP Server** | `amdahl-liebig-mcp` (`MAX_MCP_CHARS = 8000`) | 6 bounded `stdio` tools | Hard `8000`-char ceiling |

## 3. Exposed MCP Tools (`amdahl-liebig-mcp`)

1. `scalability_fit_usl` — Fits Amdahl contention (`alpha`) and Gunther coherency (`beta`) to estimate peak `N_max`.
2. `scalability_liebig_minimum` — Solves Liebig's Law of the Minimum across heterogeneous resources (`cpu`, `io`, `token_quota`, `review`).
3. `scalability_plateau` — Detects S-curve diminishing-return plateaus.
4. `scalability_debye_heat` — Scores file-contention thermal saturation from edit events.
5. `scalability_critical_period` — Audits premature API/interface lock-in.
6. `scalability_report` — Executes the full multi-model scalability verdict under `MAX_MCP_CHARS = 8000`.

## 4. AIAG-VDA FMEA Controls

| Failure Mode | Potential Effect | Severity | Detection / Control | Mitigation |
| :--- | :--- | :-: | :--- | :--- |
| Scaling past USL `N_max` | Retrograde throughput collapse | Critical | `scalability_fit_usl` (`alpha`, `beta`) | Cap concurrency at or below `N_max` |
| Optimizing abundant resource | Zero throughput gain / wasted spend | High | `scalability_liebig_minimum` | Upgrade only `limiting_resource` |
| Iterating past S-curve plateau | Burned engineering & token budget | Medium | `detect_plateau()` inflection check | Stop or pivot architecture |
| Merge-conflict hot-spot churn | Failed parallel agent swarms | High | `scalability_debye_heat` | Split hot file into disjoint modules |
| Premature API lock-in | Costly breaking migrations | High | `scalability_critical_period` | Delay freezing unstable interfaces |
| Oversized MCP output | Client hook silent truncation | Medium | Hard `MAX_MCP_CHARS = 8000` ceiling | Compact structured output |
| Missing Rust worker binary | Aborted diagnostic | Low | Automatic Python stdlib fallback | Zero-dependency execution |
| Sparse/noisy USL points | Unstable `(alpha, beta)` fit | Medium | Input bounds & sanity checks | Require multi-point sweep |

## 5. Design Trade-Offs

- **Why analytical USL + Liebig instead of heavy discrete-event simulation?** Closed-form and least-squares analytical models return instant actionable ceilings (`N_max`, `limiting_resource`) from just a handful of benchmark points with zero dependencies.
- **Why include `token_quota` and `review` as first-class Liebig resources?** Modern AI-assisted engineering teams are bottlenecked more often by LLM token limits and human code-review bandwidth than raw CPU cores.
- **Why `MAX_MCP_CHARS = 8000`?** Prevents silent truncation inside CLI coding-agent harnesses.

## 6. Operational Checklist

- Measure at least 4–6 concurrency levels (`1, 2, 4, 8, 16, 32`) before fitting `scalability_fit_usl`.
- Include both hardware (`cpu`, `io`) and socio-technical (`token_quota`, `review`) resources in `liebig`.
- Build `rust/Cargo.toml` in `--release` mode when running large batch analyses.
- Keep `amdahl-liebig-mcp` strictly on local `stdio` transport.
- Re-run thermal scans whenever merge conflicts spike across parallel coding agents.
- Use `detect_plateau()` before approving additional optimization sprints on mature components.
- Never commit confidential internal telemetry logs inside test fixtures.
- Re-verify Rust/Python parity tests whenever modifying numerical fitting routines.

## 7. Packaging & Layout

- `pyproject.toml`: Python package configuration (`0` runtime deps) and `amdahl-liebig` / `amdahl-liebig-mcp` entrypoints.
- `rust/Cargo.toml`: Optional `#![forbid(unsafe_code)]` Pure Safe Rust worker crate.
- `tests/`: Automated unit, integration, and numerical parity tests.

## 8. Related Documentation

- [README.md](../README.md) — Quickstart, CLI, Python SDK, and MCP tools.
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Comparison vs Amdahl's Law, Neil Gunther's USL, Little's Law, `PyMC`, and cloud profilers.

## 9. Extension Boundaries

- Do **not** replace real production profiling (`perf`, `py-spy`, OpenTelemetry) with analytical USL fits; use `amdahl-liebig` to interpret measured points.
- Maintain zero third-party runtime dependencies in `pyproject.toml`.
- Keep `rust/` strictly `#![forbid(unsafe_code)]`.
- Preserve the hard `MAX_MCP_CHARS = 8000` output ceiling across all 6 MCP tools.
- Keep all CLI commands deterministic and zero-egress (offline local execution).
- Reject degenerate/negative capacities or non-positive throughput points cleanly.
- Document any future statistical models alongside explicit mathematical formulas and unit fixtures.
- Verify all tests pass across Python and Rust prior to tagging releases.
- Note that `limiting_resource` reflects the modeled resource set—omitted real bottlenecks will not appear.
- Track `beta` (coherency) carefully: even small non-zero `beta` forces eventual retrograde scaling at high `N`.

## Additional Verification Notes

- Confirm `usl` fits recover accurate `(alpha, beta, N_max)` on synthetic benchmarks.
- Confirm `liebig` identifies the tightest capacity/demand stave deterministically.
- Confirm `detect_plateau()` handles flat and monotonically rising series cleanly.
- Confirm `thermal` scores high-churn files above low-churn files monotonically.
- Confirm `MAX_MCP_CHARS = 8000` is enforced across all 6 MCP tools.
- Maintain zero external crates in `rust/Cargo.toml` and zero PyPI runtime deps.
- Run `cargo test` inside `rust/` after modifying numerical fitting logic.
- Keep Python fallback bit-compatible with the Pure Safe Rust worker.
- Verify zero NaN/Inf outputs under boundary or degenerate inputs.
- Keep all CLI subcommands documented accurately in `README.md`.
- Confirm zero telemetry or network sockets are opened at runtime.
- Preserve strict Apache-2.0 licensing across source and documentation.
- Document any future queueing models (e.g., M/M/c) explicitly in `docs/spec.md`.
- Test both single-resource and multi-resource `liebig` inputs in unit tests.
