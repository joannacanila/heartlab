"""
Paper analysis for the HEARTLAB research paper.

Recomputes, from data/raw/HEARTLAB_1998_CDC_CHD_dataset.csv, every number quoted in
paper/research_paper.md, using the project's own modules (src/) and an independent
NumPy least-squares check. Writes paper/tables/*.csv and paper/analysis/paper_numbers.json.

    python -m paper.analysis.paper_analysis        # run from the HEARTLAB root
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from src.engine import HeartLabEngine
from src import data_processing as dp
from src.model import fit_ols, summarize, diagnostics
from src.validation import verify, loocv, loocv_bruteforce
from src import sensitivity_analysis as sa
from src import simulation as sim

ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "paper" / "tables"
OUT = ROOT / "paper" / "analysis" / "paper_numbers.json"


def independent_ols(df: pd.DataFrame) -> dict:
    """Plain NumPy OLS, no statsmodels: an independent check of the project's fit."""
    X = np.column_stack([np.ones(len(df))] + [df[p].to_numpy(float) for p in dp.PREDICTORS])
    y = df[dp.DEPENDENT].to_numpy(float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    n, k1 = X.shape
    s2 = e @ e / (n - k1)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    r2 = 1 - e @ e / np.sum((y - y.mean()) ** 2)
    return {"beta": beta.tolist(), "se": se.tolist(), "r2": float(r2),
            "p": (2 * stats.t.sf(np.abs(beta / se), n - k1)).tolist()}


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    eng = HeartLabEngine()
    assert eng.load_default(), "dataset failed to load"
    data = eng.data
    m = eng.models["full"]
    s = summarize(m)
    diag = diagnostics(m)
    ver = verify(m)
    cv = loocv(m)
    brute = loocv_bruteforce(m)
    hat_loo = np.array(list(cv["loo_residuals"].values()))
    ind = independent_ols(data)

    # --- scenarios quoted in the paper (all through the project's own engine)
    base = eng.baseline("mean")
    policy = eng.simulate(price_increase_pct=20, prevalence_elasticity=-0.2)
    policy_mc_range = eng.simulate(price_increase_pct=20, prevalence_elasticity=-0.2,
                                   uncertainty_range=(-0.4, 0.0))
    combined = eng.simulate(inputs={"obesity": 16.0}, price_increase_pct=20, prevalence_elasticity=-0.2)

    # --- robustness refit (paper-only analysis): drop jurisdictions flagged by Cook's D > 4/n
    flagged = [o["state"] for o in diag["observations"] if o["influential"]]
    robust_df = data[~data["state"].isin(flagged)]
    mr = fit_ols(robust_df, name="no_influential")
    sr = summarize(mr)
    rows = []
    for c_full, c_r in zip(s["coefficients"], sr["coefficients"]):
        rows.append({"term": c_full["term"],
                     "full_estimate": c_full["estimate"], "full_p": c_full["p_value"],
                     "refit_estimate": c_r["estimate"], "refit_p": c_r["p_value"],
                     "refit_ci_low": c_r["ci_low"], "refit_ci_high": c_r["ci_high"]})
    pd.DataFrame(rows).to_csv(TABLES / "robustness_refit_without_influential.csv", index=False)

    # --- paper tables
    desc = data[[dp.DEPENDENT, *dp.PREDICTORS]].describe().T
    desc.to_csv(TABLES / "descriptive_statistics.csv")
    pd.DataFrame(s["coefficients"]).to_csv(TABLES / "coefficients_full.csv", index=False)
    grid = sa.policy_grid(m, base)
    grid.to_csv(TABLES / "policy_grid.csv", index=False)
    torn = sa.tornado(m, data, base)
    torn.to_csv(TABLES / "tornado.csv", index=False)
    pd.DataFrame(ver).to_csv(TABLES / "verification.csv", index=False)
    pd.DataFrame(diag["observations"]).to_csv(TABLES / "observation_diagnostics.csv", index=False)

    out = {
        "n": int(len(data)),
        "states": sorted(data["state"].tolist()),
        "summary": s,
        "independent_numpy": ind,
        "max_abs_diff_beta_vs_numpy": float(np.max(np.abs(np.array(ind["beta"]) - m.params.values))),
        "diagnostics": {k: v for k, v in diag.items() if k != "observations"},
        "flagged": {
            "influential_cooks": [(o["state"], o["cooks_d"]) for o in diag["observations"] if o["influential"]],
            "outliers": [(o["state"], o["studentized"], o["observed"], o["fitted"])
                         for o in diag["observations"] if o["outlier"]],
            "high_leverage": [(o["state"], o["leverage"]) for o in diag["observations"] if o["high_leverage"]],
        },
        "verification": ver,
        "loocv": {k: v for k, v in cv.items() if k != "loo_residuals"},
        "loocv_hat_vs_bruteforce_max_diff": float(np.max(np.abs(hat_loo - brute))),
        "correlations": data[[dp.DEPENDENT, *dp.PREDICTORS]].corr().round(4).to_dict(),
        "baseline_mean": base,
        "policy_20_m02": {k: policy[k] for k in ("baseline", "scenario", "difference", "relative_change_pct", "policy")},
        "policy_20_m02_mc_coef_only": policy["monte_carlo"] | {"histogram": None},
        "policy_20_mc_es_uniform_m04_0": policy_mc_range["monte_carlo"] | {"histogram": None},
        "combined": {k: combined[k] for k in ("baseline", "scenario", "difference", "relative_change_pct", "inputs")},
        "robust_refit": {"dropped": flagged, "n": int(len(robust_df)), "r2": sr["r_squared"],
                         "adj_r2": sr["adj_r_squared"], "coefficients": rows},
        "tornado": torn.to_dict("records"),
    }
    OUT.write_text(json.dumps(out, indent=2, default=float))
    print(f"n={out['n']}  R2={s['r_squared']:.4f}  max|beta-numpy|={out['max_abs_diff_beta_vs_numpy']:.2e}  "
          f"LOO diff={out['loocv_hat_vs_bruteforce_max_diff']:.2e}  wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
