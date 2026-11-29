import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
def detect_cost_anomalies(df):
    if df.empty: return pd.DataFrame(columns=["usage_date","daily_cost","anomaly","anomaly_score"])
    daily=df.groupby("usage_date",as_index=False)["cost"].sum().rename(columns={"cost":"daily_cost"}).sort_values("usage_date")
    if len(daily)<10 or daily.daily_cost.nunique()<3:
        daily["anomaly"]=False; daily["anomaly_score"]=0.0; return daily
    model=IsolationForest(contamination=.04,random_state=42,n_estimators=150)
    x=daily[["daily_cost"]].values
    daily["anomaly"]=model.fit_predict(x)==-1
    daily["anomaly_score"]=np.round(-model.decision_function(x),4)
    return daily
