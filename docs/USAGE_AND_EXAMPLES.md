# Usage and Examples

## Python SDK

```python
from amdahl_liebig import analyze_scalability, fit_usl, solve_liebig_minimum

fit = fit_usl([(1, 120), (2, 224), (4, 396), (8, 588), (16, 642), (32, 510)])
print(fit.alpha, fit.beta, fit.n_max)

barrel = solve_liebig_minimum(
    {
        "cpu": (64.0, 2.0),
        "io": (1000.0, 50.0),
        "token_quota": (200000.0, 8000.0),
        "review_bandwidth": (12.0, 1.0),
    }
)
print(barrel.limiting_resource, barrel.max_units)
```

## CLI

```bash
amdahl-liebig usl --points "1:100,2:185,4:320,8:480,16:510,32:420"
amdahl-liebig liebig --resources "cpu=64:2,io=1000:50,token_quota=200000:8000,review=12:1"
amdahl-liebig thermal --events "src/core.py:35:980,src/db.py:22:450,src/cli.py:4:40"
```

## Runnable Examples
- `examples/01_usl_concurrency.py`
- `examples/02_liebig_and_plateau.py`
- `examples/03_thermal_and_audit.py`
