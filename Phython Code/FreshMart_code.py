# Databricks notebook source
# MAGIC %md
# MAGIC # FreshMart: Why Is Our Basket Getting Smaller?
# MAGIC Business Analysis assignment. One notebook, six tasks:
# MAGIC 1. Define and scope the problem
# MAGIC 2. Stakeholders and hypotheses (written in the report)
# MAGIC 3. Data preparation and quality
# MAGIC 4. Analyse and segment
# MAGIC 5. Findings and root cause
# MAGIC 6. Recommendation support (impact sizing and test design)
# MAGIC
# MAGIC Data: FreshMart_Dataset.xlsx (sheets Transactions, Stores, Stockouts).
# MAGIC Change `DATA_PATH` in the next cell to where the file is stored.

# COMMAND ----------

# MAGIC %md
# MAGIC 0. Import libraries and set the file path

# COMMAND ----------

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

##Change this to the location of the workbook (Databricks: a Volume or Workspace path)
DATA_PATH = "FreshMart_Dataset.xlsx"

##Colours used in every chart
NAVY, TEAL, AMBER, RED, GREY = "#0B3445", "#0E7C86", "#F2A900", "#D64550", "#6C7A89"

##display() exists in Databricks; elsewhere fall back to print
try:
    display
except NameError:
    def display(x):
        print(x.to_string() if hasattr(x, "to_string") else x)

##Chart style: one message per chart, no clutter
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#E6EBEE", "axes.axisbelow": True, "font.size": 10})

# COMMAND ----------

# MAGIC %md
# MAGIC # Task 3: Data preparation and quality
# MAGIC 1. Load the three tables and inspect them

# COMMAND ----------

txn = pd.read_excel(DATA_PATH, "Transactions")
stores = pd.read_excel(DATA_PATH, "Stores")
stock = pd.read_excel(DATA_PATH, "Stockouts")

for name, df in [("Transactions", txn), ("Stores", stores), ("Stockouts", stock)]:
    print(f"{name}: {df.shape[0]:,} rows x {df.shape[1]} columns")

display(txn.head())
display(txn.dtypes)

# COMMAND ----------

# MAGIC %md
# MAGIC 2. Profile the data: missing values, duplicates, odd values, broken links

# COMMAND ----------

##Date coverage
print("Dates:", txn["transaction_date"].min(), "to", txn["transaction_date"].max())

##Missing values (customer_id is expected to be blank for non-members)
display(txn.isnull().sum())

##Duplicate transaction IDs
print("Duplicate transaction_id:", txn["transaction_id"].duplicated().sum())

##Values that make no sense
print("Zero or negative items or value:", ((txn["num_items"] <= 0) | (txn["basket_value_zar"] <= 0)).sum())
display(txn[["num_items", "basket_value_zar"]].describe())

##A blank customer_id should mean "not a loyalty member"
mismatch = ((txn["is_loyalty_member"] == "Yes") != txn["customer_id"].notna()).sum()
print("Loyalty flag disagrees with customer_id:", mismatch)
print("Share of transactions with no customer_id:", round(txn["customer_id"].isna().mean() * 100, 1), "%")

##Does the weekday label match the date?
wrong_day = (pd.to_datetime(txn["transaction_date"]).dt.day_name() != txn["day_of_week"]).sum()
print("Weekday label does not match the date:", wrong_day)

##Broken links: every transaction store must exist in Stores
print("Transactions with unknown store_id:", (~txn["store_id"].isin(stores["store_id"])).sum())

##Different stores that share a name (join on store_id, never on name)
print("Stores sharing a name with another store:", stores["store_name"].duplicated(keep=False).sum())

##Do loyalty customers come back? (decides whether customer-level cohorts are possible)
trips_per_member = txn["customer_id"].notna().sum() / txn["customer_id"].nunique()
print("Trips per loyalty customer ID:", round(trips_per_member, 3), "-> IDs almost never repeat")

##Stockouts coverage
print("Stockout events:", len(stock), "| stores:", stock["store_id"].nunique(),
      "| categories:", stock["category"].unique().tolist())
print("Stockout dates:", stock["date"].min(), "to", stock["date"].max())

##Data quality notes:
##- The data is clean: no duplicates, nulls or non-positive values; weekday labels match.
##- Blank customer_id = non-member (matches the flag exactly), so it is kept and labelled.
##- 12 stores share a name with another store, so all joins use store_id.
##- Loyalty IDs almost never repeat, so we cannot follow the same household over time.
##- Stockouts cover only 6 stores, all Household Cleaning, all at weekends, from 6 Sep.

