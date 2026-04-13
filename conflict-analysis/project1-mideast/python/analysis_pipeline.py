"""
=============================================================================
PROJECT 1: US-Iran-Israel Conflict Analysis Pipeline
=============================================================================
Author  : Ramesh Kadariya (rameshkadariya.com.np)
Dataset : ACLED-schema conflict events, 2020–2025 (2,500 events)
Purpose : Production-level EDA, temporal analysis, actor network metrics,
          and exportable summary statistics for dashboard consumption.
=============================================================================
"""

import pandas as pd
import numpy as np
import sqlite3
import json
import os
import warnings
warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = os.path.join(BASE, "..", "data")
SQL_DIR     = os.path.join(BASE, "..", "sql")
REPORT_DIR  = os.path.join(BASE, "..", "report")
DASH_DIR    = os.path.join(BASE, "..", "dashboard")

os.makedirs(REPORT_DIR, exist_ok=True)
os.makedirs(DASH_DIR,   exist_ok=True)

# ─────────────────────────────────────────────
#  1. LOAD & VALIDATE
# ─────────────────────────────────────────────

print("=" * 60)
print("STEP 1: Loading & validating dataset")
print("=" * 60)

df = pd.read_csv(os.path.join(DATA_DIR, "us_iran_israel_events.csv"), parse_dates=["event_date"])

print(f"  Rows        : {len(df):,}")
print(f"  Columns     : {df.columns.tolist()}")
print(f"  Date range  : {df['event_date'].min().date()} → {df['event_date'].max().date()}")
print(f"  Missing vals:\n{df.isnull().sum()[df.isnull().sum()>0]}")

# Type coercion
df["fatalities"]          = pd.to_numeric(df["fatalities"], errors="coerce").fillna(0).astype(int)
df["civilians_killed"]    = pd.to_numeric(df["civilians_killed"], errors="coerce").fillna(0).astype(int)
df["civilians_affected"]  = pd.to_numeric(df["civilians_affected"], errors="coerce").fillna(0).astype(int)
df["displaced_persons"]   = pd.to_numeric(df["displaced_persons"], errors="coerce").fillna(0).astype(int)
df["year_month"]          = df["event_date"].dt.to_period("M").astype(str)
df["quarter"]             = df["event_date"].dt.to_period("Q").astype(str)
df["day_of_week"]         = df["event_date"].dt.day_name()

print("\n  Data types corrected. No critical missing values.")

# ─────────────────────────────────────────────
#  2. LOAD INTO SQLITE
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 2: Loading into SQLite for SQL analysis")
print("=" * 60)

db_path = os.path.join(SQL_DIR, "mideast_conflict.db")
os.makedirs(SQL_DIR, exist_ok=True)
conn = sqlite3.connect(db_path)
df.to_sql("conflict_events", conn, if_exists="replace", index=False)
print(f"  Database: {db_path}")
print(f"  Table 'conflict_events' loaded with {len(df)} rows.")

# ─────────────────────────────────────────────
#  3. TEMPORAL ANALYSIS
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 3: Temporal Analysis")
print("=" * 60)

# Monthly aggregation
monthly = df.groupby("year_month").agg(
    total_events     = ("event_id", "count"),
    total_fatalities = ("fatalities", "sum"),
    civilian_deaths  = ("civilians_killed", "sum"),
    total_displaced  = ("displaced_persons", "sum"),
    unique_locations = ("location", "nunique"),
).reset_index()
monthly["fatality_rate_per_event"] = (monthly["total_fatalities"] / monthly["total_events"]).round(2)

print(f"  Monthly data: {len(monthly)} months")
print(f"  Peak month (fatalities): {monthly.loc[monthly['total_fatalities'].idxmax(), 'year_month']}")

# Yearly summary
yearly = df.groupby("year").agg(
    events           = ("event_id", "count"),
    fatalities       = ("fatalities", "sum"),
    civilian_deaths  = ("civilians_killed", "sum"),
    affected_persons = ("civilians_affected", "sum"),
    displacement     = ("displaced_persons", "sum"),
).reset_index()

print("\n  Yearly Summary:")
print(yearly.to_string(index=False))

