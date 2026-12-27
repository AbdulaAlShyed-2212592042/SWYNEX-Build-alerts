# SWYNEX — Energy Monitoring Alerts (Task 03)

**Internship:** IoT · **Project:** Energy monitoring (simulated) · **Task:** Build alerts  
**Purpose:** Calculate per-sensor rolling averages and create alerts when documented thresholds are reached.

> This is a fictional practice project. It does not monitor real devices, contact production systems, or send live notifications.

## Deliverables
- `ALERT-RULES.md` — documented rolling-average and data-quality rules.
- `src/alerts_engine.py` — reproducible Python/pandas implementation.
- `input/task2-simulated-readings.csv` — prior Task 02 output used as the 184-row baseline.
- `input/practice-data.csv`, `input/data-dictionary.csv`, `input/mock-input.json`, `input/task2-validation-results.csv` — source/reference files retained for traceability.
- `output/rolling-averages.csv` — all 184 readings with calculated 3-reading averages and status.
- `output/alerts.csv` — generated alert events.
- `output/alert-summary.csv` — summary counts.
- `output/validation-results.csv` and `evidence/` — six validation cases and readable test logs.
- `dashboard.html` — local, static project summary and sample alert table.

## Alert logic
The engine sorts each sensor's records chronologically and calculates a rolling arithmetic mean over its current and previous two readings. This is a **3-reading per-sensor window**, not a fixed elapsed-time window. A minimum of three valid watt readings is required; missing values are never replaced with zero or imputed.

| Rule | Condition | Severity |
|---|---|---|
| R01 | 3-reading average `>= 400 W` and `< 450 W` | WARNING |
| R02 | 3-reading average `>= 450 W` | CRITICAL |
| R03 | `watts` or `voltage` missing, or inherited `quality_flag=MISSING` | WARNING (data quality) |
| R04 | Fewer than 3 valid watt readings for a sensor | No power alert; `INSUFFICIENT_HISTORY` |

The 400 W and 450 W thresholds are **demonstration values selected for this exercise**, not engineering, regulatory, or safety limits. The supplied dictionary defines watts as watts. It does not specify a voltage unit or operating range, so no voltage threshold is invented. `status` is a workflow label and does not trigger electrical alerts.

## Baseline run (reproduced)
- Input: 184 rows from the previous Task 02 output (160 supplied readings plus 24 simulated readings).
- Output: 184 rows in `rolling-averages.csv`.
- Alerts: **5 rolling-average power alerts** — 4 WARNING and 1 CRITICAL.
- Data-quality alerts: 0 in the baseline.
- Validation: **6 of 6 cases passed** (see `output/validation-results.csv`).

## Setup and run
Requirements: Python 3.9+ and pandas.

```bash
python -m pip install pandas
python src/alerts_engine.py
python run_validation.py
```

Optional input/output paths:

```bash
python src/alerts_engine.py \
  --input input/task2-simulated-readings.csv \
  --output output/alerts.csv \
  --rolling-output output/rolling-averages.csv
```

Run commands from the project root. The script writes output CSVs locally and prints record/alert counts. `run_validation.py` regenerates the validation CSV and evidence logs.

## Validation
- **T01:** Full 184-row baseline; confirms rolling calculations and baseline alert counts.
- **T02:** Three 300 W readings; confirms a 300 W rolling average produces no power alert.
- **T03:** Exact boundaries; 400 W average produces WARNING and 450 W produces CRITICAL.
- **T04:** Missing watts and voltage; confirms a data-quality warning and no imputation.
- **T05:** Negative watts; confirms input rejection.
- **T06:** Empty input; confirms input rejection.

Each case records expected result, observed result, pass/fail, and an evidence filename. All tests are PASS based on the observed run logs.

## Assumptions and limitations
1. The prior Task 02 output is used as the baseline because it is available. It preserves the original 160 supplied rows plus 24 clearly labeled synthetic readings.
2. The rolling window is three records **per sensor**, ordered by timestamp. It assumes the supplied record order can be sorted into a meaningful sensor sequence.
3. Three valid watt values are required. A missing watt is not treated as zero and prevents the window from producing an average until enough valid readings exist.
4. Negative watts or voltage, invalid timestamps, missing sensor IDs, missing required columns, and empty input are rejected. Missing measurement values are flagged rather than silently replaced.
5. The dataset is fictional; all identifiers and readings are practice data. No credentials, personal records, external datasets, real devices, APIs, or production systems are used.
6. This local demo does not send email/SMS/push alerts, store acknowledgements, deduplicate repeated alerts, escalate incidents, or perform electrical safety monitoring. A real deployment would require domain-approved thresholds, time-window requirements, monitoring, and operational review.

## Original-to-output workflow
`input/task2-simulated-readings.csv` → validate required fields and values → sort by sensor/time → calculate 3-reading rolling average → apply R01–R04 → write `output/rolling-averages.csv`, `output/alerts.csv`, and `output/alert-summary.csv` → run six validation scenarios and save evidence.
