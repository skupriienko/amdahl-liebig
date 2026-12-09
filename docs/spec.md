# amdahl-liebig Specification (v1.0.0)

## 1. Scope
`amdahl-liebig` is a deterministic, zero-runtime-dependency Python + Pure Safe Rust library, CLI, and Stdio MCP server for concurrency scalability fitting, multi-resource bottleneck analysis, and codebase contention auditing.

## 2. Composed Models
1. **Amdahl's Law & Gunther Universal Scalability Law (#42):**
   - Formula: `C(N) = N / (1 + alpha*(N - 1) + beta*N*(N - 1))`
   - Deterministic 2-variable NNLS (`alpha >= 0`, `beta >= 0`) computing contention `alpha`, coherency penalty `beta`, retrograde ceiling `N_max = sqrt((1 - alpha) / beta)`, peak capacity `C_max`, Amdahl serial fraction `amdahl_alpha`, `R^2`, and `RMSE`.
   - Implemented 1:1 in Pure Safe Rust (`#![forbid(unsafe_code)]`, `amdahl-liebig-worker --worker`, hex-framed stdin/stdout) and Python fallback (`amdahl_liebig.rust_core.fallback`).
2. **Liebig's Law of the Minimum (#43):**
   - Multi-resource bottleneck solver across `cpu`, `io`, `token_quota`, `review_bandwidth`, or custom staves `(capacity, demand_per_unit)`.
3. **S-Curve Diminishing-Returns Plateau (#66):**
   - Normalized marginal-gain tracker along `(effort_x, outcome_y)` series returning `is_plateaued`, `saturation_ratio`, and `recommended_stop_x`.
4. **Debye Thermal Specific-Heat File Contention (#126):**
   - Models per-file touch saturation `(x / Theta_D)^3` below `Theta_D` and Dulong-Petit saturation above `Theta_D`, weighted by `1 + ln(1 + churn)`.
5. **Uniformitarian Architectural Creep (#68):**
   - Detects gradual cumulative complexity/coupling drift across chronological snapshots where no single step exceeds `spike_limit`.
6. **Critical-Period Early Lock-In (#94):**
   - Audits early-window API/schema lock-in ratio vs remaining plasticity.

## 3. Interfaces
- **Python SDK:** `fit_usl`, `fit_usl_python`, `predict_usl`, `solve_liebig_minimum`, `detect_plateau`, `score_debye_heat`, `detect_uniformitarian_creep`, `audit_critical_period`, `analyze_scalability`.
- **CLI (`amdahl-liebig`):** `usl`, `liebig`, `thermal`, `audit`, `mcp`.
- **MCP Server (`amdahl-liebig-mcp`):** Stdio JSON-RPC 2.0 with `MAX_MCP_CHARS = 8000` and 6 tools (`scalability_fit_usl`, `scalability_liebig_minimum`, `scalability_plateau`, `scalability_debye_heat`, `scalability_critical_period`, `scalability_report`).
