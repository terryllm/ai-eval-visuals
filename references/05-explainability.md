# 05 · Explaining the model

Extension beyond the CA6002 syllabus, designed with its perception rules (Ch 1.7 distributions, Ch 3 perception) and its trust guidance (Ch 5.2).

## Global: what drives the model overall?

**Mean |SHAP| bar chart** (`plot_shap_importance`)
- Horizontal bars sorted by importance, values printed, top 10 features at most (Capacity Limitations).
- Use readable feature names ("Lead time (days)", not `lead_time`).
- Say which data the SHAP values were computed on (e.g. "4,000 test bookings").
- Mistakes: calling importance "causal"; comparing importances across models with different feature sets.

## Shape: how does one feature push risk?

**SHAP dependence scatter + LOWESS** (`plot_shap_dependence`)
- x = feature value, y = SHAP value, small transparent points, a LOWESS curve on top, a horizontal zero line (above = raises risk, below = lowers).
- Label the smoother and its span ("LOWESS, frac = 0.22"); cap extreme x values and say so.

**Grouped box plots** for discrete features (e.g. number of special requests): IQR boxes of SHAP values per level, zero line, optional jittered points.

## Local: why this prediction?

**Diverging bar chart** of the top 3–5 SHAP contributions for one case, warm colour = raises risk, cool colour = lowers, labelled "raises" / "lowers" in words (Compatibility, and not relying on colour alone).
- Translate features into plain language ("Booked 190 days ahead").
- Decide which features are shown to which audience: a sensitive attribute can be legitimate in the model yet inappropriate as a reason shown to staff — say explicitly when it is hidden (e.g. "nationality not shown").

## Limits to state alongside explanations

- SHAP explains the **model**, not the world: a feature can matter because of correlation or data artefacts.
- Correlated features share credit unpredictably.
- Explanations of an uncalibrated or drifting model still describe that model — fix calibration before showing explanations to decision-makers.
- Example-based explanations (similar past cases) are often easier for non-experts than feature attributions (Ch 5.2).
