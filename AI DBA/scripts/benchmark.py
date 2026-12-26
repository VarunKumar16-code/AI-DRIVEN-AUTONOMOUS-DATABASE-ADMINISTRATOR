import argparse, csv, statistics
from pathlib import Path
from ai_dba.db import connection, run_join_query

def main():
    p=argparse.ArgumentParser(); p.add_argument("--runs",type=int,default=5); args=p.parse_args()
    rows=[]
    with connection() as conn:
        for i in range(args.runs):
            rows.append({"mode":"baseline","run":i+1,"latency_seconds":round(run_join_query(conn),6)})
    Path("artifacts").mkdir(exist_ok=True)
    out=Path("artifacts/benchmark_results.csv")
    with out.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["mode","run","latency_seconds"]); w.writeheader(); w.writerows(rows)
    print(f"Runs: {len(rows)} | mean latency: {statistics.mean(r['latency_seconds'] for r in rows):.4f}s | saved: {out}")
if __name__=="__main__": main()
