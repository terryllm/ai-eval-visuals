"""Honest, decision-ready evaluation charts for classification models.

Design rules built in (see ../references): metric on position, one accent colour for the
focal element and grey for context, direct labels, light grids, reference lines (chance,
base rate, overall), uncertainty where comparisons are made, takeaway titles left to the caller.

Requires: numpy, pandas, matplotlib, scikit-learn; statsmodels for LOWESS (optional).

Every plot function returns the matplotlib Figure; save it with `save(fig, path)`.
"""
from __future__ import annotations

from typing import Callable, Mapping, Sequence

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (average_precision_score, confusion_matrix, precision_recall_curve,
                             roc_auc_score, roc_curve)

# ----------------------------------------------------------------------------- style
ACCENT = "#2878d6"      # our model / focal element (blue)
ALERT = "#eb6834"       # risk, weakness, operating point (orange) - colour-blind safe with blue
GOOD = "#1aaa78"
GREY = "#86867f"        # context
LIGHT = "#c8c8bc"       # reference lines, minor context
INK = "#4a4a4a"


def set_style(font_size: int = 11) -> None:
    """Clean house style: no top/right spines, light grid, no tick marks, left-aligned titles."""
    mpl.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.size": font_size, "axes.titlesize": font_size + 1, "axes.titlelocation": "left",
        "axes.titlecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.edgecolor": "#dcdcd4", "axes.grid": True, "grid.color": "#e6e6de",
        "grid.linewidth": 0.8, "axes.axisbelow": True, "legend.frameon": False,
        "xtick.major.size": 0, "ytick.major.size": 0,
    })


def save(fig: plt.Figure, path: str) -> None:
    fig.savefig(path)
    plt.close(fig)


def _pct_axis(ax, axis="y"):
    fmt = mpl.ticker.PercentFormatter(1.0, decimals=0)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


# ----------------------------------------------------------------------------- helpers
def bootstrap_ci(y_true, scores, metric: Callable = roc_auc_score, n: int = 1000,
                 groups: Sequence | None = None, seed: int = 42, alpha: float = 0.05):
    """Percentile bootstrap CI for any metric(y_true, scores).

    Pass `groups` (e.g. user id) to resample whole groups when rows are clustered.
    Returns (point_estimate, low, high).
    """
    y, s = np.asarray(y_true), np.asarray(scores)
    rng = np.random.default_rng(seed)
    point = metric(y, s)
    vals = []
    if groups is None:
        idx = np.arange(len(y))
        for _ in range(n):
            b = rng.choice(idx, len(idx), replace=True)
            if len(np.unique(y[b])) < 2:
                continue
            vals.append(metric(y[b], s[b]))
    else:
        g = np.asarray(groups)
        uniq = np.unique(g)
        pos = {u: np.flatnonzero(g == u) for u in uniq}
        for _ in range(n):
            b = np.concatenate([pos[u] for u in rng.choice(uniq, len(uniq), replace=True)])
            if len(np.unique(y[b])) < 2:
                continue
            vals.append(metric(y[b], s[b]))
    lo, hi = np.percentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(point), float(lo), float(hi)


def best_fbeta_threshold(y_true, scores, beta: float = 0.5, grid=np.arange(0.05, 0.96, 0.01)):
    """Threshold maximising F-beta. beta < 1 weights precision (false alarms cost more),
    beta > 1 weights recall (misses cost more). Choose it on VALIDATION data, never on test.
    Returns (threshold, DataFrame of threshold/precision/recall/fbeta)."""
    y, s = np.asarray(y_true), np.asarray(scores)
    rows = []
    for t in grid:
        f = s >= t
        tp = (f & (y == 1)).sum()
        p = tp / max(f.sum(), 1)
        r = tp / max((y == 1).sum(), 1)
        fb = (1 + beta ** 2) * p * r / max(beta ** 2 * p + r, 1e-12)
        rows.append((round(float(t), 2), p, r, fb))
    df = pd.DataFrame(rows, columns=["threshold", "precision", "recall", "fbeta"])
    return float(df.loc[df.fbeta.idxmax(), "threshold"]), df


