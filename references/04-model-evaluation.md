# 04 · Model evaluation charts

Source: CA6002 Ch 2.2 (confusion matrix, ROC, precision–recall, learning curve) plus extensions developed in the hotel-cancellation case study. Every chart below has a function in `scripts/eval_plots.py`.

Format per chart: **answers** · **use when** · **must have** · **common mistakes** · **function**.

---

## Model comparison — dot plot with confidence intervals

- **Answers:** Which model is best, and is the difference real?
- **Use when:** comparing 2–8 models or variants on one metric.
- **Must have:** metric on position (dots), 95% bootstrap CI as a line, sorted by score, winner in the accent colour and others grey, value labels, the evaluation data named in the subtitle.
- **Mistakes:** bar charts starting at 0.7 (truncated length lies) or at 0 (differences invisible); no uncertainty, so a 0.003 gap looks decisive; comparing models tuned on the test set.
- **Function:** `plot_model_comparison(y_true, {name: scores})` (computes bootstrap CIs) or pass precomputed `{name: (value, lo, hi)}`.

## ROC curve

- **Answers:** How well does the model rank positives above negatives across all thresholds?
- **Use when:** classes are roughly balanced, or ranking quality itself matters.
- **Must have:** diagonal chance line (AUC 0.5), AUC in the label, the **operating point** at the chosen threshold, competitors in grey.
- **Mistakes:** treating AUC as accuracy; ROC alone on heavily imbalanced data (looks great while precision is poor); no operating point, so the reader cannot see what the deployed model does.
- **Function:** `plot_roc_pr(y_true, {name: scores}, threshold=t)` draws ROC and PR side by side.

## Precision–recall curve

- **Answers:** When the model flags cases, how often is it right, and how many positives does it catch?
- **Use when:** the positive class is rare, or false alarms have a cost.
- **Must have:** **base-rate line** (precision of random guessing = positive rate), PR-AUC / average precision, operating point with its precision and recall.
- **Mistakes:** comparing PR-AUC across datasets with different base rates; interpolating the curve linearly.

## Confusion matrix

- **Answers:** What kinds of errors does it make, and how many?
- **Must have:** counts **and** row percentages (redundant encoding), sequential colour map with a colourbar, clear axis names ("Actually cancelled" / "Flagged"), the threshold used.
- **Mistakes:** percentages normalised the wrong way (say whether rows or columns sum to 100%); a rainbow colour map; showing a confusion matrix without saying which threshold produced it.
- **Function:** `plot_confusion(y_true, y_pred, labels=...)`.

## Threshold trade-off

- **Answers:** Which threshold should we deploy, and what do we give up?
- **Must have:** precision and recall (or cost) vs threshold, the chosen threshold as a vertical line with its values labelled, **the rule used to choose it** (e.g. "maximise F0.5 on validation because false alarms cost more than misses"), and the fact that it was chosen on validation, not test.
- **Mistakes:** picking the threshold on the test set; default 0.5 without justification; no cost reasoning.
- **Functions:** `best_fbeta_threshold(y_val, scores_val, beta)`, then `plot_threshold_tradeoff(y_test, scores_test, chosen=t)`.

## Learning curve

- **Answers:** Is the model under- or over-fitting? Would more data help?
- **Must have:** training and validation scores vs training-set size, min–max (or ±1 SD) bands from repeats, the gap annotated.
- **Reading it:** both low and close → underfitting (more capacity or features). Large, *shrinking* gap → more data helps. Large, *flat* gap with flat validation → more data will not help; look at drift, features or regularisation.
- **Function:** `plot_learning_curve(sizes, train_scores, val_scores)` (2-D arrays: sizes × repeats).

## Hyper-parameter tuning

- **Answers:** Which setting generalises best, and how sensitive is the result?
- **Must have:** grid heatmap of the validation metric with values printed, the chosen cell enclosed; optionally training vs validation by iteration with the early-stopping point marked.
- **Mistakes:** choosing the single highest cell when neighbours are within noise — state a rule such as "simplest setting within 0.002 of the best".
- **Function:** `plot_param_heatmap(grid_df, chosen=(row, col))`.

## Segment (subgroup) performance

- **Answers:** For whom does the model work, and for whom does it fail?
- **Must have:** metric on position per segment, bubble **area** proportional to segment size (secondary, so area is acceptable), dashed overall line, weak high-volume segments highlighted, segment n and base rate in the labels.
- **Mistakes:** reporting only the average; comparing segments with tiny n without intervals; using fairness-sensitive attributes without saying why.
- **Function:** `plot_segment_performance(y_true, scores, segments)`.

## Calibration and drift

- **Answers:** When the model says 30%, does it happen 30% of the time? Does that hold over time?
- **Must have:** reliability diagram (predicted vs observed by decile) with the diagonal and a shaded, labelled under-/over-prediction zone; a time chart of mean predicted vs actual rate per period (actual solid, predicted dashed).
- **Mistakes:** showing a confidence score to users when it is badly calibrated (see `06-hcai-communication.md`); judging calibration from AUC (ranking can be good while probabilities are off).
- **Functions:** `plot_calibration(y_true, scores)`, `plot_drift(y_true, scores, periods)`.

## Leakage waterfall

- **Answers:** How much of a headline score was real?
- **How:** keep the model fixed; remove one shortcut at a time (outcome-like columns → post-event fields → duplicates → random split replaced by time split) and record the held-out AUC after each step.
- **Must have:** step dot chart from the naive score to the honest score, drop labelled at each step, 0.5 floor marked, a bracket showing total inflation, the honest estimate emphasised.
- **Function:** `plot_leakage_waterfall({"Naive (all columns)": 1.0, ...})`.

---

## Bootstrap confidence intervals

Resample the evaluation rows with replacement (≥500 times), recompute the metric, take the 2.5th and 97.5th percentiles. Resample *groups* if rows are clustered. `bootstrap_ci(y_true, scores, metric=roc_auc_score)` does this.

## Which metric for which question

| Situation | Primary metric | Also show |
|---|---|---|
| Ranking / triage | ROC-AUC | PR-AUC if imbalanced |
| Rare positives, alerts | PR-AUC, precision@k, recall at fixed precision | Base rate |
| Decision at a fixed threshold | Precision, recall, F-beta, cost | Confusion matrix |
| Probabilities used directly | Brier score, calibration error | Reliability diagram |
| Regression | MAE / RMSE with units | Residuals vs predicted; error by segment |