# COMMAND ----------

# MAGIC %md
# MAGIC 3. Create the derived fields

# COMMAND ----------

t = txn.copy()
t["date"] = pd.to_datetime(t["transaction_date"])
t["month"] = t["date"].dt.month
t["half"] = np.where(t["month"] <= 6, "H1", "H2")                     # Jan-Jun vs Jul-Dec
t["quarter"] = (t["month"] - 1) // 3 + 1
t["weekend"] = t["date"].dt.dayofweek >= 5
t["value_per_item"] = t["basket_value_zar"] / t["num_items"]

##Trip type: top-up (5 items or fewer) vs main shop (6 or more)
t["small"] = t["num_items"] <= 5
t["trip"] = np.where(t["small"], "Top-up (1-5 items)", "Main shop (6+ items)")

##Basket-size bands
t["value_band"] = pd.cut(t["basket_value_zar"], [0, 100, 200, 300, 400, 500, 5000],
                         labels=["<R100", "R100-200", "R200-300", "R300-400", "R400-500", "R500+"])

##Join the Stores table (store_id is the key)
t = t.merge(stores, on="store_id", how="left")
t["competitor_date"] = pd.to_datetime(t["competitor_open_date"])
t["post_competitor"] = (t["date"] >= t["competitor_date"]).fillna(False)

##Flag transactions on a store-day with a stockout
stock_days = (stock.assign(date=pd.to_datetime(stock["date"]))[["store_id", "date"]]
              .drop_duplicates().assign(stockout_day=1))
t = t.merge(stock_days, on=["store_id", "date"], how="left")
t["stockout_day"] = t["stockout_day"].fillna(0)

display(t.head())
print("Rows after joins (must still be", len(txn), "):", len(t))

# COMMAND ----------

# MAGIC %md
# MAGIC # Task 1: Define and scope the problem
# MAGIC Metric: average basket value = basket_value_zar per transaction. Also tracked: items per basket,
# MAGIC transactions, revenue. Compared by month, and first half (H1) vs second half (H2) of 2025.

# COMMAND ----------

monthly = t.groupby("month").agg(
    transactions=("transaction_id", "size"),
    avg_basket=("basket_value_zar", "mean"),
    avg_items=("num_items", "mean"),
    revenue=("basket_value_zar", "sum"),
    topup_share=("small", "mean")).reset_index()
display(monthly.round(2))

halves = t.groupby("half").agg(
    transactions=("transaction_id", "size"),
    avg_basket=("basket_value_zar", "mean"),
    avg_items=("num_items", "mean"),
    revenue=("basket_value_zar", "sum"),
    topup_share=("small", "mean"))
display(halves.round(3))

change = halves.loc["H2"] / halves.loc["H1"] - 1
print("H1 to H2 change:")
print("  Average basket:", round(change["avg_basket"] * 100, 1), "%")
print("  Items per basket:", round(change["avg_items"] * 100, 1), "%")
print("  Transactions:", round(change["transactions"] * 100, 1), "%")
print("  Revenue:", round(change["revenue"] * 100, 1), "%")

jan_dec = monthly.iloc[-1] / monthly.iloc[0] - 1
print("Jan to Dec: basket", round(jan_dec["avg_basket"] * 100, 1), "%, transactions",
      round(jan_dec["transactions"] * 100, 1), "%, revenue", round(jan_dec["revenue"] * 100, 1), "%")

##The decline is real: visits are up, the basket is down, so revenue falls.

# COMMAND ----------

##Chart: indexed to January = 100
fig, ax = plt.subplots(figsize=(10, 4.5))
for col, label, colour in [("transactions", "Transactions", TEAL), ("avg_basket", "Average basket", RED), ("revenue", "Revenue", NAVY)]:
    ax.plot(monthly["month"], monthly[col] / monthly[col].iloc[0] * 100, marker="o", lw=2.5, color=colour, label=label)
ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_ylabel("Index (January = 100)")
ax.set_title("Visits up, basket down, revenue down", loc="left", fontweight="bold", color=NAVY)
ax.legend(frameon=False)
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC # Task 4: Analyse and segment
# MAGIC 1. Distribution and trip type: is the average falling because everyone spends less,
# MAGIC or because the mix of small vs large trips is changing?

# COMMAND ----------

##Share of baskets in each value band, by half
display(pd.crosstab(t["half"], t["value_band"], normalize="index").round(3))

