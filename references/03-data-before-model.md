# 03 · Before the model: data diagnosis and evaluation set-up

Source: CA6002 Ch 2.1 (EDA and correlation), Ch 2.2 (count, scatter, parallel coordinates), Ch 2.3 (time series). Leakage and duplicate diagnostics are extensions from the hotel-cancellation case study.

For general exploration and cleaning of a new dataset, use the `data-eda` skill in [ml-workflow-skills](https://github.com/terryllm/ml-workflow-skills); this file covers the pre-evaluation diagnosis.

An evaluation chart is only as honest as the split behind it. Check these before Plan mode recommends any performance chart.

## 1. EDA flow

1. **Univariate** — distribution of each variable and of the target (histogram, box, count plot).
2. **Bivariate** — each feature vs the target (rate by category, box/violin by class, scatter vs a continuous target).
3. **Multivariate** — correlation heatmap, parallel coordinates, small multiples.
4. **Confirmatory** — test the patterns you plan to claim (e.g. Mann–Whitney U for "cancelled bookings are made earlier", chi-square for rate differences). Report the test and p-value on the chart or in the caption.

## 2. Class balance and counts

- **Count plot, sorted largest first, with counts annotated** (`plot_class_balance`). Imbalance decides the metric: with a rare positive class, accuracy and ROC alone flatter the model — plan PR curves and a base-rate line.
- Show the target rate per split (train / validation / test) to reveal drift between them.

## 3. Duplicates and grouped records

Identical rows often represent one real decision repeated (group bookings, retried transactions, augmented copies). If copies of one decision land in both train and test, the model is graded on memorised answers.

- Count exact duplicates and the largest duplicate group.
- Show a **dumbbell chart** of the target rate per segment *before vs after* de-duplication; big shifts reveal where copies distort conclusions.
- Decide the unit of analysis explicitly (decision vs row/room/user) and keep a size column (e.g. `block_size`) if the group size carries signal. Report business impact in the unit the audience cares about.

## 4. Leakage audit

A feature leaks if it is only known **after** the outcome, or is the outcome in disguise (status fields, dates of resolution, fields filled at check-in or after the event).

- For each suspicious field, plot the **outcome rate by field value** (small multiples of bar charts, shared zero baseline). A near-0% or near-100% rate for a common value is a red flag.
- Classify every column by *when it becomes known* in the real process (booking time, check-in, after outcome). Only features available at prediction time stay.
- Quantify the damage later with a **leakage waterfall** (`references/04-model-evaluation.md`).

## 5. Relationships

- **Scatter** with alpha transparency (0.2–0.4) and dot edges reveals clusters hidden by overplotting; colour (hue) by class to see separability.
- **Correlation heatmap** with a diverging palette centred on 0 and values printed; order variables by clustering or by correlation with the target.
- **Parallel coordinates** (interactive, e.g. Plotly) for many numeric features: line bundles that stay parallel = positive correlation; crossing in an X = negative correlation; separated colour bands = features that separate classes. Use brushing to isolate a class.

## 6. Time and drift

- Decompose a time series into **trend, seasonality and residual**. Seasonal plots (one line per year over months) show whether a pattern repeats or shifts.
- For model evaluation, plot the **target rate by month** (raw, dashed) with a **3-month centred rolling mean** (solid), and **shade the train / validation / test periods** (Gestalt enclosure). Annotate n and the target rate in each period.
- If the rate rises or falls across periods, plan a **calibration-over-time** chart in the evaluation, and say in the report that a random split would hide this drift.

## 7. Choosing the split (what Plan mode should recommend)

| Situation | Split | Why |
|---|---|---|
| Model will predict the future | Time-based: train on past, validate on later, test on latest | Random splits leak future patterns |
| Repeated entities (users, patients, groups) | Group split: all rows of an entity in one fold | Otherwise the model memorises entities |
| Small data, no time order | Stratified k-fold with repeated CV | Stable estimate + spread for confidence intervals |
| Hyper-parameter tuning | Separate validation set or nested CV; test touched once | Prevents optimistic test scores |

State the split in every chart subtitle ("Trained Jul 2015–Dec 2016; scored once on 31,632 bookings from Jan–Aug 2017").
