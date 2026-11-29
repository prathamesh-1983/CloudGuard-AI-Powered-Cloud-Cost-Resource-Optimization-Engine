from datetime import date,timedelta
import boto3
from config import AWS_PROFILE,AWS_REGION
def fetch_aws_costs(days=90):
    session=boto3.Session(profile_name=AWS_PROFILE,region_name=AWS_REGION) if AWS_PROFILE else boto3.Session(region_name=AWS_REGION)
    client=session.client("ce",region_name="us-east-1")
    end=date.today(); start=end-timedelta(days=days)
    response=client.get_cost_and_usage(TimePeriod={"Start":start.isoformat(),"End":end.isoformat()},Granularity="DAILY",Metrics=["UnblendedCost"],GroupBy=[{"Type":"DIMENSION","Key":"SERVICE"}])
    rows=[]
    for period in response.get("ResultsByTime",[]):
        for group in period.get("Groups",[]):
            rows.append(dict(usage_date=period["TimePeriod"]["Start"],service=group["Keys"][0],region=AWS_REGION,usage_type="AWS Cost Explorer",resource_id="account-service-aggregate",cost=float(group["Metrics"]["UnblendedCost"]["Amount"]),cpu_utilization=None,source="aws"))
    return rows