##Trip type: number of trips and average basket
trip_counts = t.groupby(["half", "trip"]).size().unstack()
display(trip_counts)
print("Change in trip counts H1 to H2:")
display(((trip_counts.loc["H2"] / trip_counts.loc["H1"] - 1) * 100).round(1))

display(t.groupby("trip").agg(trips=("month", "size"), avg_basket=("basket_value_zar", "mean"),
                              avg_items=("num_items", "mean")).round(2))

##Average basket within each trip type, by month (is each trip type itself getting smaller?)
trip_value = t.pivot_table(index="month", columns="trip", values="basket_value_zar", aggfunc="mean").round(1)
display(trip_value)

##Findings: all growth in visits is top-up trips; main-shop trips fell.
##Top-up baskets stay about R77; main-shop baskets slip.

# COMMAND ----------

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
trip_counts.T.plot(kind="bar", ax=axes[0], color=[TEAL, AMBER], rot=0)
axes[0].set_title("Main-shop trips fell, top-up trips grew", loc="left", fontweight="bold", color=NAVY)
axes[0].set_ylabel("Number of trips (sample)"); axes[0].set_xlabel("")
axes[1].plot(monthly["month"], monthly["topup_share"] * 100, marker="o", lw=2.5, color=RED)
axes[1].set_title("Top-up share of trips keeps rising", loc="left", fontweight="bold", color=NAVY)
axes[1].set_ylabel("% of trips with 5 items or fewer"); axes[1].set_xlabel("Month")
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC 2. Mix vs rate: how much of the fall is a change in WHICH trips are made (mix),
# MAGIC and how much is each trip type getting smaller (rate)? This guards against Simpson's paradox.

# COMMAND ----------

g = t.groupby(["half", "small"]).agg(n=("month", "size"), avg=("basket_value_zar", "mean")).reset_index()
h1 = g[g["half"] == "H1"].set_index("small")
h2 = g[g["half"] == "H2"].set_index("small")
w1 = h1["n"] / h1["n"].sum()      # share of trips of each type in H1
w2 = h2["n"] / h2["n"].sum()      # share of trips of each type in H2

mix_effect = ((w2 - w1) * h1["avg"]).sum()       # change in mix, at H1 baskets
rate_effect = (w2 * (h2["avg"] - h1["avg"])).sum()  # change in basket within each type, at H2 mix
total = mix_effect + rate_effect

print(f"Total fall in average basket: R{total:.1f}")
print(f"Mix effect:  R{mix_effect:.1f} ({mix_effect / total * 100:.0f}%)")
print(f"Rate effect: R{rate_effect:.1f} ({rate_effect / total * 100:.0f}%)")
print(f"Top-up share of trips: {w1[True] * 100:.1f}% -> {w2[True] * 100:.1f}%")

##About three-quarters of the fall is the shift to top-up trips, not smaller trips.

# COMMAND ----------

# MAGIC %md
# MAGIC 3. Segment by loyalty status, format, province, payment method and weekday
# MAGIC (does the picture change, or are these red herrings?)

# COMMAND ----------

for col in ["is_loyalty_member", "store_format", "province", "payment_method"]:
    table = t.pivot_table(index=col, columns="half", values="basket_value_zar", aggfunc="mean")
    table["change_pct"] = (table["H2"] / table["H1"] - 1) * 100
    print(f"\nAverage basket by {col}")
    display(table.round(1))

weekday = t.pivot_table(index="day_of_week", columns="half", values="basket_value_zar", aggfunc="mean")
weekday["change_pct"] = (weekday["H2"] / weekday["H1"] - 1) * 100
display(weekday.round(1))

print("Share of trips by loyalty members:",
      {k: round((t[t["half"] == k]["is_loyalty_member"] == "Yes").mean() * 100, 1) for k in ["H1", "H2"]})

##Format, province, payment method and weekday all fall by a similar amount: red herrings.
##Non-members fell more than members, but the member share of trips is stable (45% to 44%).
##Gauteng looks worse only because 7 of the 12 competitor stores are in Gauteng.

# COMMAND ----------

# MAGIC %md
# MAGIC # Task 5: Test the hypotheses
# MAGIC H1 Competition: a discounter opened near 12 stores (Aug to Oct)

# COMMAND ----------

