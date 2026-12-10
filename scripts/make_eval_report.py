"""Standard evaluation chart set from a predictions CSV.

Example:
    python make_eval_report.py preds.csv --y is_canceled --score risk \
        --other-scores baseline_score --segment market_segment --date arrival_date \
        --val-csv val_preds.csv --beta 0.5 --out eval_report/

Inputs
    csv            test-set predictions: one row per case
    --y            true label column (0/1)
    --score        main model's score column (probability or rank score)
    --other-scores optional competitor score columns, for comparison charts
    --segment      optional column for subgroup performance
    --date         optional date column for drift (grouped by month)
    --val-csv      optional validation predictions (same column names) used to CHOOSE the threshold;
                   without it the threshold is reported as chosen on test (flagged in the summary)
    --threshold    fixed operating threshold (overrides --val-csv choice)
    --beta         F-beta used to choose the threshold (0.5 = precision-weighted)

Outputs (in --out): 01_model_comparison.png (if competitors), 02_roc_pr.png, 03_confusion.png,
04_threshold.png, 05_segments.png, 06_calibration.png, 07_drift.png, summary.md
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_plots as ep  # noqa: E402


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("csv"); a.add_argument("--y", required=True); a.add_argument("--score", required=True)
    a.add_argument("--other-scores", nargs="*", default=[]); a.add_argument("--segment"); a.add_argument("--date")
    a.add_argument("--val-csv"); a.add_argument("--threshold", type=float); a.add_argument("--beta", type=float, default=0.5)
    a.add_argument("--name", default="Model"); a.add_argument("--out", default="eval_report")
    args = a.parse_args()

    ep.set_style()
    os.makedirs(args.out, exist_ok=True)
    df = pd.read_csv(args.csv)
    y, s = df[args.y].astype(int).values, df[args.score].values
    models = {args.name: s, **{c: df[c].values for c in args.other_scores}}
    out = lambda f: os.path.join(args.out, f)  # noqa: E731

    # threshold: fixed > chosen on validation > chosen on test (flagged)
    if args.threshold is not None:
        thr, how = args.threshold, "fixed by the user"
    elif args.val_csv:
        v = pd.read_csv(args.val_csv)
        thr, _ = ep.best_fbeta_threshold(v[args.y].astype(int), v[args.score], beta=args.beta)
        how = f"maximises F{args.beta:g} on validation"
    else:
        thr, _ = ep.best_fbeta_threshold(y, s, beta=args.beta)
        how = f"maximises F{args.beta:g} on THIS test set — optimistic; choose it on validation instead"

    auc, lo, hi = ep.bootstrap_ci(y, s, n=500)
    lines = [f"# Evaluation summary — {args.name}", "",
             f"- Cases: {len(y):,} · positive rate {y.mean():.1%}",
             f"- ROC-AUC {auc:.3f} (95% CI {lo:.3f}–{hi:.3f}) · average precision {average_precision_score(y, s):.3f} "
             f"(base rate {y.mean():.3f})"]

    if args.other_scores:
        ep.save(ep.plot_model_comparison(y, models, highlight=args.name), out("01_model_comparison.png"))
        for c in args.other_scores:
            lines.append(f"- {c}: ROC-AUC {roc_auc_score(y, df[c]):.3f}")
    ep.save(ep.plot_roc_pr(y, models, highlight=args.name, threshold=thr), out("02_roc_pr.png"))

    flag = s >= thr
    tp = int((flag & (y == 1)).sum())
    lines += [f"- Threshold {thr} ({how}): flags {flag.mean():.1%} of cases · precision {tp / max(flag.sum(), 1):.1%} "
              f"· recall {tp / max((y == 1).sum(), 1):.1%}"]
    ep.save(ep.plot_confusion(y, flag.astype(int), names=("positive", "negative"),
                              subtitle=f"threshold {thr}"), out("03_confusion.png"))
    ep.save(ep.plot_threshold_tradeoff(y, s, chosen=thr, rule=how.split(" — ")[0]), out("04_threshold.png"))

    if args.segment:
        ep.save(ep.plot_segment_performance(y, s, df[args.segment].astype(str)), out("05_segments.png"))
        seg = df.assign(_y=y, _s=s).groupby(args.segment).apply(
            lambda d: pd.Series(dict(n=len(d), auc=roc_auc_score(d._y, d._s) if d._y.nunique() > 1 else np.nan)),
            include_groups=False)
        weakest = seg[seg.n >= 50].sort_values("auc").head(1)
        if len(weakest):
            lines.append(f"- Weakest segment ({args.segment}): {weakest.index[0]} — AUC {weakest.auc.iloc[0]:.3f}, n={int(weakest.n.iloc[0]):,}")

    if np.nanmin(s) >= 0 and np.nanmax(s) <= 1:
        ep.save(ep.plot_calibration(y, s), out("06_calibration.png"))
        lines.append(f"- Calibration: mean predicted {s.mean():.1%} vs observed {y.mean():.1%}")
        if args.date:
            period = pd.to_datetime(df[args.date]).dt.to_period("M").astype(str)
            ep.save(ep.plot_drift(y, s, period), out("07_drift.png"))

    lines += ["", "Charts: titles are left empty on purpose — write each title as the takeaway for your audience.",
              "Before sharing, run checklist.md (evaluation set-up first)."]
    with open(out("summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nCharts written to {args.out}/")


if __name__ == "__main__":
    main()
