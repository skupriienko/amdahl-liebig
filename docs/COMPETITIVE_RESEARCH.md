# Competitive Research: `amdahl-liebig` vs Scalability Modeling & Profiling Tools (2025–2026)

## Executive Summary

`amdahl-liebig` is a zero-dependency **scalability and bottleneck diagnostic suite** uniting **Amdahl/Gunther Universal Scalability Law (USL)** regression, **Liebig's Law of the Minimum**, **S-curve plateau detection**, **Debye file-contention thermal scoring**, **Uniformitarian complexity creep**, and **Critical-Period API lock-in**, accelerated by an optional Pure Safe Rust worker (`#![forbid(unsafe_code)]`) and exposed via a bounded 6-tool `stdio` MCP server (`MAX_MCP_CHARS = 8000`).

Traditional capacity-planning workflows force engineers to either write ad-hoc curve-fitting notebooks in `SciPy`/`PyMC` or rely on heavyweight APM/profiling platforms (**`Datadog`**, **`Grafana`**, **`py-spy`**) that show *current* utilization without modeling *retrograde scaling* (`N_max`) or *heterogeneous bottlenecks* (CPU vs LLM token quota vs human review bandwidth). `amdahl-liebig` fills this gap with instant, deterministic, local-first analytical diagnostics.

## Key Research Findings (2025–2026)