##Compare each competitor store 60 days before vs 60 days after its opening,
##against stores with no competitor over the same dates (difference-in-differences)
no_comp = t[t["has_nearby_competitor"] == "No"]
window = pd.Timedelta(days=60)
rows = []
for store_id, d in t[t["has_nearby_competitor"] == "Yes"].groupby("store_id"):
    opened = d["competitor_date"].iloc[0]
    pre = d[(d["date"] >= opened - window) & (d["date"] < opened)]
    post = d[(d["date"] >= opened) & (d["date"] < opened + window)]
    ctrl_pre = no_comp[(no_comp["date"] >= opened - window) & (no_comp["date"] < opened)]
    ctrl_post = no_comp[(no_comp["date"] >= opened) & (no_comp["date"] < opened + window)]
    did = (post["basket_value_zar"].mean() - pre["basket_value_zar"].mean()) \
        - (ctrl_post["basket_value_zar"].mean() - ctrl_pre["basket_value_zar"].mean())
    did_small = (post["small"].mean() - pre["small"].mean()) - (ctrl_post["small"].mean() - ctrl_pre["small"].mean())
    rows.append({"store_id": store_id, "opened": opened.date(), "basket_pre": pre["basket_value_zar"].mean(),
                 "basket_post": post["basket_value_zar"].mean(), "did": did, "topup_share_did": did_small,
                 "txn_ratio": len(post) / len(pre)})

did_table = pd.DataFrame(rows).sort_values("did")
display(did_table.round(2))

mean_did = did_table["did"].mean()
se = did_table["did"].std() / np.sqrt(len(did_table))
print(f"Average extra fall in basket after an opening: R{mean_did:.1f} (standard error {se:.1f}, t = {mean_did / se:.1f})")
print("Stores with a negative effect:", (did_table["did"] < 0).sum(), "of", len(did_table))
print("Top-up share change:", round(did_table["topup_share_did"].mean() * 100, 1), "percentage points")
print("Transactions after / before:", round(did_table["txn_ratio"].mean(), 2))

##Competition is supported: baskets fall in 12 of 12 stores while footfall holds up.
##Caveat: openings fall between Aug and Oct only, so this is a timing comparison, not a controlled experiment.

# COMMAND ----------

fig, ax = plt.subplots(figsize=(9, 5))
d = did_table.sort_values("did", ascending=False)
ax.barh(d["store_id"], d["did"], color=RED)
ax.set_xlabel("Extra change in average basket vs no-competitor stores (R)")
ax.set_title("Baskets fell in all 12 stores where a discounter opened", loc="left", fontweight="bold", color=NAVY)
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC H2 Stockouts: do baskets shrink on days a category was out of stock?

# COMMAND ----------

print("Stockout events:", len(stock), "| store-days:", len(stock_days), "| transactions on those days:", int(t["stockout_day"].sum()))

##Fair comparison: the same 6 stores, weekend days only, since the first stockout (6 Sep)
stock_stores = t[t["store_id"].isin(stock["store_id"]) & (t["date"] >= "2025-09-06")]
weekend = stock_stores[stock_stores["weekend"]]
out_day = weekend[weekend["stockout_day"] == 1]
normal_day = weekend[weekend["stockout_day"] == 0]
stock_gap = out_day["basket_value_zar"].mean() - normal_day["basket_value_zar"].mean()
print(f"Average basket on stockout weekend days: R{out_day['basket_value_zar'].mean():.0f}")
print(f"Average basket on other weekend days, same stores: R{normal_day['basket_value_zar'].mean():.0f}")
print(f"Gap: R{stock_gap:.1f} on {len(out_day)} transactions")

##Stockouts are supported but small: a real effect on affected days, only about 2% of the total fall.

# COMMAND ----------

# MAGIC %md
# MAGIC H3 Chain-wide drift: what happened in stores with no competitor and no stockouts?

# COMMAND ----------

control_ids = set(stores[(stores["has_nearby_competitor"] == "No") & (~stores["store_id"].isin(stock["store_id"]))]["store_id"])
control = t[t["store_id"].isin(control_ids)]
c = control.groupby("half").agg(avg=("basket_value_zar", "mean"), topup=("small", "mean"))
drift = c.loc["H2", "avg"] - c.loc["H1", "avg"]
print(f"Control stores: {len(control_ids)}")
print(f"Average basket R{c.loc['H1', 'avg']:.1f} -> R{c.loc['H2', 'avg']:.1f} ({(c.loc['H2', 'avg'] / c.loc['H1', 'avg'] - 1) * 100:.1f}%)")
print(f"Top-up share {c.loc['H1', 'topup'] * 100:.1f}% -> {c.loc['H2', 'topup'] * 100:.1f}%")