# ----------------------------------------------------------------------------- data diagnosis
def plot_class_balance(values: Sequence, title: str = "Class balance", figsize=(7, 3.5)):
    """Sorted, annotated count plot (largest first) with share labels."""
    counts = pd.Series(values).value_counts()
    fig, ax = plt.subplots(figsize=figsize)
    ax.barh(counts.index.astype(str)[::-1], counts.values[::-1], color=GREY, height=0.6)
    total = counts.sum()
    for i, v in enumerate(counts.values[::-1]):
        share = v / total
        ax.text(v, i, f"  {v:,} ({'<1%' if share < 0.01 else f'{share:.0%}'})", va="center")
    ax.set_xticks([]); ax.grid(False); ax.set_title(title)
    return fig


# ----------------------------------------------------------------------------- model comparison
def plot_model_comparison(y_true, models: Mapping, highlight: str | None = None,
                          metric: Callable = roc_auc_score, metric_name: str = "ROC-AUC",
                          n_boot: int = 500, title: str = "", figsize=(7.5, None)):
    """Dot plot with 95% bootstrap CIs, sorted; winner (or `highlight`) in accent colour.

    `models`: {name: scores} (CIs computed) or {name: (value, low, high)} (precomputed).
    """
    rows = []
    for name, v in models.items():
        if isinstance(v, tuple) and len(v) == 3:
            rows.append((name, *v))
        else:
            rows.append((name, *bootstrap_ci(y_true, v, metric, n=n_boot)))
    rows.sort(key=lambda r: r[1])
    best = highlight or rows[-1][0]
    fig, ax = plt.subplots(figsize=(figsize[0], figsize[1] or 1.2 + 0.55 * len(rows)))
    for i, (name, val, lo, hi) in enumerate(rows):
        focal = name == best
        col = ACCENT if focal else GREY
        ax.plot([lo, hi], [i, i], color=col, lw=3 if focal else 2, solid_capstyle="round")
        ax.scatter(val, i, s=150 if focal else 70, color=col, zorder=3, edgecolor="white", lw=1.5)
        ax.text(hi + (rows[-1][3] - rows[0][2]) * 0.03, i, f"{val:.3f}", va="center",
                fontweight="bold" if focal else None)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows]); ax.grid(axis="y", visible=False)
    span = rows[-1][3] - rows[0][2]
    ax.set_xlim(rows[0][2] - span * 0.1, rows[-1][3] + span * 0.25)
    ax.set_xlabel(f"{metric_name} (dot) with 95% bootstrap interval (line)")
    ax.set_title(title)
    return fig


# ----------------------------------------------------------------------------- ROC / PR
def plot_roc_pr(y_true, models: Mapping, highlight: str | None = None, threshold: float | None = None,
                figsize=(11, 4.4)):
    """ROC (with chance line) and PR (with base-rate line) side by side.
    The highlighted model (default: first) is drawn in the accent colour, others grey.
    If `threshold` is given, the highlighted model's operating point is marked."""
    y = np.asarray(y_true)
    names = list(models)
    focal = highlight or names[0]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=figsize)
    for name in [n for n in names if n != focal] + [focal]:
        s = np.asarray(models[name])
        fpr, tpr, _ = roc_curve(y, s); pr, rc, _ = precision_recall_curve(y, s)
        is_f = name == focal
        kw = dict(color=ACCENT if is_f else LIGHT, lw=3 if is_f else 1.8, zorder=3 if is_f else 2)
        a1.plot(fpr, tpr, label=f"{name}  {roc_auc_score(y, s):.3f}", **kw)
        a2.plot(rc, pr, label=f"{name}  {average_precision_score(y, s):.3f}", **kw)
    a1.plot([0, 1], [0, 1], "--", color=LIGHT, lw=1); a1.text(0.6, 0.52, "chance", rotation=38, color=GREY)
    base = y.mean()
    a2.axhline(base, ls="--", color=LIGHT, lw=1); a2.text(0.99, base + 0.02, f"base rate {base:.0%}", ha="right", color=GREY)
    if threshold is not None:
        s = np.asarray(models[focal]); f = s >= threshold
        tp = (f & (y == 1)).sum(); prec = tp / max(f.sum(), 1); rec = tp / (y == 1).sum()
        fpr_t = (f & (y == 0)).sum() / (y == 0).sum()
        a1.scatter(fpr_t, rec, s=90, color=ALERT, zorder=5, edgecolor="white")
        a2.scatter(rec, prec, s=90, color=ALERT, zorder=5, edgecolor="white")
        a2.annotate(f"t = {threshold}\n{prec:.0%} precision, {rec:.0%} recall", (rec, prec),
                    xytext=(-12, -36), textcoords="offset points", ha="right", color=ALERT, fontweight="bold")
    for a in (a1, a2):
        a.set_xlim(0, 1); a.set_ylim(0, 1.03); a.legend(loc="lower right" if a is a1 else "upper right", fontsize=9)
    a1.set(xlabel="False-positive rate", ylabel="True-positive rate (recall)", title="ROC curve (legend: AUC)")
    a2.set(xlabel="Recall", ylabel="Precision", title="Precision–recall curve (legend: average precision)")
    fig.tight_layout()
    return fig


