import pandas as pd
from database import SessionLocal
from models import CostRecord,Resource
def seed_if_empty(cost_df,resource_df):
    with SessionLocal() as db:
        if db.query(CostRecord).count()==0: db.bulk_insert_mappings(CostRecord,cost_df)
        if db.query(Resource).count()==0: db.bulk_insert_mappings(Resource,resource_df)
        db.commit()
def get_costs():
    with SessionLocal() as db:
        rows=db.query(CostRecord).order_by(CostRecord.usage_date).all()
        return pd.DataFrame([dict(usage_date=r.usage_date,service=r.service,region=r.region,usage_type=r.usage_type,resource_id=r.resource_id,cost=r.cost,cpu_utilization=r.cpu_utilization,source=r.source) for r in rows])
def get_resources():
    with SessionLocal() as db:
        rows=db.query(Resource).all()
        return pd.DataFrame([dict(resource_id=r.resource_id,service=r.service,resource_type=r.resource_type,region=r.region,monthly_cost=r.monthly_cost,cpu_utilization=r.cpu_utilization,memory_utilization=r.memory_utilization,status=r.status,environment=r.environment) for r in rows])
def replace_costs(df):
    x=df.copy(); x["usage_date"]=pd.to_datetime(x.usage_date).dt.date
    with SessionLocal() as db:
        db.query(CostRecord).delete(); db.bulk_insert_mappings(CostRecord,x.to_dict("records")); db.commit()
def replace_resources(df):
    with SessionLocal() as db:
        db.query(Resource).delete(); db.bulk_insert_mappings(Resource,df.to_dict("records")); db.commit()
