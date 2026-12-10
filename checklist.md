# Honesty and design checklist

Run before handing over any evaluation chart (Build) and use as the review frame (Review). Findings are ordered by how badly they can mislead a decision.

## A. Evaluation set-up (most serious)
- [ ] Test data never used for training, tuning, feature selection or threshold choice.
- [ ] Split matches deployment: time-based if predicting the future; grouped if entities repeat.
- [ ] Duplicates / group copies handled; the unit of analysis is stated.
- [ ] No features that are only known after the outcome (leakage audit done).
- [ ] Data range, sample size and split are stated in the subtitle or caption.

## B. Uncertainty and reference points
- [ ] Differences between models or segments come with intervals (bootstrap CI, repeats).
- [ ] A baseline is shown: chance (AUC 0.5), base rate (PR), majority class, or current system.
- [ ] Small segments are flagged or shown with intervals.
- [ ] The threshold / operating point is marked, with how and on which data it was chosen.

## C. Encoding
- [ ] The main metric is on position (or length with a zero baseline).
- [ ] Bars start at zero; any truncated axis is clearly signalled.
- [ ] Panels being compared share scales.
- [ ] Colour palette matches the data: sequential for amounts, diverging around a meaningful midpoint, hue only for categories; no rainbow scales.
- [ ] Area or size used only for secondary quantities.
- [ ] Percentages say what they are a percentage of (row vs column, per booking vs per room).

## D. Attention and readability
- [ ] Exactly one focal point is emphasised; context is grey.
- [ ] Direct labels instead of legends where possible.
- [ ] Not relying on colour alone (labels, markers or line styles too); colour-blind safe.
- [ ] Same colour means the same thing in every chart of the report.
- [ ] About four chunks of information per view at most.
- [ ] Gridlines and reference lines are light; no 3-D, shadows or decoration.

## E. Message
- [ ] The title states the takeaway, not the chart type.
- [ ] The chart answers a question the audience needs for a decision.
- [ ] Jargon is matched to the audience (explain AUC / SHAP in one line, or choose a simpler view).
- [ ] Limitations that change the decision are stated (drift, weak segments, calibration).
- [ ] For decision-makers: what the model decides, what people decide, and how to override.

## Review output format

For each failed item:

> **[Severity: High / Medium / Low] Issue** — what is wrong
> **Why it misleads** — the principle (e.g. "truncated bar violates the zero-baseline rule; Stevens: length is read as magnitude")
> **Fix** — the concrete change (and the `eval_plots` function that produces it, if any)