# ----------------------------------------------------------------------------- confusion / threshold
def plot_confusion(y_true, y_pred, labels=(1, 0), names=("Positive", "Negative"),
                   subtitle: str = "", figsize=(5.4, 4.4)):
    """Confusion matrix with counts AND row percentages (rows = actual, sum to 100%)."""
    cm = confusion_matrix(y_true, y_pred, labels=list(labels))
    fig, ax = plt.subplots(figsize=figsize)
    im = ax.imshow(cm, cmap="Blues", vmin=0)
    for (i, j), n in np.ndenumerate(cm):
        dark = n > cm.max() * 0.6
        ax.text(j, i - 0.08, f"{n:,}", ha="center", va="center", fontsize=16, fontweight="bold",
                color="white" if dark else "black")
        ax.text(j, i + 0.22, f"{n / max(cm[i].sum(), 1):.0%} of row", ha="center", va="center",
                fontsize=9, color="white" if dark else INK)
    ax.set_xticks(range(len(labels)), [f"Predicted\n{n}" for n in names]); ax.xaxis.tick_top()
    ax.set_yticks(range(len(labels)), [f"Actual\n{n}" for n in names]); ax.grid(False)
    if subtitle:
        ax.set_xlabel(subtitle)
    cb = fig.colorbar(im, ax=ax, fraction=0.046); cb.outline.set_visible(False)
    return fig


def plot_threshold_tradeoff(y_true, scores, chosen: float | None = None, rule: str = "",
                            grid=np.arange(0.05, 0.96, 0.01), figsize=(7.5, 4.2)):
    """Precision and recall vs threshold; marks the chosen threshold and states the rule."""
    y, s = np.asarray(y_true), np.asarray(scores)
    P = [((s >= t) & (y == 1)).sum() / max((s >= t).sum(), 1) for t in grid]
    R = [((s >= t) & (y == 1)).sum() / max((y == 1).sum(), 1) for t in grid]
    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(grid, P, color=ACCENT, lw=2.5); ax.plot(grid, R, color=ALERT, lw=2.5)
    ax.text(grid[-1] + 0.01, P[-1], "Precision", color=ACCENT, va="center")
    ax.text(grid[-1] + 0.01, R[-1], "Recall", color=ALERT, va="center")
    if chosen is not None:
        f = s >= chosen; tp = (f & (y == 1)).sum()
        p, r = tp / max(f.sum(), 1), tp / max((y == 1).sum(), 1)
        ax.axvline(chosen, color=INK, lw=1.2)
        ax.scatter([chosen, chosen], [p, r], color=[ACCENT, ALERT], s=70, zorder=3, edgecolor="white")
        hi_, lo_ = (p, r) if p >= r else (r, p)
        sep = max(0.0, 0.07 - (hi_ - lo_)) / 2          # push labels apart when the curves are close
        ax.text(chosen + 0.015, hi_ + 0.03 + sep, f"{hi_:.0%}", fontweight="bold", color=ACCENT if hi_ == p else ALERT)
        ax.text(chosen + 0.015, lo_ - 0.06 - sep, f"{lo_:.0%}", fontweight="bold", color=ALERT if hi_ == p else ACCENT)
        ax.text(chosen - 0.015, 0.04, f"threshold {chosen}" + (f"\n{rule}" if rule else ""), ha="right", color=INK, fontsize=9)
    _pct_axis(ax); ax.set_ylim(0, 1.05); ax.set_xlim(grid[0], grid[-1] + 0.14)
    ax.set_xlabel("Risk threshold for flagging a case")
    return fig