##Even with no competitor and no stockouts, baskets fell and top-ups rose: a chain-wide drift.
##The data cannot say why (no price, SKU or repeat-customer data); this is a limitation.

# COMMAND ----------

# MAGIC %md
# MAGIC # Task 5 (continued): Attribution of the fall in average basket

# COMMAND ----------

total_fall = halves.loc["H2", "avg_basket"] - halves.loc["H1", "avg_basket"]
h2_txns = (t["half"] == "H2").sum()

##Competitor effect, weighted by the share of H2 transactions in competitor stores after the opening
comp_effect = mean_did * t[(t["half"] == "H2") & t["post_competitor"]].shape[0] / h2_txns
##Stockout effect, weighted by the share of H2 transactions on stockout days
stock_effect = stock_gap * t["stockout_day"].sum() / h2_txns
unexplained = total_fall - drift - comp_effect - stock_effect

attribution = pd.DataFrame({
    "driver": ["Chain-wide drift", "Competitor openings", "Weekend stockouts", "Unexplained", "Total"],
    "rand": [drift, comp_effect, stock_effect, unexplained, total_fall]})
attribution["share_pct"] = attribution["rand"] / total_fall * 100
display(attribution.round(1))

fig, ax = plt.subplots(figsize=(8, 4.5))
a = attribution.iloc[:4]
ax.bar(a["driver"], a["rand"], color=NAVY)
for i, v in enumerate(a["rand"]):
    ax.text(i, v - 0.6, f"{v:.1f}", ha="center", color="white" if abs(v) > 3 else NAVY, fontweight="bold")
ax.set_ylabel("Change in average basket (R)")
ax.set_title("Two-thirds of the fall is a drift that hits every store", loc="left", fontweight="bold", color=NAVY)
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC # Task 6: Size the opportunity and design the test

# COMMAND ----------

h2_revenue = t[t["half"] == "H2"]["basket_value_zar"].sum()
comp_gap_pct = -mean_did * t[(t["half"] == "H2") & t["post_competitor"]].shape[0] / h2_revenue * 100
topup_value_per_item = t[t["small"]]["basket_value_zar"].sum() / t[t["small"]]["num_items"].sum()
topup_item_pct = t[(t["half"] == "H2") & t["small"]].shape[0] * topup_value_per_item / h2_revenue * 100
lost_main_trips = trip_counts.loc["H1", "Main shop (6+ items)"] - trip_counts.loc["H2", "Main shop (6+ items)"]
lost_main_pct = lost_main_trips * t[~t["small"]]["basket_value_zar"].mean() / h2_revenue * 100
stock_pct = -stock_gap * t["stockout_day"].sum() / h2_revenue * 100

opportunity = pd.DataFrame({
    "action": ["Defend competitor stores", "Rebuild the main shop", "Add one item to top-up trips", "Fix weekend stockouts"],
    "upper_bound_pct_of_H2_revenue": [comp_gap_pct, lost_main_pct, topup_item_pct, stock_pct]}).round(1)
display(opportunity)
##These are upper bounds on the sample, not forecasts. Effort and cost levels are estimates for Finance.

##Test design: 6 treatment vs 6 control competitor stores for 8 weeks.
##Minimum detectable effect = 2.8 x standard deviation x sqrt(2 / n per arm)   (80% power, 5% significance)
sd = t["basket_value_zar"].std()
trips_per_store_week = t[t["has_nearby_competitor"] == "Yes"].groupby("store_id").size().mean() / 52
n_per_arm = 6 * 8 * trips_per_store_week
mde = 2.8 * sd * np.sqrt(2 / n_per_arm)
print(f"Basket standard deviation: R{sd:.1f}")
print(f"Sampled transactions per arm over 8 weeks: {n_per_arm:.0f}")
print(f"Minimum detectable effect: R{mde:.1f} per basket")
##The sample under-counts real traffic, so the real test can detect smaller effects.

# COMMAND ----------

# MAGIC %md
# MAGIC # Export the summary tables

# COMMAND ----------

with pd.ExcelWriter("FreshMart_Analysis_Tables.xlsx") as xl:
    monthly.to_excel(xl, "Monthly_trend", index=False)
    halves.reset_index().to_excel(xl, "H1_vs_H2", index=False)
    trip_counts.reset_index().to_excel(xl, "Trip_counts", index=False)
    did_table.to_excel(xl, "Competitor_DiD", index=False)
    attribution.to_excel(xl, "Attribution", index=False)
    opportunity.to_excel(xl, "Opportunity", index=False)
print("Saved FreshMart_Analysis_Tables.xlsx")
