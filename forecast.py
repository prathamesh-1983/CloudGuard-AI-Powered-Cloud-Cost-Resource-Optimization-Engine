import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
def forecast_monthly_cost(df,horizon_days=30):
    if df.empty: return pd.DataFrame(columns=["date","forecast_cost"])
    daily=df.groupby("usage_date",as_index=False)["cost"].sum().sort_values("usage_date")
    daily["t"]=np.arange(len(daily))
    model=LinearRegression().fit(daily[["t"]],daily["cost"])
    future=np.arange(len(daily),len(daily)+horizon_days)
    dates=pd.date_range(pd.to_datetime(daily.usage_date.max())+pd.Timedelta(days=1),periods=horizon_days)
    return pd.DataFrame({"date":dates,"forecast_cost":np.round(np.maximum(model.predict(future.reshape(-1,1)),0),2)})
