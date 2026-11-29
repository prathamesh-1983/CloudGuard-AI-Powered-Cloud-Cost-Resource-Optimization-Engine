import pandas as pd
def generate_recommendations(resources):
    out=[]
    for r in resources.to_dict("records"):
        rid=str(r.get("resource_id","unknown")); svc=str(r.get("service","")); cost=float(r.get("monthly_cost") or 0)
        cpu=r.get("cpu_utilization"); status=str(r.get("status","")).lower(); env=str(r.get("environment","")).lower()
        def add(cat,title,why,action,pct,confidence,severity):
            out.append(dict(resource_id=rid,category=cat,title=title,explanation=why,action=action,estimated_monthly_savings=round(cost*pct,2),confidence=confidence,severity=severity))
        if svc=="Amazon EC2" and cpu is not None and float(cpu)<10 and cost:
            add("rightsizing","Review oversized EC2 instance",f"{rid} averages {float(cpu):.1f}% CPU while costing ${cost:.2f}/month.","Review 14–30 days of CPU, memory and network metrics; consider a smaller instance after workload validation.",.35,.86,"high" if cpu<5 else "medium")
        if svc=="Amazon RDS" and cpu is not None and float(cpu)<10 and cost:
            add("rightsizing","Review underutilized database",f"{rid} averages {float(cpu):.1f}% CPU at ${cost:.2f}/month.","Check connections, memory, IOPS and peak-hour metrics before resizing.",.25,.78,"medium")
        if svc=="Amazon EBS" and status=="available" and cost:
            add("idle-resource","Investigate unattached EBS volume",f"{rid} is marked available and costs ${cost:.2f}/month.","Verify backup/retention needs, snapshot if required, then seek approval before deletion.",.90,.92,"high")
        if env in ("development","testing","test","staging") and svc=="Amazon EC2" and status=="running":
            add("scheduling","Schedule non-production compute",f"{rid} is running in {env}.","Consider an approved business-hours schedule after confirming team requirements.",.45,.74,"medium")
        if svc=="Amazon S3" and cost>20:
            add("storage-tiering","Review S3 storage lifecycle",f"{rid} costs ${cost:.2f}/month.","Analyse object age/access patterns and consider lifecycle policies; check retrieval fees and minimum duration.",.18,.65,"low")
    return pd.DataFrame(out).sort_values("estimated_monthly_savings",ascending=False).reset_index(drop=True) if out else pd.DataFrame(columns=["resource_id","category","title","explanation","action","estimated_monthly_savings","confidence","severity"])
