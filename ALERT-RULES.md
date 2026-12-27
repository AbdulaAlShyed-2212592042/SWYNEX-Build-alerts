# Alert rules — Task 03

All thresholds are illustrative exercise settings, not electrical safety limits.

| Rule ID | Condition | Severity | Action |
|---|---|---|---|
| R01 | Per-sensor 3-reading rolling average of `watts` is at least 400 W and below 450 W | WARNING | Create a high-power rolling-average alert |
| R02 | Per-sensor 3-reading rolling average of `watts` is at least 450 W | CRITICAL | Create a critical high-power rolling-average alert |
| R03 | `watts` or `voltage` is missing, or inherited `quality_flag` is `MISSING` | WARNING | Create a data-quality alert; do not impute the missing value |
| R04 | Fewer than 3 valid watt readings exist for a sensor | No power alert | Mark `INSUFFICIENT_HISTORY`; wait for enough readings |

## Calculation
For each sensor, sort records by timestamp and calculate the arithmetic mean of the current reading and the previous two readings:

`rolling_avg_watts_3 = mean(current watts, previous watts, two readings back)`

The window is record-based (three readings per sensor), not a fixed elapsed-time window. `min_periods=3` requires all three watt readings to be present. Missing readings remain missing and are not replaced with zero or an estimated value.

## Validation boundaries
- 399 W rolling average: no power alert.
- 400 W rolling average: WARNING.
- 449.99 W rolling average: WARNING.
- 450 W rolling average: CRITICAL.
