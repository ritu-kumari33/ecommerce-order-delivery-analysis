"""
Generates a SIMULATED e-commerce order dataset (Jan-Dec 2025) for the
'E-commerce Order & Delivery Experience Analysis' project.
Fixed random seed -> fully reproducible. All data is synthetic.
"""
import numpy as np, pandas as pd, sqlite3

rng = np.random.default_rng(2025)
N_CUST, N_ORD = 3500, 12000

# ---------- Customers ----------
states = {
 # state: (region, weight, tier probabilities [T1,T2,T3])
 "Maharashtra": ("West", 12, [.55,.30,.15]), "Gujarat": ("West", 6, [.40,.40,.20]),
 "Delhi": ("North", 8, [.95,.05,0]), "Uttar Pradesh": ("North", 10, [.20,.40,.40]),
 "Punjab": ("North", 3, [.20,.45,.35]), "Karnataka": ("South", 9, [.60,.25,.15]),
 "Tamil Nadu": ("South", 8, [.45,.35,.20]), "Telangana": ("South", 6, [.60,.25,.15]),
 "Kerala": ("South", 4, [.30,.40,.30]), "West Bengal": ("East", 7, [.40,.30,.30]),
 "Bihar": ("East", 5, [.10,.30,.60]), "Jharkhand": ("East", 3, [.15,.35,.50]),
 "Odisha": ("East", 3, [.15,.35,.50]), "Madhya Pradesh": ("Central", 4, [.20,.40,.40]),
 "Chhattisgarh": ("Central", 2, [.10,.35,.55]), "Assam": ("Northeast", 3, [.15,.35,.50]),
 "Meghalaya": ("Northeast", 1, [.05,.25,.70]),
}
names = list(states)
w = np.array([states[s][1] for s in names], float); w /= w.sum()
cust_state = rng.choice(names, N_CUST, p=w)
cust_tier = [f"Tier {rng.choice([1,2,3], p=states[s][2])}" for s in cust_state]
customers = pd.DataFrame({
    "customer_id": [f"C{str(i).zfill(5)}" for i in range(1, N_CUST+1)],
    "state": cust_state,
    "region": [states[s][0] for s in cust_state],
    "city_tier": cust_tier})

# ---------- Orders ----------
# seasonality: festive Oct-Dec heavier
month_w = np.array([.8,.8,.9,.9,.95,.95,1,1.05,1.1,1.5,1.7,1.5]); month_w /= month_w.sum()
months = rng.choice(np.arange(1,13), N_ORD, p=month_w)
days = np.array([rng.integers(1, [31,28,31,30,31,30,31,31,30,31,30,31][m-1]+1) for m in months])
order_date = pd.to_datetime(dict(year=2025, month=months, day=days))

cust_idx = rng.integers(0, N_CUST, N_ORD)
cust = customers.iloc[cust_idx].reset_index(drop=True)

cats = ["Fashion","Footwear","Electronics","Home & Kitchen","Beauty","Grocery","Books"]
cat_p = [.24,.12,.20,.16,.11,.10,.07]
cat_val = {"Fashion":(5.9,.5),"Footwear":(6.9,.4),"Electronics":(8.1,.8),
           "Home & Kitchen":(6.8,.6),"Beauty":(5.8,.5),"Grocery":(5.7,.5),"Books":(5.5,.4)}
category = rng.choice(cats, N_ORD, p=cat_p)
value = np.array([np.exp(rng.normal(*cat_val[c])) for c in category]).round(0)
value = np.clip(value, 99, 120000)

payment = rng.choice(["UPI","COD","Card","Net Banking"], N_ORD, p=[.42,.30,.22,.06])
courier = rng.choice(["SwiftLine","RapidX","EcoShip","QuickMove"], N_ORD, p=[.30,.28,.22,.20])

# cancellation
p_cancel = np.where(payment=="COD", .11, .04)
cancelled = rng.random(N_ORD) < p_cancel

# SLA (promised days) by tier/region
sla_base = {"Tier 1":3,"Tier 2":4,"Tier 3":6}
promised_days = cust["city_tier"].map(sla_base).to_numpy()
promised_days = promised_days + np.where(cust["region"].isin(["Northeast"]), 3,
                                np.where(cust["region"].isin(["East","Central"]), 1, 0))
promised = order_date + pd.to_timedelta(promised_days, unit="D")