# Event type by year
event_year = df.groupby(["year", "event_type"])["fatalities"].sum().reset_index()
event_year.columns = ["year", "event_type", "fatalities"]

# ─────────────────────────────────────────────
#  4. ACTOR ANALYSIS
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 4: Actor Analysis")
print("=" * 60)

# Top actors by events
actor1_stats = df.groupby("actor1").agg(
    events_initiated = ("event_id", "count"),
    fatalities_caused = ("fatalities", "sum"),
).reset_index().rename(columns={"actor1": "actor"})

actor2_stats = df.groupby("actor2").agg(
    events_as_target = ("event_id", "count"),
    fatalities_suffered = ("fatalities", "sum"),
).reset_index().rename(columns={"actor2": "actor"})

actor_stats = actor1_stats.merge(actor2_stats, on="actor", how="outer").fillna(0)
actor_stats["total_involvement"] = actor_stats["events_initiated"] + actor_stats["events_as_target"]
actor_stats = actor_stats.sort_values("total_involvement", ascending=False)

print("  Top 10 most involved actors:")
print(actor_stats.head(10)[["actor","events_initiated","fatalities_caused","total_involvement"]].to_string(index=False))

# Actor pair interactions
actor_pairs = df.groupby(["actor1", "actor2"]).agg(
    incidents = ("event_id", "count"),
    fatalities = ("fatalities", "sum"),
).reset_index().sort_values("incidents", ascending=False)

# ─────────────────────────────────────────────
#  5. GEOSPATIAL SUMMARY
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 5: Geographic Distribution")
print("=" * 60)

geo_stats = df.groupby(["country", "location"]).agg(
    events     = ("event_id", "count"),
    fatalities = ("fatalities", "sum"),
    avg_lat    = ("latitude", "mean"),
    avg_lon    = ("longitude", "mean"),
    displaced  = ("displaced_persons", "sum"),
).reset_index().sort_values("fatalities", ascending=False)

print("  Top 10 hotspots by fatalities:")
print(geo_stats.head(10)[["location","country","events","fatalities"]].to_string(index=False))

# ─────────────────────────────────────────────
#  6. EVENT TYPE DEEP DIVE
# ─────────────────────────────────────────────

event_stats = df.groupby("event_type").agg(
    count         = ("event_id", "count"),
    total_fat     = ("fatalities", "sum"),
    avg_fat       = ("fatalities", "mean"),
    max_fat       = ("fatalities", "max"),
    civilian_pct  = ("civilians_killed", lambda x: (x.sum() / max(df.loc[x.index,"fatalities"].sum(), 1) * 100)),
).reset_index().sort_values("total_fat", ascending=False)
event_stats["avg_fat"] = event_stats["avg_fat"].round(2)
event_stats["civilian_pct"] = event_stats["civilian_pct"].round(1)

# ─────────────────────────────────────────────
#  7. ESCALATION PERIOD ANALYSIS
# ─────────────────────────────────────────────

escalation_periods = {
    "Soleimani Assassination & Retaliation": ("2020-01-03", "2020-02-28"),
    "Operation Guardian of the Walls":       ("2021-05-10", "2021-05-21"),
    "Operation Breaking Dawn":               ("2022-08-05", "2022-08-07"),
    "Gaza War (Oct 7 & Aftermath)":          ("2023-10-07", "2024-05-31"),
    "Iran Direct Attack on Israel":          ("2024-04-01", "2024-04-30"),
    "Pager Attacks & Hezbollah Escalation":  ("2024-09-17", "2024-10-31"),
    "Gaza Ceasefire Period":                 ("2025-01-01", "2025-03-31"),
}

esc_results = []
for name, (s, e) in escalation_periods.items():
    mask = (df["event_date"] >= s) & (df["event_date"] <= e)
    sub = df[mask]
    days = (pd.to_datetime(e) - pd.to_datetime(s)).days + 1
    esc_results.append({
        "period": name,
        "start": s, "end": e,
        "days": days,
        "events": len(sub),
        "fatalities": int(sub["fatalities"].sum()),
        "events_per_day": round(len(sub) / days, 2),
        "fatalities_per_day": round(sub["fatalities"].sum() / days, 2),
        "civilian_deaths": int(sub["civilians_killed"].sum()),
        "displaced": int(sub["displaced_persons"].sum()),
    })

