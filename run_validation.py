from pathlib import Path
import pandas as pd
from src.alerts_engine import analyze_readings
ROOT=Path(__file__).parent
inp=ROOT/'input/task2-simulated-readings.csv'
df=pd.read_csv(inp)
rows=[]; logs=[]

def record(tid, case, expected, observed, passed, evidence):
    rows.append({'test_id':tid,'test_case':case,'expected':expected,'observed':observed,'pass_fail':'PASS' if passed else 'FAIL','evidence':evidence})
    (ROOT/'evidence'/evidence).write_text(f'{tid} — {case}\nExpected: {expected}\nObserved: {observed}\nResult: {"PASS" if passed else "FAIL"}\n',encoding='utf-8')

# A01 full baseline
r,a=analyze_readings(df)
hp=a[a.alert_type=='HIGH_POWER_ROLLING_AVERAGE']
dq=a[a.alert_type=='DATA_QUALITY_MISSING']
obs=f'{len(df)} readings; {len(r)} rolling-average output rows; {len(hp)} rolling-average alerts (warning={(hp.severity=="WARNING").sum()}, critical={(hp.severity=="CRITICAL").sum()}); {len(dq)} data-quality alerts.'
record('T01','Normal input (184-row Task 02 output)','Process all 184 rows; calculate per-sensor 3-reading averages; alert only when average reaches 400 W or 450 W.',obs,len(r)==184 and r.rolling_avg_watts_3.notna().sum()>0,'T01-normal-run.txt')
# A02 below threshold
base='2026-02-01T00:00:00Z'
low=pd.DataFrame([{'timestamp':f'2026-02-01T0{i}:00:00Z','sensor_id':'TEST-LOW','watts':300,'voltage':10,'status':'open'} for i in range(3)])
r2,a2=analyze_readings(low); avg=float(r2.iloc[-1].rolling_avg_watts_3)
obs=f'final rolling average={avg:.2f} W; power alerts={(a2.alert_type=="HIGH_POWER_ROLLING_AVERAGE").sum()}.'
record('T02','Below-threshold rolling average (300 W)','No high-power alert when 3-reading rolling average is below 400 W.',obs,avg==300 and not (a2.alert_type=='HIGH_POWER_ROLLING_AVERAGE').any(),'T02-below-threshold.txt')
# A03 exact threshold boundaries
boundary=pd.DataFrame([{'timestamp':f'2026-02-02T0{i}:00:00Z','sensor_id':sid,'watts':w,'voltage':10,'status':'open'} for sid,w in [('TEST-400',400),('TEST-450',450)] for i in range(3)])
r3,a3=analyze_readings(boundary)
classes={sid: a3[(a3.sensor_id==sid)&(a3.alert_type=='HIGH_POWER_ROLLING_AVERAGE')].severity.tolist() for sid in ['TEST-400','TEST-450']}
obs=f'TEST-400={classes["TEST-400"]}; TEST-450={classes["TEST-450"]}.'
record('T03','Threshold boundary values (400 W and 450 W)','400 W average => WARNING; 450 W average => CRITICAL.',obs,classes=={'TEST-400':['WARNING'],'TEST-450':['CRITICAL']},'T03-threshold-boundaries.txt')
# A04 missing watts and voltage
missing=pd.DataFrame([{'timestamp':f'2026-02-03T0{i}:00:00Z','sensor_id':'TEST-MISSING','watts':(None if i==2 else 250),'voltage':(None if i==2 else 10),'status':'open'} for i in range(3)])
r4,a4=analyze_readings(missing)
dq4=a4[a4.alert_type=='DATA_QUALITY_MISSING']
obs=f'data-quality alerts={len(dq4)}; observed missing fields={dq4.iloc[0].observed_value if len(dq4) else "none"}; rolling average remains blank={pd.isna(r4.iloc[-1].rolling_avg_watts_3)}.'
record('T04','Missing measurement value','Retain missing watts/voltage; create data-quality warning; do not impute or calculate a 3-valid-reading average.',obs,len(dq4)==1 and pd.isna(r4.iloc[-1].rolling_avg_watts_3),'T04-missing-value.txt')
# A05 negative constraint
negative=pd.DataFrame([{'timestamp':'2026-02-04T00:00:00Z','sensor_id':'TEST-NEG','watts':-1,'voltage':10,'status':'open'}])
try: analyze_readings(negative); ok=False; observed='Input unexpectedly accepted.'
except ValueError as e: ok=True; observed=f'Rejected: {e}'
record('T05','Constraint violation (negative watts)','Reject negative watts with a clear validation error.',observed,ok and 'watts must be non-negative' in observed,'T05-negative-watts.txt')
# A06 empty
try: analyze_readings(pd.DataFrame(columns=['timestamp','sensor_id','watts','voltage','status'])); ok=False; observed='Empty input unexpectedly accepted.'
except ValueError as e: ok=True; observed=f'Rejected: {e}'
record('T06','Empty input','Reject empty input with “Input contains no readings.”',observed,ok and 'Input contains no readings.' in observed,'T06-empty-input.txt')

out=pd.DataFrame(rows)
out.to_csv(ROOT/'output/validation-results.csv',index=False)
(ROOT/'evidence/run-summary.txt').write_text(f'Validation cases: {len(out)}\nPassed: {(out.pass_fail=="PASS").sum()}\nFailed: {(out.pass_fail=="FAIL").sum()}\nBaseline readings: {len(df)}\nBaseline rolling-average alerts: {len(hp)}\nBaseline data-quality alerts: {len(dq)}\n',encoding='utf-8')
print(out.to_string(index=False))
print('\nBaseline readings:',len(df),'rolling-average alerts:',len(hp),'data quality:',len(dq))
