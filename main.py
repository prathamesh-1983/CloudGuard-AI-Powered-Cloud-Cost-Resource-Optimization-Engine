from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
import pandas as pd
from database import Base,engine,get_db
from models import CostRecord,Resource
from schemas import CostRecordIn,ResourceIn
from services.sample_data import generate_cost_data,generate_resources
from services.repository import seed_if_empty
from services.anomaly import detect_cost_anomalies
from services.optimizer import generate_recommendations
from services.forecast import forecast_monthly_cost
app=FastAPI(title="CloudGuard API",version="1.0.0",description="FinOps cost monitoring and optimization API")
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine); seed_if_empty(generate_cost_data().to_dict("records"),generate_resources().to_dict("records"))
@app.get("/")
def root(): return {"name":"CloudGuard API","status":"online","docs":"/docs"}
@app.get("/health")
def health(): return {"status":"healthy"}
@app.get("/costs/summary")
def summary(db:Session=Depends(get_db)):
    total=db.query(func.sum(CostRecord.cost)).scalar() or 0
    groups=db.query(CostRecord.service,func.sum(CostRecord.cost)).group_by(CostRecord.service).all()
    return {"total_cost":round(total,2),"by_service":[{"service":s,"cost":round(v,2)} for s,v in groups]}
@app.get("/costs")
def costs(limit:int=500,db:Session=Depends(get_db)):
    rows=db.query(CostRecord).order_by(CostRecord.usage_date.desc()).limit(min(limit,5000)).all()
    return [{"usage_date":r.usage_date.isoformat(),"service":r.service,"region":r.region,"cost":r.cost,"resource_id":r.resource_id} for r in rows]
@app.post("/costs")
def add_cost(x:CostRecordIn,db:Session=Depends(get_db)):
    obj=CostRecord(**x.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return {"id":obj.id,"message":"created"}
@app.get("/resources")
def resources(db:Session=Depends(get_db)):
    rows=db.query(Resource).all()
    return [{"resource_id":r.resource_id,"service":r.service,"resource_type":r.resource_type,"region":r.region,"monthly_cost":r.monthly_cost,"cpu_utilization":r.cpu_utilization,"status":r.status,"environment":r.environment} for r in rows]
@app.post("/resources")
def add_resource(x:ResourceIn,db:Session=Depends(get_db)):
    if db.query(Resource).filter_by(resource_id=x.resource_id).first(): raise HTTPException(409,"resource_id already exists")
    db.add(Resource(**x.model_dump())); db.commit(); return {"message":"created"}
@app.get("/analysis/anomalies")
def anomalies(db:Session=Depends(get_db)):
    rows=db.query(CostRecord).all(); df=pd.DataFrame([{"usage_date":r.usage_date,"cost":r.cost} for r in rows])
    out=detect_cost_anomalies(df)
    if not out.empty: out["usage_date"]=out.usage_date.astype(str)
    return out.to_dict("records")
@app.get("/analysis/forecast")
def forecast(db:Session=Depends(get_db)):
    rows=db.query(CostRecord).all(); df=pd.DataFrame([{"usage_date":r.usage_date,"cost":r.cost} for r in rows])
    out=forecast_monthly_cost(df)
    if not out.empty: out["date"]=out.date.astype(str)
    return out.to_dict("records")
@app.get("/recommendations")
def recommendations(db:Session=Depends(get_db)):
    rows=db.query(Resource).all()
    df=pd.DataFrame([{"resource_id":r.resource_id,"service":r.service,"resource_type":r.resource_type,"monthly_cost":r.monthly_cost,"cpu_utilization":r.cpu_utilization,"memory_utilization":r.memory_utilization,"status":r.status,"environment":r.environment} for r in rows])
    return generate_recommendations(df).to_dict("records")