# ----------------------------------------------------------------------------- learning / tuning
def plot_learning_curve(sizes, train_scores, val_scores, metric_name="ROC-AUC", figsize=(7, 4.2)):
    """Training vs validation by training-set size. Scores: arrays shaped (n_sizes, n_repeats)."""
    sizes = np.asarray(sizes); tr = np.atleast_2d(np.asarray(train_scores)); va = np.atleast_2d(np.asarray(val_scores))
    if tr.shape[0] != len(sizes):
        tr, va = tr.T, va.T
    fig, ax = plt.subplots(figsize=figsize)
    for arr, col, ls, lab in [(tr, GREY, "--", "Training"), (va, ACCENT, "-", "Validation")]:
        m = arr.mean(1)
        ax.fill_between(sizes, arr.min(1), arr.max(1), color=col, alpha=0.15, lw=0)
        ax.plot(sizes, m, ls, color=col, lw=2.5, marker="o", mec="white")
        ax.text(sizes[-1], m[-1], f"  {lab} {m[-1]:.3f}", va="center", color=col if col == ACCENT else INK)
    gap = (tr.mean(1) - va.mean(1)).mean()
    k = len(sizes) // 2
    ax.annotate("", xy=(sizes[k], va.mean(1)[k]), xytext=(sizes[k], tr.mean(1)[k]), arrowprops=dict(arrowstyle="<->", color=INK))
    ax.text(sizes[k], (va.mean(1)[k] + tr.mean(1)[k]) / 2, f"  gap ≈ {gap:.2f}", va="center")
    ax.set_xlim(sizes.min() * 0.9 if sizes.min() > 0 else 0, sizes.max() * 1.25)
    ax.set_xlabel("Training examples (band = min–max over repeats)"); ax.set_ylabel(metric_name)
    return fig


def plot_param_heatmap(grid: pd.DataFrame, chosen=None, metric_name="Validation AUC", fmt="{:.3f}", figsize=(5.5, 4.2)):
    """Hyper-parameter grid (rows × columns) with values printed; `chosen`=(row_label, col_label) enclosed."""
    fig, ax = plt.subplots(figsize=figsize)
    v = grid.values.astype(float)
    im = ax.imshow(v, cmap="Blues", vmin=v.min() - (v.max() - v.min()) * 0.3, vmax=v.max(), aspect="auto")
    for (i, j), x in np.ndenumerate(v):
        ax.text(j, i, fmt.format(x), ha="center", va="center", color="white" if x > np.percentile(v, 60) else "black",
                fontweight="bold" if chosen is not None and (grid.index[i], grid.columns[j]) == tuple(chosen) else None)
    if chosen is not None:
        i, j = list(grid.index).index(chosen[0]), list(grid.columns).index(chosen[1])
        ax.add_patch(plt.Rectangle((j - 0.47, i - 0.47), 0.94, 0.94, fill=False, lw=3, color="black"))
    ax.set_xticks(range(grid.shape[1]), grid.columns); ax.set_yticks(range(grid.shape[0]), grid.index)
    ax.set_xlabel(grid.columns.name or ""); ax.set_ylabel(grid.index.name or ""); ax.grid(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.046); cb.outline.set_visible(False); cb.set_label(metric_name)
    return fig


