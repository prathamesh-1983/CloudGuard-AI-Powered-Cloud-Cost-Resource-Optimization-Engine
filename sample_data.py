from datetime import date,timedelta
import random
import numpy as np
import pandas as pd
def generate_cost_data(days=180,seed=42):
    rng=np.random.default_rng(seed); random.seed(seed); rows=[]
    bases={"Amazon EC2":92,"Amazon S3":24,"Amazon RDS":58,"AWS Lambda":16,"Amazon CloudFront":31,"Amazon EBS":19}
    for i in range(days):
        day=date.today()-timedelta(days=days-i-1)
        for svc,base in bases.items():
            cost=max(0.2,base*(1.08 if day.weekday()<5 else .88)*rng.normal(1,.12)*(1+i*.0008)/30)
            if i in (days//3,days//3+1) and svc=="Amazon EC2": cost*=3.4
            if i==2*days//3 and svc=="Amazon RDS": cost*=2.7
            rows.append(dict(usage_date=day,service=svc,region=random.choice(["us-east-1","us-west-2","ap-south-1"]),usage_type="OnDemandUsage",resource_id=f"{svc.lower().replace(' ','-')}-{i%8+1}",cost=round(float(cost),2),cpu_utilization=round(float(rng.uniform(12,82)),1),source="sample"))
    return pd.DataFrame(rows)
def generate_resources():
    rows=[
    ("i-0ec2prod01","Amazon EC2","m5.large","us-east-1",145,7.5,18,"running","production"),
    ("i-0ec2prod02","Amazon EC2","t3.large","ap-south-1",82,12,31,"running","production"),
    ("i-0ec2dev01","Amazon EC2","m5.xlarge","us-east-1",205,3,12,"running","development"),
    ("db-prod-01","Amazon RDS","db.m5.large","us-east-1",220,68,74,"running","production"),
    ("db-test-01","Amazon RDS","db.t3.medium","ap-south-1",96,5,15,"running","testing"),
    ("vol-0ebs001","Amazon EBS","gp3-volume","us-east-1",22,None,None,"available","development"),
    ("vol-0ebs002","Amazon EBS","gp3-volume","ap-south-1",48,None,None,"available","production"),
    ("s3-archive-01","Amazon S3","standard-bucket","us-east-1",38,None,None,"running","production"),
    ("lambda-reporting","AWS Lambda","function","us-east-1",12,None,None,"running","production"),
    ("i-0ec2batch01","Amazon EC2","c5.large","us-west-2",115,78,66,"running","production")]
    return pd.DataFrame(rows,columns=["resource_id","service","resource_type","region","monthly_cost","cpu_utilization","memory_utilization","status","environment"])