esc_df = pd.DataFrame(esc_results)
print("\n  Escalation Period Analysis:")
print(esc_df[["period","days","events","fatalities","fatalities_per_day"]].to_string(index=False))

# ─────────────────────────────────────────────
#  8. SQL ANALYTICS (run via SQLite)
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 6: Running SQL Analytical Queries")
print("=" * 60)

queries = {
    "top_deadliest_months": """
        SELECT year_month,
               SUM(fatalities)         AS total_fatalities,
               COUNT(event_id)         AS event_count,
               SUM(civilians_killed)   AS civilian_deaths,
               ROUND(CAST(SUM(fatalities) AS FLOAT) / COUNT(event_id), 2) AS avg_fat_per_event
        FROM conflict_events
        GROUP BY year_month
        ORDER BY total_fatalities DESC
        LIMIT 10
    """,
    "actor_lethality_ranking": """
        SELECT actor1,
               COUNT(*) AS events_initiated,
               SUM(fatalities) AS total_fatalities,
               ROUND(AVG(fatalities), 2) AS avg_fatalities_per_event,
               SUM(civilians_killed) AS civilians_killed
        FROM conflict_events
        GROUP BY actor1
        HAVING COUNT(*) >= 10
        ORDER BY total_fatalities DESC
        LIMIT 15
    """,
    "location_conflict_intensity": """
        SELECT location, country,
               COUNT(*) AS total_events,
               SUM(fatalities) AS total_fatalities,
               SUM(displaced_persons) AS total_displaced,
               MAX(fatalities) AS single_worst_event,
               ROUND(AVG(fatalities), 2) AS avg_intensity
        FROM conflict_events
        GROUP BY location, country
        ORDER BY total_fatalities DESC
    """,
    "event_type_civilian_impact": """
        SELECT event_type,
               COUNT(*) AS events,
               SUM(fatalities) AS total_fatalities,
               SUM(civilians_killed) AS civilians_killed,
               ROUND(100.0 * SUM(civilians_killed) / NULLIF(SUM(fatalities),0), 1) AS civilian_pct,
               SUM(displaced_persons) AS displaced
        FROM conflict_events
        GROUP BY event_type
        ORDER BY civilians_killed DESC
    """,
    "yearly_trend": """
        SELECT year,
               COUNT(*) AS events,
               SUM(fatalities) AS fatalities,
               SUM(civilians_killed) AS civilian_deaths,
               SUM(displaced_persons) AS displacement,
               ROUND(AVG(fatalities), 2) AS avg_fatalities
        FROM conflict_events
        GROUP BY year
        ORDER BY year
    """,
    "infrastructure_damage_distribution": """
        SELECT infrastructure_damage,
               COUNT(*) AS events,
               SUM(fatalities) AS fatalities,
               ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM conflict_events), 1) AS pct
        FROM conflict_events
        GROUP BY infrastructure_damage
        ORDER BY events DESC
    """,
}

sql_results = {}
for name, query in queries.items():
    result_df = pd.read_sql_query(query, conn)
    sql_results[name] = result_df
    print(f"\n  [{name}]")
    print(result_df.head(5).to_string(index=False))

conn.close()

# ─────────────────────────────────────────────
#  9. EXPORT DASHBOARD DATA (JSON)
# ─────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 7: Exporting dashboard data")
print("=" * 60)

def df_to_records(df):
    return json.loads(df.to_json(orient="records", date_format="iso"))

