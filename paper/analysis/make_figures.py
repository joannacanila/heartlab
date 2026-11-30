"""
Figures for the HEARTLAB research paper (no file names appear inside any figure).

Every data figure is computed from data/raw/HEARTLAB_1998_CDC_CHD_dataset.csv through the
project's own modules (src/). Figures 1 and 2 are schematic diagrams drawn from the model
specification and the code structure; they contain no data.

    python -m paper.analysis.make_figures          # run from the HEARTLAB root
Writes paper/figures/figure_XX_*.png (300 dpi) and .pdf (vector).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from scipy import stats

from src.engine import HeartLabEngine
from src import data_processing as dp
from src.model import summarize, diagnostics
from src import sensitivity_analysis as sa

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "paper" / "figures"

# ------------------------------------------------------------------ visual system
INK = "#1f2328"        # text, primary marks
MUTED = "#6e7681"      # secondary text, reference lines
LIGHT = "#d0d7de"      # grid, box outlines
BLUE = "#2f5f8a"       # primary data colour
RED = "#a8473a"        # highlighted / flagged
SAND = "#b8862e"       # assumption (used only for the assumed elasticity)
FILL = "#eef2f6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.edgecolor": MUTED, "axes.linewidth": 0.6, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
    "axes.titleweight": "normal", "axes.titlepad": 6, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.03, "pdf.fonttype": 42,
})
LABEL = {"smoking": "Current smoking (% of adults)", "obesity": "Obesity, BMI ≥ 30 (% of adults)",
         "inactivity": "No leisure-time exercise (% of adults)",
         "fruit_veg": "< 5 fruit & vegetable servings/day (% of adults)"}
SHORT = {"smoking": "Smoking (X₁)", "obesity": "Obesity (X₂)", "inactivity": "Inactivity (X₃)",
         "fruit_veg": "Low fruit/veg (X₄)"}
YLAB = "CHD deaths per 100,000 (age-adj., 35+)"


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}")
    plt.close(fig)


def grid(ax, axis="both"):
    ax.grid(axis=axis, color=LIGHT, lw=0.5)
    ax.set_axisbelow(True)


def box(ax, x, y, w, h, text, *, dashed=False, fc="white", ec=INK, bold=False, size=7.5, color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.012",
                                fc=fc, ec=ec, lw=0.8, ls=(0, (3, 2)) if dashed else "-"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=color,
            fontweight="bold" if bold else "normal", linespacing=1.35)


def arrow(ax, x0, y0, x1, y1, *, dashed=False, color=INK):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=0.8, color=color, mutation_scale=8,
                                ls=(0, (3, 2)) if dashed else "-", shrinkA=0, shrinkB=0))


# ------------------------------------------------------------------ Figure 1: conceptual model
def fig_conceptual(m):
    """Axes in inches (7.2 x 3.5) so box sizes and text sizes are controlled directly."""
    W, H = 7.2, 3.5
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    # --- policy scenario (left)
    ax.text(1.25, 3.38, "Cigarette-price scenario", ha="center", fontsize=7.6, color=MUTED)
    box(ax, 0.30, 2.62, 1.90, 0.52, "%ΔP  price increase\n(user input, 0–100%)", size=7.2)
    box(ax, 0.05, 1.45, 1.15, 0.78, "A  Demand\n%ΔQ = E_d · %ΔP\nE_d = −0.4 (sourced)\ncontext only", ec=BLUE,
        size=6.6, color=BLUE)
    box(ax, 1.30, 1.45, 1.15, 0.78, "B  Prevalence\n%ΔS = E_s · %ΔP\nE_s ∈ [−1, 0]\nassumption, default 0",
        ec=SAND, dashed=True, size=6.6, color="#7a5a1e")
    arrow(ax, 0.80, 2.62, 0.62, 2.23, color=BLUE)
    arrow(ax, 1.70, 2.62, 1.88, 2.23, color=SAND)
    # B -> X1 (component C)
    ax.plot([2.45, 2.62, 2.62], [1.84, 1.84, 3.00], color=SAND, lw=0.9)
    arrow(ax, 2.62, 3.00, 2.85, 3.00, color=SAND)
    ax.text(2.66, 2.30, "C  S′ = S(1 + %ΔS/100)", rotation=90, fontsize=6.3, color="#7a5a1e", va="center")
    # legend
    ly = 0.95
    for i, (col, ls, lab) in enumerate(((INK, "-", "textbook model (§14.3.6)"), (BLUE, "-", "sourced evidence"),
                                        (SAND, (0, (3, 2)), "assumption (user-set)"),
                                        (MUTED, (0, (3, 2)), "not modelled"))):
        y = ly - i * 0.2
        ax.plot([0.10, 0.40], [y, y], color=col, lw=0.9, ls=ls)
        ax.text(0.48, y, lab, va="center", fontsize=6.5, color=INK)
    # --- risk factors (middle)
    ax.text(3.75, 3.38, "Behavioural risk factors, % of adults (1998)", ha="center", fontsize=7.6, color=MUTED)
    rows = [("X₁  Current smoking", 3.00), ("X₂  Obesity (BMI ≥ 30)", 2.30),
            ("X₃  No leisure-time exercise", 1.60), ("X₄  < 5 fruit & veg servings/day", 0.90)]
    for i, (t, y) in enumerate(rows):
        box(ax, 2.85, y - 0.24, 1.80, 0.48, t, size=7.1)
        arrow(ax, 4.65, y, 5.05, 1.95)
        ax.text(4.80, y + (1.95 - y) * 0.38 + 0.07, f"β{'₁₂₃₄'[i]}", fontsize=6.8, color=MUTED, ha="center")
    # --- regression and outcome (right)
    box(ax, 5.05, 1.45, 0.95, 1.00, "OLS regression\n\nŶ = β̂₀ + Σ β̂ⱼXⱼ", fc=FILL, size=6.9)
    arrow(ax, 6.00, 1.95, 6.18, 1.95)
    box(ax, 6.18, 1.45, 0.98, 1.00, "Y\nCHD deaths per\n100,000, age-adj.,\n35+ (1998)", size=6.9)
    box(ax, 5.05, 0.42, 2.11, 0.62, "ε  unexplained between-state variation\n(age structure, income, access to\ncare, geography …)",
        dashed=True, ec=MUTED, color=MUTED, size=6.4)
    arrow(ax, 6.67, 1.04, 6.67, 1.45, dashed=True, color=MUTED)
    save(fig, "figure_01_conceptual_model")


# ------------------------------------------------------------------ Figure 3: computational workflow
def fig_workflow():
    W, H = 7.2, 2.35
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    steps = [
        ("1  Ingestion", "clean 51-row table", "header-row detection\ncolumn mapping\nstate-row filtering\nplausibility checks"),
        ("2  Estimation", "fitted model", "OLS fit\nt, F, CIs, HC3 SEs\nVIF, Breusch–Pagan,\nWhite, JB, Shapiro–Wilk"),
        ("3  Verification", "checked model", "normal-equation check\nR² and F identities\nleave-one-out (PRESS)\nsign plausibility"),
        ("4  Simulation", "scenario estimates", "scenario ΔŶ with CI\nprice chain A → B → C\nMonte Carlo\n(5,000 seeded draws)"),
        ("5  Sensitivity", "sensitivity grids", "one-at-a-time shifts\ntornado (±1 SD)\nprice × E_s grid"),
    ]
    w, gap = 1.30, 0.17
    x0 = (W - (5 * w + 4 * gap)) / 2
    for i, (t, out, body) in enumerate(steps):
        x = x0 + i * (w + gap)
        box(ax, x, 0.55, w, 1.65, "")
        ax.add_patch(FancyBboxPatch((x, 1.85), w, 0.35, boxstyle="square,pad=0", fc=FILL, ec=INK, lw=0.8))
        ax.text(x + w / 2, 2.025, t, ha="center", va="center", fontsize=7.4, fontweight="bold")
        ax.text(x + w / 2, 1.29, body, ha="center", va="center", fontsize=6.4, linespacing=1.45)
        ax.text(x + w / 2, 0.71, "output: " + out, ha="center", va="center", fontsize=6.0, color=MUTED, style="italic")
        if i < 4:
            arrow(ax, x + w, 1.37, x + w + gap, 1.37)
    ax.text(W / 2, 0.22, "One engine coordinates all five stages. The interactive interface sends inputs to this engine "
                         "and only displays the values it returns.", ha="center", fontsize=6.6, color=MUTED)
    save(fig, "figure_03_computational_workflow")


# ------------------------------------------------------------------ Figure 3: bivariate relationships
def fig_bivariate(data):
    fig, axes = plt.subplots(2, 2, figsize=(6.6, 4.6), sharey=True)
    y = data[dp.DEPENDENT]
    for ax, p, tag in zip(axes.flat, dp.PREDICTORS, "abcd"):
        x = data[p]
        r, pr = stats.pearsonr(x, y)
        ax.scatter(x, y, s=13, color=BLUE, alpha=0.8, lw=0, zorder=3)
        k = np.polyfit(x, y, 1)
        xs = np.linspace(x.min(), x.max(), 50)
        ax.plot(xs, np.polyval(k, xs), color=INK, lw=0.9, zorder=2)
        for st, off in (("NY", (3, 1)), ("AZ", (-4, 4)), ("AK", (4, -2))):
            row = data.loc[data["state"] == st].iloc[0]
            ax.annotate(st, (row[p], row[dp.DEPENDENT]), xytext=off, textcoords="offset points",
                        fontsize=6.3, color=MUTED, ha="left")
        ax.set_xlabel(LABEL[p])
        ptxt = "p < 0.001" if pr < 0.001 else f"p = {pr:.3f}"
        ax.set_title(f"({tag})  r = {r:.2f},  {ptxt}", fontsize=8, fontweight="normal")
        grid(ax)
    fig.supylabel(YLAB, fontsize=8.5, x=0.01)
    fig.tight_layout(h_pad=1.4, w_pad=1.2, rect=(0.02, 0, 1, 1))
    save(fig, "figure_02_bivariate_relationships")


# ------------------------------------------------------------------ Figure 4: coefficients
def fig_coefficients(m, data):
    s = summarize(m)
    co = [c for c in s["coefficients"] if c["term"] != "const"]
    sy = data[dp.DEPENDENT].std(ddof=1)
    tcrit = stats.t.ppf(0.975, m.result.df_resid)
    fig, ax = plt.subplots(figsize=(5.6, 2.35))
    for i, c in enumerate(reversed(co)):
        k = data[c["term"]].std(ddof=1) / sy
        est = c["estimate"] * k
        lo, hi = c["ci_low"] * k, c["ci_high"] * k
        hlo, hhi = (c["estimate"] - tcrit * c["hc3_std_error"]) * k, (c["estimate"] + tcrit * c["hc3_std_error"]) * k
        ax.plot([hlo, hhi], [i - 0.17, i - 0.17], color=MUTED, lw=1.4, solid_capstyle="butt")
        ax.plot([lo, hi], [i + 0.0, i + 0.0], color=BLUE, lw=2.2, solid_capstyle="butt")
        ax.plot(est, i, "o", ms=5, color=BLUE, mec="white", mew=0.6, zorder=3)
        ax.text(1.02, i, f"b = {c['estimate']:+.2f}".replace("-", "−") + f"   p = {c['p_value']:.3f}   p(HC3) = {c['hc3_p_value']:.3f}",
                transform=ax.get_yaxis_transform(), va="center", fontsize=7, color=INK)
    ax.axvline(0, color=MUTED, lw=0.7, ls=(0, (3, 2)))
    ax.set_yticks(range(len(co)), [SHORT[c["term"]] for c in reversed(co)])
    ax.set_xlabel("Standardized coefficient β* (SD of Y per SD of X)")
    ax.set_ylim(-0.6, len(co) - 0.4)
    grid(ax, "x")
    ax.plot([], [], color=BLUE, lw=2.2, label="95% CI, classical OLS")
    ax.plot([], [], color=MUTED, lw=1.4, label="95% CI, HC3 robust")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.27), ncol=2)
    save(fig, "figure_04_coefficients")


# ------------------------------------------------------------------ Figure 5: diagnostics
def fig_diagnostics(m):
    d = diagnostics(m)
    obs = d["observations"]
    fitted = np.array([o["fitted"] for o in obs]); observed = np.array([o["observed"] for o in obs])
    stud = np.array([o["studentized"] for o in obs]); lev = np.array([o["leverage"] for o in obs])
    cook = np.array([o["cooks_d"] for o in obs]); names = [o["state"] for o in obs]
    flag = np.array([o["influential"] or o["outlier"] or o["high_leverage"] for o in obs])
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.35))
    # (a) observed vs fitted
    ax = axes[0]
    lim = (190, 460)
    ax.plot(lim, lim, color=MUTED, lw=0.7, ls=(0, (3, 2)))
    ax.scatter(fitted[~flag], observed[~flag], s=11, color=BLUE, lw=0, alpha=0.85)
    ax.scatter(fitted[flag], observed[flag], s=13, color=RED, lw=0)
    for i in np.where(flag)[0]:
        ax.annotate(names[i], (fitted[i], observed[i]), xytext=(3, 1), textcoords="offset points", fontsize=6, color=RED)
    ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
    ax.set_xlabel("Fitted Ŷ"); ax.set_ylabel("Observed Y")
    ax.set_title("(a) Observed vs fitted", fontsize=8)
    grid(ax)
    # (b) Q-Q of externally studentized residuals
    ax = axes[1]
    osm, osr = stats.probplot(stud, dist=stats.t, sparams=(m.result.df_resid - 1,), fit=False)
    ax.plot([-3.5, 3.5], [-3.5, 3.5], color=MUTED, lw=0.7, ls=(0, (3, 2)))
    ax.scatter(osm, osr, s=10, color=BLUE, lw=0, alpha=0.85)
    ax.set_xlabel("Theoretical t quantiles"); ax.set_ylabel("Studentized residual")
    ax.set_title("(b) Residual Q–Q", fontsize=8)
    ax.text(0.04, 0.96, f"Shapiro–Wilk p = {d['shapiro_wilk']['p_value']:.2f}\nBreusch–Pagan p = {d['breusch_pagan']['p_value']:.2f}",
            transform=ax.transAxes, va="top", fontsize=6.4, color=MUTED)
    grid(ax)
    # (c) influence
    ax = axes[2]
    ax.axhline(2.5, color=MUTED, lw=0.6, ls=(0, (3, 2))); ax.axhline(-2.5, color=MUTED, lw=0.6, ls=(0, (3, 2)))
    ax.axvline(d["thresholds"]["leverage"], color=MUTED, lw=0.6, ls=(0, (3, 2)))
    ax.scatter(lev, stud, s=10 + 260 * cook, color=np.where(flag, RED, BLUE), alpha=0.75, lw=0)
    for i in np.where(flag)[0]:
        ax.annotate(names[i], (lev[i], stud[i]), xytext=(4, 1), textcoords="offset points", fontsize=6, color=RED)
    ax.set_xlabel("Leverage hᵢᵢ"); ax.set_ylabel("Studentized residual")
    ax.set_title("(c) Influence (area ∝ Cook's D)", fontsize=8)
    grid(ax)
    fig.tight_layout(w_pad=1.0)
    save(fig, "figure_05_diagnostics")


# ------------------------------------------------------------------ Figure 6: sensitivity
def fig_sensitivity(m, data, base):
    torn = sa.tornado(m, data, base)
    grid_df = sa.policy_grid(m, base)
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.55), gridspec_kw={"width_ratios": [1.05, 1]})
    ax = axes[0]
    yb = float(torn["baseline_yhat"].iloc[0])
    for i, r in enumerate(torn.itertuples()):
        y = len(torn) - 1 - i
        lo, hi = r.yhat_minus_1sd, r.yhat_plus_1sd
        ax.barh(y, hi - yb, left=yb, color=BLUE, height=0.55)
        ax.barh(y, lo - yb, left=yb, color="#9fb6cc", height=0.55)
        ax.text(max(lo, hi) + 1.5, y, f"{r.swing:.1f}", va="center", fontsize=7)
    ax.axvline(yb, color=INK, lw=0.7)
    ax.set_yticks(range(len(torn)), [SHORT[v] for v in reversed(torn["variable"].tolist())])
    ax.set_xlabel("Ŷ at state mean, deaths per 100,000")
    ax.set_title("(a) One-SD tornado", fontsize=8)
    ax.set_xlim(275, 350)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="predictor +1 SD"), Patch(color="#9fb6cc", label="predictor −1 SD")],
              loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=2, fontsize=6.4, handlelength=1.2)
    grid(ax, "x")
    ax = axes[1]
    shades = {-0.1: "#9fb6cc", -0.2: "#6f93b3", -0.3: "#466f96", -0.4: BLUE}
    g2 = grid_df[grid_df["prevalence_elasticity"] == -0.2]
    ax.fill_between(g2["price_increase_pct"], g2["delta_ci_low"], g2["delta_ci_high"], color="#6f93b3", alpha=0.18,
                    lw=0, label="95% CI, E_s = −0.2")
    for e, col in shades.items():
        g = grid_df[grid_df["prevalence_elasticity"] == e]
        ax.plot(g["price_increase_pct"], g["delta_yhat"], "-o", ms=2.6, lw=1.1, color=col,
                label=f"E_s = {e:g}".replace("-", "−"))
    ax.axhline(0, color=MUTED, lw=0.7)
    ax.text(51, 0.6, "E_s = 0", fontsize=6.4, color=MUTED, ha="right", va="bottom")
    ax.set_xlabel("Cigarette price increase %ΔP (%)")
    ax.set_ylabel("ΔŶ, deaths per 100,000")
    ax.set_title("(b) Price × assumed prevalence elasticity", fontsize=8)
    ax.legend(loc="lower left", fontsize=6.4, ncol=1)
    grid(ax)
    fig.tight_layout(w_pad=1.6)
    save(fig, "figure_06_sensitivity")


# ------------------------------------------------------------------ Figure 7: Monte Carlo
def fig_monte_carlo(eng):
    from src import simulation as sim
    m = eng.models["full"]
    base = eng.baseline("mean")
    rng = np.random.default_rng(sim.MC_SEED)
    betas = rng.multivariate_normal(m.params.values, m.cov.values, size=sim.MC_DRAWS)
    xb = m.design(base)
    s_new = base["smoking"] * (1 - 0.2 * 20 / 100)
    xs = m.design(dict(base, smoking=s_new))
    d1 = betas @ (xs - xb)
    es = rng.uniform(-0.4, 0.0, size=sim.MC_DRAWS)
    X = np.tile(m.design(base), (sim.MC_DRAWS, 1))
    X[:, 1] = base["smoking"] * (1 + es * 20 / 100)
    d2 = np.einsum("ij,ij->i", X - xb, betas)
    # identical to src.simulation.monte_carlo (same seed, same draw order): checked in paper_analysis
    mc1 = eng.simulate(price_increase_pct=20, prevalence_elasticity=-0.2)["monte_carlo"]
    mc2 = eng.simulate(price_increase_pct=20, prevalence_elasticity=-0.2, uncertainty_range=(-0.4, 0.0))["monte_carlo"]
    assert abs(d1.mean() - mc1["mean"]) < 1e-9 and abs(d2.mean() - mc2["mean"]) < 1e-9
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.2), sharey=True)
    bins = np.linspace(min(d1.min(), d2.min()) - 0.5, max(d1.max(), d2.max()) + 0.5, 70)
    for ax, d, mc, title in ((axes[0], d1, mc1, "(a) Coefficient uncertainty, E_s = −0.2"),
                             (axes[1], d2, mc2, "(b) Plus E_s ~ Uniform(−0.4, 0)")):
        ax.hist(d, bins=bins, color=BLUE, alpha=0.85, lw=0)
        q = mc["quantiles"]
        for v in (q["p2_5"], q["p97_5"]):
            ax.axvline(v, color=INK, lw=0.6, ls=(0, (3, 2)))
        ax.axvline(q["p50"], color=INK, lw=0.9)
        ax.axvline(0, color=RED, lw=0.8)
        ax.text(0.03, 0.95, (f"median {q['p50']:.2f}\n95% interval [{q['p2_5']:.2f}, {q['p97_5']:.2f}]\n").replace("-", "−")
                            + f"P(ΔŶ < 0) = {mc['prob_decrease']:.3f}",
                transform=ax.transAxes, va="top", fontsize=6.6,
                bbox=dict(fc="white", ec="none", alpha=0.9, pad=1.5))
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("ΔŶ for a 20% price rise, deaths per 100,000")
        grid(ax, "y")
    axes[0].set_ylabel("Draws (of 5,000)")
    fig.tight_layout(w_pad=1.0)
    save(fig, "figure_07_monte_carlo")


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    eng = HeartLabEngine()
    assert eng.load_default()
    m, data = eng.models["full"], eng.data
    base = eng.baseline("mean")
    fig_conceptual(m)
    fig_workflow()
    fig_bivariate(data)
    fig_coefficients(m, data)
    fig_diagnostics(m)
    fig_sensitivity(m, data, base)
    fig_monte_carlo(eng)
    print("figures written to", FIG.relative_to(ROOT))


if __name__ == "__main__":
    main()
