"""Golden analysis for the Itqan Engineering brief: the kind of script 2-da-analyze writes, run on the clean CSVs.
Usage: DA_CLEAN_DIR=<clean dir> python3 analysis.py > answers.json
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "plugins", "eo-da", "skills", "2-da-analyze", "scripts"))
from datalib import load, group, share, ratio, months

sales, prod, cust, mkt, inv = load("Work Orders"), load("Services"), load("Clients"), load("BD Spend"), load("Capacity")
P = {p["Service Code"]: p for p in prod}
C = {c["Client ID"]: c for c in cust}
for r in sales:
    r["rev"] = r["Quantity"] * r["Unit Price (AED)"] * (1 - r["Discount %"] / 100)
    r["m"] = str(r["Order Date"])[:7]
ms = months(sales, "Order Date")
first3, last3 = ms[:3], ms[-3:]
out = {"rows_after_clean": len(sales), "net_revenue": round(sum(r["rev"] for r in sales))}
out["q1_channel_share_first3"] = share(group(sales, "Channel", "rev", lambda r: r["m"] in first3))
out["q1_channel_share_last3"] = share(group(sales, "Channel", "rev", lambda r: r["m"] in last3))
out["q2_roas_by_channel"] = ratio(group(sales, "Channel", "rev"), group(mkt, "Channel", "Spend (AED)"))
orders = {}
for r in sales:
    if r["Quantity"] > 0:
        orders.setdefault(r["Client ID"], set()).add(r["Work Order ID"])
per = {}
for cid, o in orders.items():
    per.setdefault(C[cid]["Acquisition Channel"], []).append(len(o))
out["q3_orders_per_customer_by_acquisition"] = {k: round(sum(v) / len(v), 2) for k, v in sorted(per.items(), key=lambda x: -sum(x[1]) / len(x[1]))}
top = sorted(group(sales, "Service Code", "rev").items(), key=lambda x: -x[1])[:5]
out["q4_top_skus"] = [[s, P[s]["Service Name"], round(v)] for s, v in top]
# days of cover = 30 x Available Hours / Avg Monthly Hours Billed; under = Available < Required
cover = sorted([[i["Service Code"], P[i["Service Code"]]["Service Name"], i["Available Hours"], i["Required Hours"], round(30 * i["Available Hours"] / i["Avg Monthly Hours Billed"]), i["Available Hours"] < i["Required Hours"]] for i in inv], key=lambda x: x[4])
out["q5_under_reorder_count"] = sum(1 for c in cover if c[5])
out["q5_lowest_cover"] = cover[:3]
out["q5_highest_cover"] = cover[-1]
print(json.dumps(out, ensure_ascii=False, indent=1))