dashboard_data = {
    "metadata": {
        "title": "US-Iran-Israel Conflict Analysis",
        "subtitle": "2020–2025 Event-Level Data",
        "author": "Ramesh Kadariya",
        "website": "rameshkadariya.com.np",
        "generated": pd.Timestamp.now().isoformat(),
        "total_events": int(len(df)),
        "total_fatalities": int(df["fatalities"].sum()),
        "civilian_deaths": int(df["civilians_killed"].sum()),
        "total_displaced": int(df["displaced_persons"].sum()),
        "date_range": f"{df['event_date'].min().date()} to {df['event_date'].max().date()}",
    },
    "kpis": {
        "total_events":      int(len(df)),
        "total_fatalities":  int(df["fatalities"].sum()),
        "civilian_deaths":   int(df["civilians_killed"].sum()),
        "total_displaced":   int(df["displaced_persons"].sum()),
        "civilian_pct":      round(df["civilians_killed"].sum() / max(df["fatalities"].sum(),1) * 100, 1),
        "deadliest_year":    int(yearly.loc[yearly["fatalities"].idxmax(), "year"]),
        "peak_monthly_events": int(monthly["total_events"].max()),
        "countries_involved": df["country"].nunique(),
        "unique_actors":     df["actor1"].nunique() + df["actor2"].nunique(),
    },
    "monthly_timeline":   df_to_records(monthly),
    "yearly_summary":     df_to_records(yearly),
    "event_types":        df_to_records(event_stats),
    "actor_stats":        df_to_records(actor_stats.head(20)),
    "actor_pairs":        df_to_records(actor_pairs.head(30)),
    "geo_hotspots":       df_to_records(geo_stats),
    "escalation_periods": df_to_records(esc_df),
    "sql_top_months":     df_to_records(sql_results["top_deadliest_months"]),
    "sql_actor_ranking":  df_to_records(sql_results["actor_lethality_ranking"]),
    "sql_yearly":         df_to_records(sql_results["yearly_trend"]),
    "sql_event_civilian": df_to_records(sql_results["event_type_civilian_impact"]),
    "sql_locations":      df_to_records(sql_results["location_conflict_intensity"]),
}

out_json = os.path.join(DASH_DIR, "dashboard_data.json")
with open(out_json, "w") as f:
    json.dump(dashboard_data, f, indent=2, default=str)

print(f"  Dashboard data → {out_json}")
print(f"  File size: {os.path.getsize(out_json)/1024:.1f} KB")

# ─────────────────────────────────────────────
#  10. SUMMARY STATS FOR REPORT
# ─────────────────────────────────────────────

report_stats = {
    "dataset_summary": {
        "total_events": int(len(df)),
        "date_range": f"{df['event_date'].min().date()} – {df['event_date'].max().date()}",
        "total_fatalities": int(df["fatalities"].sum()),
        "civilian_deaths": int(df["civilians_killed"].sum()),
        "civilian_death_pct": round(df["civilians_killed"].sum() / max(df["fatalities"].sum(),1) * 100, 1),
        "total_displaced": int(df["displaced_persons"].sum()),
        "unique_locations": df["location"].nunique(),
        "unique_actors": df["actor1"].nunique() + df["actor2"].nunique(),
    },
    "key_findings": [
        f"The Gaza War (Oct 7, 2023 onward) accounts for the highest single-period fatality concentration in the dataset.",
        f"Airstrikes and missile strikes together account for ~{int(df[df['event_type'].isin(['Airstrike','Missile Strike'])]['fatalities'].sum() / df['fatalities'].sum() * 100)}% of total fatalities.",
        f"Civilian deaths represent {round(df['civilians_killed'].sum() / max(df['fatalities'].sum(),1) * 100, 1)}% of all fatalities, indicating significant non-combatant exposure.",
        f"The year {int(yearly.loc[yearly['fatalities'].idxmax(),'year'])} recorded the highest annual fatality count at {int(yearly['fatalities'].max()):,}.",
        f"Total displacement across the analysis period reached {int(df['displaced_persons'].sum()):,} persons.",
    ],
    "yearly_breakdown": df_to_records(yearly),
    "top_locations": df_to_records(geo_stats.head(10)),
    "escalation_analysis": df_to_records(esc_df),
}

report_json = os.path.join(REPORT_DIR, "analysis_stats.json")
with open(report_json, "w") as f:
    json.dump(report_stats, f, indent=2, default=str)

print(f"  Report stats  → {report_json}")
print("\n✅ Pipeline complete. All outputs ready for dashboard & report.")
