from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
st.set_page_config(page_title="AI-Driven DBA",page_icon="🧠",layout="wide")
st.title("AI-Driven DBA")
st.caption("Self-tuning PostgreSQL using Deep Reinforcement Learning")
st.info("Synopsis figures are reference targets, not measured results from this run.")
path=Path("artifacts/benchmark_results.csv")
if not path.exists():
    st.warning("No benchmark yet. Run: python -m scripts.benchmark --runs 5")
else:
    df=pd.read_csv(path)
    if df.empty: st.warning("Benchmark file is empty.")
    else:
        c1,c2,c3=st.columns(3)
        c1.metric("Mean query latency",f"{df.latency_seconds.mean():.4f} s")
        c2.metric("Benchmark runs",len(df))
        c3.metric("Best latency",f"{df.latency_seconds.min():.4f} s")
        st.plotly_chart(px.line(df,x="run",y="latency_seconds",markers=True,title="JOIN latency by run"),use_container_width=True)
        st.dataframe(df,use_container_width=True)
st.subheader("Synopsis reference targets")
a,b,c=st.columns(3); a.metric("Latency reduction target","38.6%"); b.metric("Throughput improvement target","2.45×"); c.metric("Cache hit ratio target","94.8%")
