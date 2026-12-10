# 06 · Human-centred communication of model results

Source: CA6002 Ch 4.1 (human-centred AI), Ch 4.2 (human + AI), Ch 5.1 (usability and error handling), Ch 5.2 (trust).

## 1. Decide the human–AI division of control

Shneiderman's **two-dimensional HCAI framework** separates *computer automation* from *human control* instead of treating them as one slider. The goal for most decision-support models is **high automation and high human control**: the model does the heavy lifting (scoring every case), the human keeps meaningful control (accepts, overrides, adjusts). High-stakes domains (medicine, justice, finance) need more human control; low-stakes ones (recommendations) can automate more.

For every evaluation report aimed at decision-makers, state:
- what the model decides vs what a person decides;
- what happens when the model is wrong (the error path, Ch 5.1);
- how a person can override it and how that feedback is used.

## 2. Calibrated trust

Trust has components: **competence** (does what it should), **reliability** (does it consistently), **benevolence** (works in the user's interest). Users can **over-trust** (rely on it when it is wrong) or **under-trust** (ignore it when it is right). The design goal is *calibrated* trust: people rely on the model as much as it deserves.

Visual levers for calibration:
- Show performance **in the user's terms** ("2 in 3 flagged bookings really cancel") alongside the technical metric.
- Show **where it is weak** (segment chart) so users know when to be cautious.
- Show **uncertainty and drift** (calibration chart, monthly predicted vs actual) and the plan to recalibrate.
- Be realistic about performance and set expectations at the start; avoid absolute language ("always", "guaranteed").

## 3. Confidence displays

- Only show a confidence or probability if it is **calibrated**; inaccurate high confidence destroys trust faster than no number.
- Consider **binned categories** (Low / Medium / High) with stated cut-offs instead of raw percentages for non-expert users; test the bins with users.
- For low-confidence cases, showing the **top-n options** can work better than one number.
- High-stakes decisions deserve more context per number (what 82% means, how often 82% cases actually occur).

## 4. Explanations (who needs what)

- Different stakeholders need different explanations: data scientists (metrics, SHAP), operators (top reasons for this case), affected people (plain-language reason and how to contest it), regulators (process, data use).
- Help users build the right **mental model**: what the system can and cannot do, what data it uses, that it may change over time.
- Prefer **specific, example-based** or reason-based explanations to dumping all features.
- Be transparent about data use; regulations such as GDPR (Article 12) require clear, plain communication.

## 5. User control and feedback

- Every flag gets **Accept / Override** (and ideally "Why this?").
- Let users correct the system and see that corrections matter.
- Make controls specific (not one global on/off); allow reset.

## 6. The risk card pattern

A one-screen card that turns a model score into an action while keeping the human in control:

| Zone | Content | Principle |
|---|---|---|
| Header | Case identity and context in plain language | Appropriate Knowledge |
| Score | Calibrated risk (number or band) on a gauge with the threshold marked | Salience, Compatibility |
| Reasons | Top 3–4 contributions as diverging bars with words ("raises" / "lowers") | Explanation, not colour alone |
| Action | Suggested next step + **Accept / Override / Why?** | High automation + high control |
| Back-test | How often similar flags were right, in business units | Calibrated trust |
| Guardrails | What the score must not be used for, the recalibration schedule, hidden sensitive features | Benevolence, transparency |

Keep it to about four chunks; everything else goes behind "Why?".
