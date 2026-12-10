# 01 · Foundations: data attributes, visual encoding, chart choice

Source: CA6002 Ch 1.2–1.8.

## 1. Know what kind of data you are encoding

| Attribute | Question to ask | Why it matters for the chart |
|---|---|---|
| Qualitative vs quantitative | Is it a category or a measured amount? | Categories → hue, shape, position groups; amounts → position, length |
| Discrete vs continuous | Countable steps or any value? | Discrete → bars, dots; continuous → lines, histograms, density |
| Level of measurement (NOIR) | Nominal, Ordinal, Interval, Ratio? | Decides which visual variables are allowed (below) |
| Dimensionality | 1, 2, 3 or many variables per view? | 1 → distribution; 2 → scatter/line; many → small multiples, heatmap, parallel coordinates |
| Hierarchy / temporal / spatial | Is there nesting, time order, location? | Time → x-axis left-to-right; hierarchy → grouping, enclosure |

In model evaluation the usual mapping is:

- **Model name, segment, class label** → nominal → position groups + one highlight hue.
- **Threshold, tree depth, decile, month** → ordinal or interval → ordered axis.
- **AUC, precision, recall, error, count, money** → ratio → position on a common scale (or length with a zero baseline).

## 2. Visual encoding: marks and channels

- **Visual marks** are the graphic primitives: points, lines, areas.
- **Visual variables (channels)** modify the marks: position, size/length, shape, value (lightness), hue, orientation, texture.

**Mackinlay's effectiveness ranking** — use channels from the top of the column that matches the data's scale:

| Quantitative | Ordinal | Nominal |
|---|---|---|
| Position | Position | Position |
| Length | Density (value) | Colour hue |
| Angle | Colour saturation | Texture |
| Slope | Colour hue | Connection |
| Area | Texture | Containment |
| Volume | Connection | Density (value) |
| Density (value) | Containment | Colour saturation |
| Colour saturation | Length | Shape |
| Colour hue | Angle | Length |

Consequences for evaluation charts:

- The metric being compared (AUC, accuracy) goes on **position**: dot plots beat bar charts when the interesting range is narrow (e.g. 0.78–0.85), because bars would need a truncated, misleading baseline.
- **Hue is for categories, not amounts.** Never use a rainbow scale for a metric; use a sequential (one hue, varying lightness) or diverging scale.
- **Area** (bubble size) is fine for secondary information such as sample size, not for the main metric.
- **Redundant encoding** (the same value shown twice, e.g. heatmap colour *and* the number) improves accuracy and accessibility — use it in confusion matrices and grid heatmaps.

## 3. The four chart families

| Family | Shows | Typical charts | Evaluation examples |
|---|---|---|---|
| Comparison | Values across items or time | Bar, dot, line | Model comparison, metric per epoch, monthly cancellation rate |
| Composition | Parts of a whole | Stacked bar, 100% stacked bar, stacked area, (pie, rarely) | Class mix per split, channel share over time |
| Relationship | How variables co-vary | Scatter, bubble, heatmap | Feature vs target, predicted vs actual, hyper-parameter grid |
| Distribution | Spread and shape | Histogram, box, violin | Score distributions by class, residuals, lead time by outcome |

**Choosing (Abela's chart chooser, CA6002 Ch 1.8):** answer three questions first —
1. How many variables in one chart (1, 2, 3, many)?
2. How many items per variable (few or many)?
3. Over time, or among items/groups?

## 4. Basic chart rules worth enforcing

**Line vs bar.** Lines imply continuity and trend (time, iterations, thresholds). Bars compare discrete items and **must start at zero**. "Draw the line or raise the bar": if the x-axis is ordered and continuous, use a line.

**Smoothing.** Show the raw series lightly (dashed or thin) and a rolling mean or LOWESS prominently; say which smoother and window you used.

**Composition.** Pie charts only for 2–3 parts that sum to a meaningful whole; otherwise use a 100% stacked bar. Stacked areas hide changes in the middle layers — put the layer that matters at the bottom.

**Relationship.** Overplotted scatters lie about density: use transparency (alpha 0.2–0.4), smaller points, or hexbin. Add a trend line only if its fit is meaningful, and say what kind.

**Distribution.** Histograms depend on bin width — try a few. Box plots summarise (median, IQR, whiskers at 1.5×IQR, outliers) but hide multimodality; violins show shape. Overlay points when n is small.

**Ethical visualisation.** Zero baselines for length, consistent scales across panels being compared, no 3-D effects, no dual y-axes that invent correlations, label units and denominators ("per booking" vs "per room").

## 5. Deconstruct before you build

Before making a chart, write down: data → mark → channels → the one sentence the reader should take away. When reviewing someone else's chart, reverse the process: what marks and channels are used, what is the claimed message, and does the encoding support it?
