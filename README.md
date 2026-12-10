# ai-eval-visuals

*A Claude skill for planning, building and reviewing honest, decision-ready visuals of AI / ML model evaluation.*

Most model-evaluation charts are made by habit: a bar chart of accuracies, a default ROC curve, a confusion matrix without a threshold. This skill makes every chart answer a decision question, show the uncertainty and the baseline, and explain its design choices with perception science and human-centred AI principles.

It packages what I learned in NTU's **CA6002 AI UX & Data Visualisation Design Principles** (visual encoding, visualisation for AI, human visual perception, human-centred AI) into a reusable method plus tested plotting code.

![Example: leakage waterfall](examples/figures/leakage_waterfall.png)

## Three modes

| Mode | Ask | You get |
|---|---|---|
| **Plan** | "I trained a churn model and must report to my manager — what should I show?" | Evaluation questions → chart for each → set-up checks to run first (leakage, split, baselines) |
| **Build** | "Here are my test-set predictions, make the evaluation charts" | A standard chart set + summary from one command, then takeaway titles |
| **Review** | "Check these charts / this report" | Issues ranked by how badly they could mislead, each tied to a principle, with fixes |

Typical flow when evaluating a model: **Plan** before running experiments → **Build** once you have predictions → **Review** before you share.

## What's inside

```
ai-eval-visuals/
├── SKILL.md                      workflow for the three modes + question → chart table
├── checklist.md                  honesty & design checklist (Build and Review)
├── references/
│   ├── 01-foundations.md         data attributes, Mackinlay ranking, chart families
│   ├── 02-perception.md          Gestalt, colour, pre-attentive, Stevens/Weber, Kosslyn's 8 principles
│   ├── 03-data-before-model.md   EDA, duplicates, leakage audit, time series, split design
│   ├── 04-model-evaluation.md    comparison+CI, ROC, PR, confusion, threshold, learning curve,
│   │                             tuning, segments, calibration & drift, leakage waterfall
│   ├── 05-explainability.md      SHAP importance, dependence + LOWESS, local explanations
│   ├── 06-hcai-communication.md  HCAI 2-D framework, calibrated trust, risk cards
│   └── 07-llm-agent-eval.md      planned: LLM / agent evaluation visuals
├── scripts/
│   ├── eval_plots.py             plotting library with the design rules built in
│   └── make_eval_report.py       one-command chart set from a predictions CSV
└── examples/hotel-cancellation.md  complete worked case on real data
```

## Install

**Claude apps:** download `ai-eval-visuals.skill` from the [Releases](../../releases) page (or zip this folder) and add it under *Settings → Capabilities → Skills*.

**Claude Code:** copy the folder into `~/.claude/skills/ai-eval-visuals/`.

Then just describe your task — e.g. "help me evaluate this classifier for the operations team" — and Claude will use the skill.

## Use the scripts directly

```bash
pip install -r requirements.txt
python scripts/make_eval_report.py preds.csv --y label --score prob \
    --segment region --date event_date --val-csv val_preds.csv --out report/
```

```python
import sys; sys.path.insert(0, "scripts")
import eval_plots as ep
ep.set_style()
fig = ep.plot_roc_pr(y_test, {"CatBoost": p_cb, "Logistic": p_lr}, threshold=0.29)
ep.save(fig, "roc_pr.png")
```

Functions: `plot_class_balance`, `plot_model_comparison`, `plot_roc_pr`, `plot_confusion`, `plot_threshold_tradeoff`, `plot_learning_curve`, `plot_param_heatmap`, `plot_segment_performance`, `plot_calibration`, `plot_drift`, `plot_leakage_waterfall`, `plot_shap_importance`, `plot_shap_dependence`, plus `bootstrap_ci` and `best_fbeta_threshold`.

## Example

The [hotel cancellation case](examples/hotel-cancellation.md) applies all three modes to 119,390 real bookings: a leakage audit that turns a fake AUC of 1.00 into an honest 0.84, a cost-based threshold, weak-segment discovery and drift diagnosis.

| | |
|---|---|
| ![Segments](examples/figures/segments.png) | ![Drift](examples/figures/drift.png) |

## Roadmap

- LLM and agent evaluation visuals: pass rates with intervals, error taxonomies, version regressions, quality vs cost, judge agreement.
- Regression-model charts (residuals, error by segment).

## Credits & licence

Method grounded in CA6002 (Nanyang Technological University), drawing on Mackinlay (1986), Kosslyn's principles of effective graphics, Gestalt psychology, Stevens's and Weber's laws, and Shneiderman's human-centred AI framework. Course materials are not redistributed here.

MIT License © 2026 Terry Liu