1. **Amdahl's Law caps speedup at the serial fraction `(1 - P)`:** Even with infinite workers, a 5% serial bottleneck limits maximum theoretical speedup to `20x`, yet Amdahl alone cannot predict performance *degradation* under high concurrency — [High Scalability](https://highscalability.com/).
2. **Gunther's Universal Scalability Law (USL) predicts retrograde scaling:** Adding quadratic coherency/crosstalk cost `kappa * N(N-1)` introduces a peak efficiency point `N_max`; beyond `N_max`, adding more nodes or coding agents *lowers* total throughput — [Graphium Labs](https://graphiumlabs.com/), [Choreo Labs](https://choreolabs.com/), [arXiv USL](https://arxiv.org/).
3. **Little's Law (`L = lambda * W`) links utilization to latency spikes:** Queueing theory proves that as utilization nears 100%, response times explode toward infinity even when aggregate throughput looks momentarily high — [The Morning Paper / Little's Law](https://blog.acolyer.org/).
4. **Liebig's Law of the Minimum exposes the single scarce stave:** Scaling abundant resources (e.g., adding CPUs when disk I/O, LLM token quota, or human review bandwidth is saturated) yields zero throughput gain.
5. **APM tools measure telemetry without prescribing `N_max`:** **`Datadog`** and **`Grafana`** excel at live distributed tracing and utilization dashboards, yet leave USL curve fitting and Liebig bottleneck ranking to manual analysis.
6. **File-contention hot spots derail parallel coding swarms:** Edit-frequency heat analysis (Debye thermal model) identifies high-churn files before dispatching parallel agents that would otherwise trigger merge conflicts.

## Named Competitor Profiles

### `SciPy` / `numpy` Notebooks (`scipy.optimize.curve_fit`)
Flexible scientific Python stack for fitting arbitrary nonlinear curves (including USL). Strictly superior for custom statistical models and plotting, yet requires heavy dependencies and manual boilerplate rather than a zero-dependency CLI and 6-tool `MCP` server.

### `PyMC` (`pymc-devs/pymc`)
Bayesian probabilistic programming framework for uncertainty-quantified USL parameter posteriors. Best when modeling noisy production load tests with credible intervals, though far heavier than `amdahl-liebig`'s instant local CLI.

### `Grafana` / `Prometheus` / `Datadog`
Production observability and APM platforms collecting live metrics, traces, and dashboards. Indispensable for *gathering* the `(N, throughput)` and resource utilization measurements that feed `amdahl-liebig`, rather than replacing analytical USL/Liebig modeling.

### `py-spy` / `perf`
Low-overhead sampling profilers locating hot CPU functions inside a running process. Excels at single-node micro-optimization, whereas `amdahl-liebig` diagnoses macro-level contention, coherency, and socio-technical bottlenecks (`token_quota`, `review`).

## 10-Dimension Competitive Comparison Matrix

| Dimension | `amdahl-liebig` | `SciPy` Notebooks | `PyMC` | `Grafana` / `Datadog` | `py-spy` / `perf` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Primary Role** | Multi-model bottleneck suite | General scientific math | Bayesian inference | Live APM & telemetry | CPU sampling profiler |
| **2. USL `N_max` Fit (`alpha`, `beta`)** | **Yes** (built-in CLI + MCP) | Manual `curve_fit` | Custom model | No | No |
| **3. Liebig Limiting Resource** | **Yes** (`cpu`/`io`/`token`/`review`) | Manual | Manual | Dashboards only | No |
| **4. S-Curve Plateau Detection** | **Yes** (`detect_plateau`) | Manual | Custom model | No | No |
| **5. Debye File-Contention Heat** | **Yes** (edit-event thermal) | No | No | No | No |
| **6. Runtime Dependencies** | **0 (Python + Safe Rust)** | NumPy/SciPy | NumPy/PyTensor | Agents / SaaS | Native binary |
| **7. Live Telemetry Collection** | No (takes measured points) | No | No | **Yes** | **Yes** (CPU stacks) |
| **8. Bayesian Credible Intervals** | No (point estimate) | Via bootstrap | **Yes** (MCMC) | No | No |
| **9. Native `stdio` MCP Server** | **Yes** (6 tools, `<=8000c`) | No | No | External | No |
| **10. Rust Acceleration** | **Yes** (`#![forbid(unsafe_code)]`) | C/Fortran | C/PyTensor | Go/SaaS | Rust/C |

## When Competitors Are Strictly Superior

Choose a specialized tool instead of `amdahl-liebig` when your workflow needs live collection or custom statistics:

- **Live production metrics collection, alerting, and distributed tracing:** Choose **`Grafana` / `Prometheus`** or **`Datadog`**.
- **Single-process CPU flamegraphs and function-level hotspots:** Choose **`py-spy`** or **`perf`**.
- **Bayesian posterior uncertainty intervals over noisy USL benchmarks:** Choose **`PyMC`**.
- **Custom multi-variable regression and interactive plotting:** Use **`SciPy`** / `matplotlib` notebooks.

## Verified Primary Sources

1. Universal Scalability Law (`Graphium Labs`) — `https://graphiumlabs.com/`
2. USL Peak Efficiency & Retrograde Scaling (`Choreo Labs`) — `https://choreolabs.com/`
3. Amdahl vs USL Contention/Coherency (`High Scalability`) — `https://highscalability.com/`
4. Little's Law & Queueing Theory (`The Morning Paper`) — `https://blog.acolyer.org/`
5. USL Modeling Research (`arXiv`) — `https://arxiv.org/`
6. `PyMC` Probabilistic Programming — `https://github.com/pymc-devs/pymc`

## Detailed Evaluation Rubric

| Axis | `amdahl-liebig` | `SciPy` | `PyMC` | `Grafana` / `Datadog` |
| :--- | :--- | :--- | :--- | :--- |
| **Install Footprint** | **Kilobytes (0 deps)** | Hundreds of MB | Hundreds of MB | Server / SaaS |
| **Time to First `N_max`** | **Seconds (1 CLI cmd)** | Minutes (code) | Minutes (sampling) | N/A (manual) |
| **Socio-Technical Staves** | **Native (`token_quota`, `review`)** | Manual | Manual | Rare |
| **Agent / MCP Readiness** | **6 tools (`<=8000c`)** | None | None | External |
| **Zero-Egress Offline** | **Yes** | Yes | Yes | SaaS = No |
| **Determinism** | **Bit-identical** | Deterministic | Seeded MCMC | Streaming |

## Complementary Performance Engineering Workflow

1. **Collect Measurements (`Grafana` / `Datadog` / benchmarks):** Capture `(N, throughput)` sweeps across concurrency levels and resource utilization snapshots.
2. **Locate Micro-Hotspots (`py-spy` / `perf`):** Fix obvious single-thread CPU bottlenecks before scaling out.
3. **Diagnose Macro Limits (`amdahl-liebig`):** Fit `scalability_fit_usl` to find `N_max`, rank scarce staves with `scalability_liebig_minimum`, spot edit contention with `scalability_debye_heat`, and halt diminishing-return sprints with `detect_plateau()`.

## Risk & Limitation Summary

- **Needs real measured inputs:** Garbage-in/garbage-out applies when fitting USL from fewer than 4 concurrency points.
- **No live tracing:** Consumes summary measurements rather than attaching instrumentation agents to production services.
- **Analytical simplification:** Real systems experience step-function phase transitions (e.g., cache eviction cliffs) not captured by smooth USL curves alone.

## Frequently Asked Questions

- **What is `N_max`?** The concurrency level where throughput peaks under Gunther's Universal Scalability Law; adding workers beyond `N_max` lowers throughput.
- **Why include `token_quota` and `review` in Liebig?** AI-assisted engineering teams routinely hit LLM quota or human PR-review limits long before saturating CPU or memory.
- **Does `amdahl-liebig` require Rust?** No—pure Python executes identically when the optional Rust worker is absent.
- **Why cap MCP output at `8,000` chars?** Standard coding-agent CLI harnesses silently truncate hook and tool outputs past ~8 KB.

## Sign-Off Criteria

- Confirm `amdahl-liebig usl`, `liebig`, and `thermal` commands execute cleanly.
- Confirm zero third-party runtime dependencies in `pyproject.toml`.
- Confirm `rust/` enforces `#![forbid(unsafe_code)]`.
- Confirm `MAX_MCP_CHARS = 8000` holds across all 6 MCP tools.
- Confirm all cited URLs remain accurate each release cycle.
- Re-run `pytest -q --repos amdahl-liebig` after any doc edit.

## Additional Adoption Notes

- Run `scalability_debye_heat` periodically to split high-contention files before dispatching parallel agents.
- Re-fit `scalability_fit_usl` after major lock/architecture changes to track shifts in `alpha` and `beta`.
- Use `detect_plateau()` in sprint planning to avoid pouring effort into flat S-curve tails.
- Keep confidential production throughput data out of committed example fixtures.
- Archive benchmark points alongside `(alpha, beta, N_max)` verdicts for release-over-release comparisons.
- Check Python compatibility and Rust parity tests before every minor release.
- Pair `scalability_report` with human engineering review when prioritizing infrastructure upgrades.
- Document omitted resources explicitly so `limiting_resource` stays accurately scoped.
- Keep cold CLI startup fast for interactive capacity planning.
- Maintain strict local-first, zero-egress execution posture.

## Review & Benchmarking Checklist

- Re-run `amdahl-liebig usl`, `liebig`, and `thermal` before tagging new releases.
- Validate USL fits on both sublinear (`beta = 0`) and retrograde (`beta > 0`) curves.
- Verify `limiting_resource` changes accurately when the scarcest stave is upgraded.
- Confirm `detect_plateau()` prevents over-investing past diminishing returns.
- Confirm `scalability_debye_heat` flags multi-agent merge-conflict hotspots early.
- Keep all cited URLs (`graphiumlabs.com`, `choreolabs.com`, `highscalability.com`, `pymc`) current.
- Re-run `pytest -q --repos amdahl-liebig` after doc updates.
- Confirm `MAX_MCP_CHARS = 8000` holds under worst-case multi-model outputs.
- Verify Rust/Python numerical parity across all 6 MCP tools.
- Keep zero confidential production telemetry in committed fixtures.
- Track Python compatibility on every minor release.
- Maintain strict local-first, zero-egress execution posture.
- Document any future statistical models alongside clear assumptions.
- Compare `N_max` predictions against real production load-test inflection points.
- Re-verify `README.md` CLI examples after any flag updates.
