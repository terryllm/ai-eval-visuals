# Worked example: hotel booking cancellation

Full project: https://github.com/terryllm/hotel-cancellation-prediction

**Task.** Predict, at booking time, whether a hotel booking will be cancelled (119,390 bookings, two Portuguese hotels, 2015–2017). Audience: revenue managers deciding which bookings to overbook or follow up.

## Plan (Mode 1)

**Set-up checks first**
- Leakage audit: `reservation_status`, `reservation_status_date`, `assigned_room_type`, `booking_changes` and `required_car_parking_spaces` are only known after booking → removed. With them, AUC is a fake 1.00.
- Duplicates: 27% of rows are identical copies of group room blocks → one row per booking decision, block size kept as a feature; business impact still counted per room.
- Drift: the cancellation rate rises every year → time-based split (train ≤ Sep 2016, validate Oct–Dec 2016, test Jan–Aug 2017), never random.

**Questions → charts**

| Question the manager needs answered | Chart |
|---|---|
| Is the reported accuracy real? | Leakage waterfall |
| Is the chosen model better than alternatives? | Dot plot + 95% CI (validation) |
| How well does it rank risky bookings on unseen 2017 data? | ROC + PR with operating point |
| Which threshold, and what do we get? | Precision/recall vs threshold; confusion matrix |
| Where is it weak? | Segment bubble-dot plot |
| Can we trust the percentages over time? | Reliability diagram + monthly drift |
| How does a manager use one prediction? | Risk card |

## Build (Mode 2)

```bash
python scripts/make_eval_report.py test_predictions.csv --y is_canceled --score risk \
    --name CatBoost --segment market_segment --date arrival_date --threshold 0.29 --out report/
```

Summary produced:
- 31,632 test bookings, 31.9% cancelled
- ROC-AUC 0.837 (95% CI 0.833–0.842), average precision 0.688 vs base rate 0.319
- Threshold 0.29 (max F0.5 on validation): flags 31.6% of bookings, precision 65.0%, recall 64.3%
- Weakest segment: Direct, AUC 0.705
- Mean predicted 25.3% vs observed 31.9% → under-prediction in 2017

![Leakage waterfall](figures/leakage_waterfall.png)
*Title used: "Four shortcuts turn an honest 0.84 into a fake 1.00".*

![ROC and PR](figures/roc_pr.png)

![Threshold](figures/threshold.png)
*Title used: "At threshold 0.29, about 2 in 3 flags are real cancellations".*

![Segments](figures/segments.png)
*Title used: "Sharp on group bookings, weaker on online and direct bookings".*

![Drift](figures/drift.png)
*Title used: "Cancellations rose in 2017, so the model under-predicts — recalibrate monthly".*

## Review (Mode 3) — issues caught along the way

| Severity | Issue | Principle | Fix |
|---|---|---|---|
| High | Public notebooks report 95–100% accuracy using `reservation_status` | Evaluation set-up (leakage) | Leakage audit + waterfall |
| High | Random split hides rising cancellations | Evaluation set-up (drift) | Time split; drift chart |
| Medium | Group-booking copies inflate cancel rates (61% vs 27%) | Unit of analysis | De-duplicate; dumbbell chart |
| Medium | Threshold first picked by eye | Threshold chosen on validation with a cost rule | F0.5 on validation |
| Low | Segment labels overlapped the largest bubble | Discriminability | Offset labels by bubble radius |
