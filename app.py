import streamlit as st
import pandas as pd
import plotly.express as px
from database import Base,engine
from services.sample_data import generate_cost_data,generate_resources
from services.repository import seed_if_empty,get_costs,get_resources,replace_costs,replace_resources
from services.anomaly import detect_cost_anomalies
from services.optimizer import generate_recommendations
from services.forecast import forecast_monthly_cost
from services.ingestion import normalize_cost_csv,normalize_resource_csv
from services.aws_connector import fetch_aws_costs
from config import AWS_COST_EXPLORER_ENABLED

st.set_page_config(page_title="CloudGuard | FinOps Intelligence",page_icon="☁️",layout="wide")
Base.metadata.create_all(bind=engine)
seed_if_empty(generate_cost_data().to_dict("records"),generate_resources().to_dict("records"))
st.markdown("""
<style>
[data-testid="stAppViewContainer"]{background:#0b1020}
[data-testid="stSidebar"]{background:#111a2e}
.block-container{padding-top:2.4rem;max-width:1500px}
.cg-title{font-size:30px;font-weight:750;color:#f4f7ff;line-height:1.15;margin:0 0 0.35rem;overflow:visible}
.cg-muted{color:#9fb0ca;font-size:13px}
div[data-testid="stMetric"]{background:#121d33;border:1px solid #263858;padding:14px;border-radius:12px}
</style>
""",unsafe_allow_html=True)
def money(v): return f"${float(v):,.2f}"
def header(title,sub):
    st.markdown(f'<div class="cg-title">{title}</div><div class="cg-muted">{sub}</div>',unsafe_allow_html=True); st.write("")
with st.sidebar:
    st.markdown("## ☁️ CloudGuard")
    st.caption("FinOps Intelligence Platform")
    page=st.radio("WORKSPACE",["Overview","Cost Explorer","Anomaly Detection","Resource Optimizer","Forecasting","Data Center","AWS Connection","About"])
    st.divider(); st.success("Sample data mode")
costs=get_costs(); resources=get_resources()
if costs.empty:
    st.warning("No billing records. Import data in Data Center."); st.stop()
total=costs.cost.sum(); latest=pd.to_datetime(costs.usage_date).max()
recent=costs[pd.to_datetime(costs.usage_date)>=latest-pd.Timedelta(days=29)]
prior=costs[(pd.to_datetime(costs.usage_date)<latest-pd.Timedelta(days=29))&(pd.to_datetime(costs.usage_date)>=latest-pd.Timedelta(days=59))]
change=((recent.cost.sum()-prior.cost.sum())/prior.cost.sum()*100) if prior.cost.sum() else 0
recs=generate_recommendations(resources); savings=recs.estimated_monthly_savings.sum() if not recs.empty else 0
def metrics():
    a,b,c,d=st.columns(4)
    a.metric("Tracked cloud spend",money(total))
    b.metric("Last 30 days",money(recent.cost.sum()),f"{change:+.1f}% vs prior period")
    c.metric("Potential monthly savings",money(savings))
    d.metric("Resources monitored",len(resources))
