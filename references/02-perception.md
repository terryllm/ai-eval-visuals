# 02 · Perception: why some evaluation charts are understood instantly and others are not

Source: CA6002 Ch 3.1–3.4.

## 1. Exploratory vs explanatory

Decide first which you are making. **Exploratory** charts help *you* find patterns (many variables, interaction, defaults are fine). **Explanatory** charts tell *someone else* one finding (one message, designed emphasis). One chart rarely serves both. Evaluation reports for stakeholders are explanatory.

## 2. Gestalt principles (how people group what they see)

| Principle | People group elements that are… | Use in evaluation charts |
|---|---|---|
| Proximity | close together | Put the metric value next to its point; keep a model's ROC and PR side by side |
| Similarity | alike in colour, shape, size | Same colour for the same model in every chart of the report |
| Simplicity | simplest interpretation | Remove chart junk: borders, heavy grids, 3-D, redundant legends |
| Connectedness | joined by lines | Dumbbells for before/after; lines between monthly points |
| Enclosure | inside a shared boundary | Box the chosen cell in a grid heatmap; shade train/validation/test periods |
| Symmetry | mirrored | Split violins comparing two outcomes |
| Figure–ground | foreground vs background | Grey context, saturated focus (the chosen model, the operating point) |

Enclosure is the strongest grouping cue; use it deliberately.

## 3. Colour

- **Nominal data → vary hue** for contrast; keep categories to roughly 2–5 before hues blur. Beyond that, highlight one and grey the rest.
- **Ordinal / sequential data → vary lightness or saturation** of one hue (sequential palette).
- **Data with a meaningful midpoint → diverging palette** (e.g. SHAP effects around 0, calibration error around 0).
- **Avoid rainbow scales** for quantities: hue alone has no perceived order.
- **Accessibility:** about 1 in 12 men and 1 in 200 women have a colour-vision deficiency. Never rely on colour alone — add labels, markers, or line styles (solid vs dashed). Avoid red/green pairings; blue/orange is a safe default.
- **Use few colours (2–3).** Colour should carry meaning, not decoration. A grey base with one accent colour is usually the clearest evaluation chart.
- **Cultural meaning varies** (red is positive in Chinese contexts, negative in Western finance). Know the audience.
- **Consistency:** keep one colour = one meaning across the whole report.

## 4. Pre-attentive processing

Some attributes are detected in under ~250 ms without focused search: colour hue, size, orientation, enclosure, motion, and others. Use exactly one of them to make the finding pop out (the best model, the weak segment, the chosen threshold). Conjunctions (e.g. "red **and** circle") are usually *not* pre-attentive, so do not make the reader search for a combination.

## 5. Estimating magnitude and change

- **Stevens's power law:** perceived magnitude = k × stimulus^n. Length has n ≈ 1 (accurate); area n ≈ 0.7 and volume n ≈ 0.6 (underestimated). → Use position/length for the main metric; area only for secondary information (and scale by area, not radius).
- **Weber's law / just noticeable difference:** a change must be a large enough *proportion* of the base to be seen. Light reference gridlines shorten the base and make small differences visible. Keep gridlines low-contrast (they should be seen only when looked for).
- Comparing two series is easiest when they share an axis (superimposed or aligned panels), not in separate charts with different scales.

## 6. Kosslyn's eight principles

Grouped by goal:

**Connect with the audience**
1. **Relevance** — show neither too much nor too little: decide the message, then include only the data that supports it.
2. **Appropriate knowledge** — use concepts and chart types the audience already knows; explain AUC or SHAP in one line for non-experts, or choose simpler visuals.

**Direct attention**
3. **Salience** — attention goes to large perceptible differences; make the most important thing the most visually prominent (and nothing else).
4. **Discriminability** — properties must differ enough to be told apart (line widths, colours, marker sizes).
5. **Perceptual organisation** — people group elements automatically (Gestalt); design the grouping you intend.

**Promote understanding and memory**
6. **Compatibility** — the form should match the meaning: "higher is better" goes up; risk uses warm colours; under-prediction is shaded on the side it occurs.
7. **Informative changes** — people expect every change in a visual property to carry information; do not change colours, styles or scales without meaning.
8. **Capacity limitations** — people hold about four chunks at once; split complex messages into panels or slides, or reveal step by step.

Use these names when reviewing charts (Mode 3) so each critique points to a principle, not a taste.
