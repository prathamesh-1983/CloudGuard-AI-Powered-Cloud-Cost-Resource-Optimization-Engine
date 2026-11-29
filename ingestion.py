import pandas as pd
def normalize_cost_csv(file):
    df=pd.read_csv(file); required={"usage_date","service","cost"}
    missing=required-set(df.columns)
    if missing: raise ValueError("Missing required columns: "+", ".join(sorted(missing)))
    df["usage_date"]=pd.to_datetime(df.usage_date,errors="coerce").dt.date
    df["cost"]=pd.to_numeric(df.cost,errors="coerce")
    df=df.dropna(subset=["usage_date","service","cost"])
    if (df.cost<0).any(): raise ValueError("Cost values must be non-negative")
    defaults={"region":"unknown","usage_type":"Usage","resource_id":"uploaded-resource","cpu_utilization":None,"source":"csv"}
    for c,v in defaults.items():
        if c not in df: df[c]=v
    return df
def normalize_resource_csv(file):
    df=pd.read_csv(file); required={"resource_id","service","resource_type","monthly_cost","status"}
    missing=required-set(df.columns)
    if missing: raise ValueError("Missing required columns: "+", ".join(sorted(missing)))
    for c in ["monthly_cost","cpu_utilization","memory_utilization"]:
        if c in df: df[c]=pd.to_numeric(df[c],errors="coerce")
    for c,v in {"region":"unknown","environment":"unknown"}.items():
        if c not in df: df[c]=v
    return df
