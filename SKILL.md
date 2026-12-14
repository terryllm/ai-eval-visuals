---
name: ai-eval-visuals
description: Plan, build and review honest, decision-ready visuals for AI/ML model evaluation — model comparison, ROC/PR, confusion matrices, thresholds, learning curves, calibration and drift, subgroup performance, leakage checks, SHAP explanations and human-centred risk cards. Use whenever someone evaluates a model, reports model results, asks which evaluation charts to make, or wants evaluation charts or reports critiqued.
---

# AI Evaluation Visuals

Turn model evaluation results into charts that are **honest** (they show what the model can really do), **decision-ready** (the reader knows what to do next) and **explainable** (every design choice has a reason grounded in perception science and human-centred AI).

The method comes from NTU's CA6002 *AI UX & Data Visualisation Design Principles*: visual encoding and chart choice (Ch 1), visualisation for AI (Ch 2), human visual perception (Ch 3) and human-centred AI (Ch 4–5).

## Scope

This skill has three modes. Pick the one that matches the request; a full evaluation often uses all three in order.

| Mode | Typical request | Output |
|---|---|---|
| **Plan** | "I trained a churn model and must report to my manager — what should I show?" | Evaluation questions → chart for each → checks to run first |
| **Build** | "Here are my test-set predictions, make the evaluation charts" | Chart set from `scripts/`, each with a takeaway title |
| **Review** | "Check these charts / this report" | Issues found against `checklist.md`, with fixes |

**Out of scope:** designing or tuning the model itself; building evaluation datasets or benchmarks; interactive dashboard products. LLM and agent evaluation visuals are planned (`references/07-llm-agent-eval.md`).

