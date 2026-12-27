Completed my SWYNEX IoT Internship Task 03: **Build Alerts**.

For this simulated energy-monitoring project, I built a Python-based alert engine that calculates a 3-reading rolling average for each sensor and generates warning or critical alerts when documented wattage thresholds are reached.

**What I implemented**
- Per-sensor rolling averages using Python and pandas
- Warning at a 3-reading average of 400 W and critical at 450 W
- Data-quality alerts for missing measurements without filling or guessing values
- CSV outputs, documented alert rules, and a local dashboard
- Six validation cases covering normal input, below-threshold values, threshold boundaries, missing values, negative readings, and empty input

The baseline processed 184 fictional readings and produced 5 rolling-average power alerts (4 warning and 1 critical). All six validation cases passed. Thresholds are illustrative for this exercise, not electrical safety limits. No live devices or production systems were accessed.

Project repository: [PASTE YOUR PUBLIC GITHUB REPOSITORY LINK]

#SWYNEX #Internship #IoT #Python #EnergyMonitoring #DataAnalytics

@SWYNEX Technologies