if page=="Overview":
    header("Cloud intelligence overview","A unified view of cloud expenditure, anomalies and optimization opportunities.")
    metrics(); left,right=st.columns([1.5,1])
    daily=costs.groupby("usage_date",as_index=False).cost.sum(); daily["usage_date"]=pd.to_datetime(daily.usage_date)
    with left:
        st.subheader("Cloud spend trend")
        fig=px.area(daily,x="usage_date",y="cost",template="plotly_dark",color_discrete_sequence=["#4f8cff"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",yaxis_title="Daily cost (USD)",xaxis_title="")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.subheader("Spend by service")
        by=costs.groupby("service",as_index=False).cost.sum()
        fig=px.pie(by,names="service",values="cost",hole=.6,template="plotly_dark")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)"); st.plotly_chart(fig,use_container_width=True)
    st.subheader("Priority optimization opportunities")
    if recs.empty: st.info("No recommendations for current inventory.")
    else: st.dataframe(recs.head(5)[["resource_id","title","severity","estimated_monthly_savings","confidence"]],use_container_width=True,hide_index=True)
    st.caption("Savings are estimates from heuristic rules, not guaranteed reductions.")
elif page=="Cost Explorer":
    header("Cost Explorer","Explore expenditure by service and time window.")
    c1,c2=st.columns(2); services=["All"]+sorted(costs.service.unique())
    service=c1.selectbox("Service",services); days=c2.selectbox("Time window",[30,60,90,180],index=3)
    view=costs.copy(); view["usage_date"]=pd.to_datetime(view.usage_date)
    view=view[view.usage_date>=view.usage_date.max()-pd.Timedelta(days=days-1)]
    if service!="All": view=view[view.service==service]
    grouped=view.groupby(["usage_date","service"],as_index=False).cost.sum()
    fig=px.line(grouped,x="usage_date",y="cost",color="service",template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",yaxis_title="Cost (USD)")
    st.plotly_chart(fig,use_container_width=True); st.dataframe(view,use_container_width=True,hide_index=True)
    st.download_button("Download filtered CSV",view.to_csv(index=False).encode(),"cloudguard_costs.csv","text/csv")
elif page=="Anomaly Detection":
    header("AI anomaly detection","Isolation Forest flags statistically unusual daily expenditure.")
    result=detect_cost_anomalies(costs); flagged=result[result.anomaly]
    a,b,c=st.columns(3); a.metric("Days analysed",len(result)); b.metric("Anomalies detected",len(flagged)); c.metric("Highest anomaly score",f"{result.anomaly_score.max():.3f}" if len(result) else "—")
    fig=px.scatter(result,x="usage_date",y="daily_cost",color="anomaly",color_discrete_map={True:"#ff5b6e",False:"#4f8cff"},hover_data=["anomaly_score"],template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)"); st.plotly_chart(fig,use_container_width=True)
    st.dataframe(flagged.sort_values("anomaly_score",ascending=False),use_container_width=True,hide_index=True)
    st.info("Anomaly means statistical unusualness, not proof of waste or fraud. Investigate the services and usage behind each event.")
elif page=="Resource Optimizer":
    header("Resource optimizer","Transparent recommendations based on resource utilization, status and environment.")
    st.metric("Estimated monthly savings opportunity",money(savings))
    if recs.empty: st.success("No recommendations generated.")
    for _,r in recs.iterrows():
        with st.expander(f"{r.title} · {r.resource_id} · {money(r.estimated_monthly_savings)}/mo"):
            st.write(r.explanation); st.markdown("**Recommended action:** "+r.action)
            st.caption(f"{r.category} · {r.severity} · confidence heuristic {r.confidence:.0%}")
    if not recs.empty: st.download_button("Export recommendations",recs.to_csv(index=False).encode(),"cloudguard_recommendations.csv","text/csv")
    st.subheader("Resource inventory"); st.dataframe(resources,use_container_width=True,hide_index=True)
    st.warning("CloudGuard never automatically stops, resizes or deletes resources. Human approval is required.")
elif page=="Forecasting":
    header("Cloud spend forecasting","A 30-day baseline forecast using linear regression.")
    forecast=forecast_monthly_cost(costs,30); predicted=forecast.forecast_cost.sum() if not forecast.empty else 0
    a,b=st.columns(2); a.metric("Forecast next 30 days",money(predicted)); b.metric("Forecast daily average",money(forecast.forecast_cost.mean() if len(forecast) else 0))
    hist=costs.groupby("usage_date",as_index=False).cost.sum(); hist["date"]=pd.to_datetime(hist.usage_date)
    hist=hist[["date","cost"]].rename(columns={"cost":"amount"}); hist["series"]="Historical"
    future=forecast.rename(columns={"forecast_cost":"amount"}); future["series"]="Forecast"
    combo=pd.concat([hist[["date","amount","series"]],future[["date","amount","series"]]])
    fig=px.line(combo,x="date",y="amount",color="series",template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",yaxis_title="Daily cost (USD)")
    st.plotly_chart(fig,use_container_width=True)
    st.caption("Baseline only; seasonality, credits, taxes and usage changes affect actual invoices.")
elif page=="Data Center":
    header("Data center","Import billing records and resource inventory from CSV.")
    st.markdown("**Cost CSV required:** `usage_date`, `service`, `cost`. Optional: `region`, `usage_type`, `resource_id`, `cpu_utilization`.")
    up=st.file_uploader("Upload cost CSV",type=["csv"],key="cost")
    if up and st.button("Import cost records"):
        try:
            df=normalize_cost_csv(up); replace_costs(df); st.success(f"Imported {len(df)} records."); st.rerun()
        except Exception as e: st.error(str(e))
    st.divider()
    st.markdown("**Resource CSV required:** `resource_id`, `service`, `resource_type`, `monthly_cost`, `status`. Optional: `region`, `cpu_utilization`, `memory_utilization`, `environment`.")
    ru=st.file_uploader("Upload resource inventory CSV",type=["csv"],key="resources")
    if ru and st.button("Import resources"):
        try:
            df=normalize_resource_csv(ru); replace_resources(df); st.success(f"Imported {len(df)} resources."); st.rerun()
        except Exception as e: st.error(str(e))
    a,b=st.columns(2)
    if a.button("Restore sample costs"): replace_costs(generate_cost_data().to_dict("records")); st.rerun()
    if b.button("Restore sample resources"): replace_resources(generate_resources().to_dict("records")); st.rerun()
    st.caption("CSV import replaces the respective dataset to avoid mixing sample and uploaded data.")
elif page=="AWS Connection":
    header("AWS connection","Optional read-only AWS Cost Explorer integration.")
    st.warning("Use a dedicated least-privilege IAM identity. CloudGuard only reads billing data.")
    st.markdown("Configure AWS CLI credentials, then set `AWS_PROFILE`, `AWS_REGION` and `AWS_COST_EXPLORER_ENABLED=true` in `.env`.")
    if st.button("Test connection and import last 90 days",disabled=not AWS_COST_EXPLORER_ENABLED):
        try:
            rows=fetch_aws_costs(90)
            if rows: replace_costs(pd.DataFrame(rows)); st.success(f"Imported {len(rows)} daily service records."); st.rerun()
            else: st.info("AWS returned no records.")
        except Exception as e: st.error(f"AWS request failed: {e}")
    if not AWS_COST_EXPLORER_ENABLED: st.info("Integration disabled. Enable it in .env after configuring AWS credentials.")
else:
    header("About CloudGuard","Portfolio-grade FinOps engineering application.")
    st.markdown("""
    **Problem:** Cloud bills grow because of idle resources, oversized instances, unexpected usage spikes and poor cost visibility.

    **Solution:** CloudGuard combines billing analytics, unsupervised anomaly detection, baseline forecasting and transparent resource optimization rules.

    **Boundaries:** sample data is synthetic; Isolation Forest flags statistical outliers; linear regression is a baseline; recommendations are advisory estimates. AWS Cost Explorer is optional and read-only.
    """)
    st.code("streamlit run app.py\nuvicorn api.main:app --reload --port 8000",language="bash")
