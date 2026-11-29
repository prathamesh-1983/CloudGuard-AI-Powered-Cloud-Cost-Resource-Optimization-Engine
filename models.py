from sqlalchemy import Column,Integer,String,Float,Date,DateTime
from sqlalchemy.sql import func
from database import Base
class CostRecord(Base):
    __tablename__="cost_records"
    id=Column(Integer,primary_key=True)
    usage_date=Column(Date,index=True,nullable=False)
    service=Column(String(120),index=True,nullable=False)
    region=Column(String(80),default="us-east-1")
    usage_type=Column(String(120),default="Usage")
    resource_id=Column(String(160),default="unknown")
    cost=Column(Float,nullable=False)
    cpu_utilization=Column(Float,nullable=True)
    source=Column(String(40),default="sample")
    created_at=Column(DateTime(timezone=True),server_default=func.now())
class Resource(Base):
    __tablename__="resources"
    id=Column(Integer,primary_key=True)
    resource_id=Column(String(160),unique=True,index=True,nullable=False)
    service=Column(String(120),nullable=False)
    resource_type=Column(String(120),nullable=False)
    region=Column(String(80),default="us-east-1")
    monthly_cost=Column(Float,nullable=False)
    cpu_utilization=Column(Float,nullable=True)
    memory_utilization=Column(Float,nullable=True)
    status=Column(String(40),default="running")
    environment=Column(String(40),default="production")