# ----------------------------------------------------------------------------- segments
def plot_segment_performance(y_true, scores, segments, metric: Callable = roc_auc_score,
                             metric_name="ROC-AUC", min_n: int = 50, weak_share: float = 0.10,
                             figsize=(8.5, None)):
    """Metric per segment on position, bubble area = segment size, dashed overall line.
    Segments below the overall metric with >= `weak_share` of rows are highlighted as weak."""
    df = pd.DataFrame(dict(y=np.asarray(y_true), s=np.asarray(scores), g=np.asarray(segments)))
    overall = metric(df.y, df.s)
    rows = []
    for g, d in df.groupby("g"):
        if len(d) < min_n or d.y.nunique() < 2:
            continue
        rows.append((str(g), len(d), d.y.mean(), metric(d.y, d.s)))
    rows.sort(key=lambda r: r[3])
    h = figsize[1] or 1.2 + 0.5 * len(rows)
    fig, ax = plt.subplots(figsize=(figsize[0], h))
    n_tot = len(df)
    for i, (g, n, rate, m) in enumerate(rows):
        weak = m < overall and n / n_tot >= weak_share
        size = max(n / n_tot * 2500, 30)
        ax.scatter(m, i, s=size, color=ALERT if weak else ACCENT, alpha=0.9, zorder=3)
        ax.annotate(f"{m:.2f}", (m, i), xytext=(np.sqrt(size) / 2 + 4, 0), textcoords="offset points",
                    va="center", fontweight="bold" if weak else None, fontsize=10)
    ax.set_yticks(range(len(rows)), [f"{g} · n={n:,} · {rate:.0%} positive" for g, n, rate, _ in rows])
    ax.axvline(overall, ls="--", color=INK, lw=1); ax.text(overall, len(rows) - 0.4, f" overall {overall:.2f}", fontsize=9)
    ax.grid(axis="y", visible=False); ax.set_ylim(-0.7, len(rows) - 0.2)
    ax.set_xlabel(f"{metric_name} by segment (bubble area = share of cases; orange = weak, high-volume)")
    return fig


# ----------------------------------------------------------------------------- calibration / drift
def plot_calibration(y_true, scores, n_bins: int = 10, figsize=(5.2, 5)):
    """Reliability diagram by score decile, diagonal = perfect calibration, zones labelled."""
    df = pd.DataFrame(dict(y=np.asarray(y_true), s=np.asarray(scores)))
    df["bin"] = pd.qcut(df.s, n_bins, labels=False, duplicates="drop")
    rel = df.groupby("bin").mean()
    fig, ax = plt.subplots(figsize=figsize)
    ax.fill_between([0, 1], [0, 1], [1, 1], color=ALERT, alpha=0.06)
    ax.plot([0, 1], [0, 1], "--", color=LIGHT)
    ax.plot(rel.s, rel.y, "-o", color=ACCENT, lw=2.5, mec="white", ms=7)
    ax.text(0.04, 0.9, "above the line = model under-predicts", color=INK, fontsize=9)
    ax.text(0.55, 0.08, "below = over-predicts", color=INK, fontsize=9)
    _pct_axis(ax); _pct_axis(ax, "x"); ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_xlabel("Predicted probability (decile mean)"); ax.set_ylabel("Observed rate")
    ax.set_title(f"Mean predicted {df.s.mean():.0%} vs observed {df.y.mean():.0%}")
    return fig


def plot_drift(y_true, scores, periods, figsize=(8, 4)):
    """Observed (solid) vs mean predicted (dashed) rate per period, gap shaded."""
    df = pd.DataFrame(dict(y=np.asarray(y_true), s=np.asarray(scores), p=np.asarray(periods)))
    g = df.groupby("p")[["y", "s"]].mean()
    x = np.arange(len(g))
    fig, ax = plt.subplots(figsize=figsize)
    ax.fill_between(x, g.s, g.y, color=ALERT, alpha=0.1)
    ax.plot(x, g.y, "-o", color=ALERT, lw=2.5, mec="white", ms=7)
    ax.plot(x, g.s, "--o", color=ACCENT, lw=2.5, mec="white", ms=7)
    ax.text(x[-1] + 0.15, g.y.iloc[-1], f"Observed {g.y.iloc[-1]:.0%}", va="center", fontweight="bold")
    ax.text(x[-1] + 0.15, g.s.iloc[-1], f"Predicted {g.s.iloc[-1]:.0%}", va="center", color=ACCENT)
    ax.set_xticks(x, [str(p) for p in g.index], rotation=0 if len(x) <= 12 else 45)
    _pct_axis(ax); ax.set_ylim(0, max(g.y.max(), g.s.max()) * 1.3); ax.set_xlim(-0.3, len(x) + 1)
    ax.set_xlabel("Period")
    return fig