# probability of delay
reg_delay = cust["region"].map({"West":.08,"South":.09,"North":.12,"Central":.15,"East":.18,"Northeast":.30}).to_numpy()
tier_adj = cust["city_tier"].map({"Tier 1":0,"Tier 2":.03,"Tier 3":.07}).to_numpy()
cour_adj = pd.Series(courier).map({"SwiftLine":-.03,"RapidX":0,"EcoShip":.04,"QuickMove":.11}).to_numpy()
fest_adj = np.where(months>=10, .10, 0)
p_late = np.clip(reg_delay+tier_adj+cour_adj+fest_adj, .02, .75)
late = rng.random(N_ORD) < p_late
delay_days = np.where(late, 1 + rng.geometric(.45, N_ORD) - 1 + (months>=11), 0)
early = rng.choice([0,0,1], N_ORD)  # some orders arrive a day early
actual = promised + pd.to_timedelta(np.where(late, delay_days, -early), unit="D")
actual = actual.where(~cancelled, pd.NaT)

# returns (only delivered orders)
ret_p = pd.Series(category).map({"Fashion":.16,"Footwear":.14,"Electronics":.07,
        "Home & Kitchen":.05,"Beauty":.04,"Grocery":.02,"Books":.02}).to_numpy()
ret_p = ret_p + np.where(late, .03, 0)
returned = (rng.random(N_ORD) < ret_p) & (~cancelled)
reasons = {
 "Fashion":["Size/fit issue","Not as described","Damaged/defective","Changed mind"],
 "Footwear":["Size/fit issue","Not as described","Damaged/defective","Changed mind"],
 "Electronics":["Defective product","Not as described","Late delivery","Changed mind"],
 "Home & Kitchen":["Damaged/defective","Not as described","Late delivery","Changed mind"],
 "Beauty":["Not as described","Damaged/defective","Changed mind","Late delivery"],
 "Grocery":["Damaged/defective","Late delivery","Not as described","Changed mind"],
 "Books":["Damaged/defective","Wrong item","Changed mind","Late delivery"]}
rw = {"Fashion":[.5,.2,.15,.15],"Footwear":[.55,.2,.1,.15],"Electronics":[.35,.3,.15,.2],
      "Home & Kitchen":[.4,.25,.15,.2],"Beauty":[.35,.3,.2,.15],"Grocery":[.5,.25,.15,.1],"Books":[.5,.2,.2,.1]}
ret_reason = np.array([rng.choice(reasons[c], p=rw[c]) if r else "" for c,r in zip(category, returned)], dtype=object)
# late-delivery reason more common when order was late
for i in np.where(returned & late)[0]:
    if rng.random() < .35: ret_reason[i] = "Late delivery"

# review score (delivered only, ~65% leave a review)
base = rng.normal(4.35, .75, N_ORD) - np.where(late, 1.3, 0) - np.where(returned, 1.4, 0)
score = np.clip(np.rint(base), 1, 5).astype(float)
has_rev = (rng.random(N_ORD) < .65) & (~cancelled)
score = np.where(has_rev, score, np.nan)

orders = pd.DataFrame({
    "order_id": [f"ORD{str(i).zfill(6)}" for i in range(1, N_ORD+1)],
    "customer_id": cust["customer_id"],
    "order_date": order_date,
    "product_category": category,
    "order_value_inr": value.astype(int),
    "payment_method": payment,
    "courier_partner": courier,
    "order_status": np.where(cancelled, "Cancelled", "Delivered"),
    "promised_delivery_date": promised,
    "actual_delivery_date": actual,
    "return_flag": returned.astype(int),
    "return_reason": ret_reason,
    "review_score": score,
}).sort_values(["order_date","order_id"]).reset_index(drop=True)
orders["order_id"] = [f"ORD{str(i).zfill(6)}" for i in range(1, N_ORD+1)]

for c in ["order_date","promised_delivery_date","actual_delivery_date"]:
    orders[c] = pd.to_datetime(orders[c])

# ---------- Save ----------
fmt = orders.copy()
for c in ["order_date","promised_delivery_date","actual_delivery_date"]:
    fmt[c] = fmt[c].dt.strftime("%Y-%m-%d")
fmt.to_csv("data/orders.csv", index=False)
customers.to_csv("data/customers.csv", index=False)

# enriched flat file for Power BI
enr = orders.merge(customers, on="customer_id", how="left")
enr["delivery_days"] = (enr["actual_delivery_date"] - enr["order_date"]).dt.days
enr["delay_days"] = (enr["actual_delivery_date"] - enr["promised_delivery_date"]).dt.days.clip(lower=0)
enr["is_late"] = np.where(enr["actual_delivery_date"].isna(), np.nan, (enr["actual_delivery_date"] > enr["promised_delivery_date"]).astype(float))
enr["order_month"] = enr["order_date"].dt.month
for c in ["order_date","promised_delivery_date","actual_delivery_date"]:
    enr[c] = enr[c].dt.strftime("%Y-%m-%d")
enr.to_csv("data/orders_enriched.csv", index=False)

con = sqlite3.connect("data/ecommerce.db")
fmt.to_sql("orders", con, if_exists="replace", index=False)
customers.to_sql("customers", con, if_exists="replace", index=False)
con.close()
print(len(orders), "orders;", len(customers), "customers")
