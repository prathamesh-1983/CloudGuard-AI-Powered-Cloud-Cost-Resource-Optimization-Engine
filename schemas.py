from datetime import date
from pydantic import BaseModel,Field
class CostRecordIn(BaseModel):
    usage_date:date
    service:str
    region:str="us-east-1"
    usage_type:str="Usage"
    resource_id:str="unknown"
    cost:float=Field(ge=0)
    cpu_utilization:float|None=Field(default=None,ge=0,le=100)
    source:str="api"
class ResourceIn(BaseModel):
    resource_id:str
    service:str
    resource_type:str
    region:str="us-east-1"
    monthly_cost:float=Field(ge=0)
    cpu_utilization:float|None=Field(default=None,ge=0,le=100)
    memory_utilization:float|None=Field(default=None,ge=0,le=100)
    status:str="running"
    environment:str="production"