# ----------------------------------------------------------------------------- leakage waterfall
def plot_leakage_waterfall(steps: Mapping[str, float], metric_name="ROC-AUC on held-out data", figsize=(9.5, 4.4)):
    """Step dot chart from a naive score down to the honest one. `steps` is ordered:
    {"Naive (all columns)": 1.0, "- status field": 0.95, ..., "Time split (honest)": 0.84}."""
    labels, v = list(steps), np.array(list(steps.values()), dtype=float)
    fig, ax = plt.subplots(figsize=figsize)
    for i in range(len(v)):
        last = i == len(v) - 1
        if i < len(v) - 1:
            ax.plot([i, i + 0.6, i + 0.6], [v[i], v[i], v[i + 1]], color=LIGHT, lw=3, zorder=1)
            ax.plot([i + 0.6, i + 1], [v[i + 1], v[i + 1]], color=LIGHT, lw=3, zorder=1)
            ax.text(i + 0.65, (v[i] + v[i + 1]) / 2, f"−{v[i] - v[i + 1]:.3f}", va="center", fontsize=9, color=INK)
        ax.scatter(i, v[i], s=220 if last else 90, color=ACCENT if last else GREY, zorder=3, edgecolor="white")
        ax.text(i, v[i] - 0.03, f"{v[i]:.3f}", ha="center", va="top", fontsize=13 if last else 10,
                fontweight="bold" if last else None)
    x0 = len(v) - 0.55
    ax.plot([x0, x0 + 0.07, x0 + 0.07, x0], [v[0], v[0], v[-1], v[-1]], color=INK, lw=1)
    ax.text(x0 + 0.15, (v[0] + v[-1]) / 2, f"{v[0] - v[-1]:.2f} of the score\nwas not real", va="center")
    ax.text(-0.4, 0.51, "0.5 = random guessing", color=GREY, fontsize=9)
    ax.set_xticks(range(len(v)), labels); ax.set_ylim(0.5, max(1.03, v.max() + 0.03)); ax.set_xlim(-0.5, len(v) + 0.6)
    ax.grid(axis="x", visible=False); ax.set_ylabel(metric_name)
    return fig


# ----------------------------------------------------------------------------- explanations
def plot_shap_importance(shap_values: pd.DataFrame, top: int = 10, names: Mapping | None = None, figsize=(6.5, 4.5)):
    """Mean |SHAP| bars, sorted; `shap_values` is a DataFrame (rows = cases, columns = features)."""
    imp = shap_values.abs().mean().sort_values(ascending=False).head(top)[::-1]
    fig, ax = plt.subplots(figsize=figsize)
    ax.barh([(names or {}).get(k, k) for k in imp.index], imp.values, color=ACCENT, height=0.6)
    for i, v in enumerate(imp.values):
        ax.text(v, i, f"  {v:.2f}", va="center")
    ax.set_xticks([]); ax.grid(False); ax.set_xlim(0, imp.max() * 1.2)
    ax.set_title(f"Average impact on prediction (mean |SHAP|, n = {len(shap_values):,})")
    return fig


def plot_shap_dependence(x, shap, feature_name: str, frac: float = 0.25, clip_quantile: float = 0.99, figsize=(6, 4.2)):
    """SHAP value vs feature value: transparent points, LOWESS trend (if statsmodels), zero line."""
    x, shap = np.asarray(x, dtype=float), np.asarray(shap, dtype=float)
    keep = x <= np.quantile(x, clip_quantile)
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(x[keep], shap[keep], s=6, alpha=0.25, color=ACCENT, lw=0)
    ax.axhline(0, color=LIGHT, lw=1.2)
    try:
        from statsmodels.nonparametric.smoothers_lowess import lowess
        sm = lowess(shap[keep], x[keep], frac=frac)
        ax.plot(sm[:, 0], sm[:, 1], color="black", lw=2.5, label=f"LOWESS (frac = {frac})")
        ax.legend(loc="lower right")
    except ImportError:
        pass
    ax.set_xlabel(f"{feature_name} (top {100 * (1 - clip_quantile):.0f}% clipped)")
    ax.set_ylabel("SHAP value (above 0 raises the prediction)")
    return fig