General data exploration and cleaning (loading, missing values, outliers, distributions, step-by-step teaching EDA) belong to the `data-eda` skill in [ml-workflow-skills](https://github.com/terryllm/ml-workflow-skills); `references/03-data-before-model.md` stays focused on diagnosing the data before an evaluation.

## Mode 1 — Plan

1. **Audience and decision.** Ask (or infer) who will read the charts and what they must decide: ship or not, pick a model, set a threshold, trust a prediction. A data scientist and a hotel manager need different charts (Kosslyn: *Relevance*, *Appropriate Knowledge*).
2. **Check the evaluation set-up before any chart.** A beautiful chart of a leaky evaluation is a lie. Confirm:
   - the test data is truly unseen: time-based split if the model will predict the future; duplicates and group copies removed or grouped; no post-outcome ("leaky") features — see `references/03-data-before-model.md`;
   - there is a baseline (random, majority class, base rate, current system);
   - uncertainty can be estimated (bootstrap, repeated runs, multiple seeds).
3. **List the evaluation questions** the audience needs answered, then map each to a chart with the table below. Start from the question, never from a chart type.
4. **Return a plan**: question → chart → data needed → checks. Keep it to the few questions that change the decision (Kosslyn: *Capacity Limitations* — about four chunks per view).

## Mode 2 — Build

Use `scripts/eval_plots.py` (import functions) or `scripts/make_eval_report.py` (one command, standard chart set from a predictions file). Then apply the design rules below to every chart:

1. **Encode by importance.** Put the key quantity on position (Mackinlay's top-ranked channel); use length only with a zero baseline; avoid area and angle for precise comparison (Stevens: area is underestimated).
2. **One focal point.** Highlight the thing that matters (best model, chosen threshold, weak segment) with one saturated colour; grey everything else (pre-attentive pop-out, *Salience*, Figure–Ground).
3. **Label directly** on the lines or points instead of using legends; keep grids light (Weber's law: low contrast is enough).
4. **Show the reference.** Chance line (AUC 0.5), base-rate line (PR), overall average (segments), perfect-calibration diagonal.
5. **Show uncertainty.** Confidence intervals or min–max bands whenever comparing numbers that could differ by chance.
6. **Write the title as the takeaway** ("CatBoost ranks risk best on unseen 2017 data"), and the subtitle as the conditions (data range, n, split).
7. **Colour carries one meaning** across the whole report (e.g. blue = our model, orange = risk / attention), and is colour-blind safe.
8. Run `checklist.md` before handing over.

## Mode 3 — Review

Go through `checklist.md` item by item. For each problem: what is wrong → why it misleads (name the principle) → concrete fix. Order findings by how badly they could mislead a decision: evaluation-set problems first, then missing uncertainty or baselines, then encoding, then style.

## Evaluation question → chart

| Question | Chart | Must-have details | Reference |
|---|---|---|---|
| Is the data balanced? Any duplicates or leaky fields? | Sorted, labelled count plot; before/after dumbbell; outcome rate by suspicious field | Sort largest first; show counts | 03 |
| How do features relate to the target / each other? | Scatter (alpha) or hexbin; correlation heatmap; parallel coordinates | Transparency against overplotting | 03 |
| Does behaviour drift over time? | Monthly rate + rolling mean; train/val/test bands | Raw dashed, smoothed solid | 03 |
| Which model is best? | Dot plot with 95% CI | No bars; only the winner coloured | 04 |
| How well does it rank cases overall? | ROC curve (+ chance line); PR curve when classes are imbalanced (+ base rate) | Mark the operating point | 04 |
| Where does it make mistakes? | Confusion-matrix heatmap | Counts + row % (redundant encoding) | 04 |
| Which threshold should we use? | Precision & recall vs threshold | Chosen threshold and the cost reasoning | 04 |
| Over- or under-fitting? Would more data help? | Learning curve, train vs validation, with bands | Annotate the gap | 04 |
| Which hyper-parameters? | Grid heatmap; training vs validation by iteration | Enclose the chosen cell | 04 |
| Who does it fail? | Segment dot/bubble plot (position = metric, area = volume) | Dashed overall line | 04 |
| Can we trust the probabilities? Do they drift? | Reliability diagram; predicted vs actual over time | Shade the under/over-prediction zone | 04 |
| Is the score real? | Leakage waterfall (step dot chart) | 0.5 floor; bracket the inflation | 04 |
| Why does the model predict this? | Mean \|SHAP\| bars; SHAP dependence + LOWESS; grouped box plots | Zero reference line | 05 |
| How will people act on it? | Risk card: score, reasons, suggested action, accept/override | Calibrated-trust cues, human control | 06 |

## Reference files

Load only what the task needs.

- `references/01-foundations.md` — data attributes, visual encoding, chart families and chart choice (Ch 1)
- `references/02-perception.md` — Gestalt, colour, pre-attentive processing, magnitude perception, Kosslyn's eight principles (Ch 3)
- `references/03-data-before-model.md` — EDA, leakage and duplicate diagnosis, correlation, time series and split design (Ch 2.1, 2.3)
- `references/04-model-evaluation.md` — every evaluation chart in the table: when to use, must-haves, common mistakes, code (Ch 2.2 + extensions)
- `references/05-explainability.md` — SHAP-based explanation visuals and their limits
- `references/06-hcai-communication.md` — trust calibration, explanations, user control, risk cards (Ch 4–5)
- `references/07-llm-agent-eval.md` — placeholder for LLM / agent evaluation visuals
- `checklist.md` — honesty and design checklist used by Build and Review
- `examples/hotel-cancellation.md` — a complete worked case

## Scripts

`scripts/eval_plots.py` — plotting functions with the house style built in (needs `numpy`, `pandas`, `matplotlib`, `scikit-learn`; `statsmodels` for LOWESS). Main functions:
`set_style`, `plot_class_balance`, `plot_model_comparison`, `plot_roc_pr`, `plot_confusion`, `plot_threshold_tradeoff`, `plot_learning_curve`, `plot_param_heatmap`, `plot_segment_performance`, `plot_calibration`, `plot_drift`, `plot_leakage_waterfall`, `plot_shap_importance`, `plot_shap_dependence`, plus helpers `bootstrap_ci` and `best_fbeta_threshold`.

`scripts/make_eval_report.py` — from a CSV with true labels and scores (optionally more models, a segment column and a date column), writes the standard chart set and a `summary.md` with the key numbers:

```bash
python scripts/make_eval_report.py preds.csv --y is_canceled --score risk \
    --segment market_segment --date arrival_date --out eval_report/
```

Read a script's docstrings before using a function you have not used yet; do not re-implement charts the scripts already provide.
