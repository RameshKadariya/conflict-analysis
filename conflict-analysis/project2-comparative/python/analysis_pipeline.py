"""
=============================================================================
PROJECT 2: Comparative Conflict Analysis Pipeline
Pakistan–India (2019–2025) + Ukraine–Russia (2022–2025)
=============================================================================
Author  : Ramesh Kadariya (rameshkadariya.com.np)
Purpose : Parallel analysis of two distinct conflict typologies:
          (1) Nuclear-armed state rivalry with insurgency overlay
          (2) Large-scale conventional interstate war
=============================================================================
"""

import pandas as pd
import numpy as np
import sqlite3
import json
import os
import warnings
warnings.filterwarnings("ignore")

BASE      = os.path.dirname(os.path.abspath(__file__))
DATA_DIR  = os.path.join(BASE, "..", "data")
SQL_DIR   = os.path.join(BASE, "..", "sql")
DASH_DIR  = os.path.join(BASE, "..", "dashboard")
RPT_DIR   = os.path.join(BASE, "..", "report")

for d in [SQL_DIR, DASH_DIR, RPT_DIR]:
    os.makedirs(d, exist_ok=True)

def load_datasets():
    pak = pd.read_csv(os.path.join(DATA_DIR, "pakistan_india_events.csv"), parse_dates=["event_date"])
    ukr = pd.read_csv(os.path.join(DATA_DIR, "ukraine_russia_events.csv"), parse_dates=["event_date"])

    # Normalize columns
    for df in [pak, ukr]:
        for col in df.select_dtypes(include='object').columns:
            df[col] = df[col].fillna("Unknown")
        df["year_month"] = df["event_date"].dt.to_period("M").astype(str)
        df["quarter"]    = df["event_date"].dt.to_period("Q").astype(str)

    return pak, ukr

# ─────────────────────────────────────────────
#  PAKISTAN–INDIA ANALYSIS
# ─────────────────────────────────────────────

def analyze_pak_india(df, conn):
    print("\n" + "="*60)
    print("PAKISTAN–INDIA CONFLICT ANALYSIS")
    print("="*60)

    df.to_sql("pak_india_events", conn, if_exists="replace", index=False)

    # Yearly
    yearly = df.groupby("year").agg(
        events                 = ("event_id", "count"),
        total_fatalities       = ("total_fatalities", "sum"),
        security_forces_killed = ("security_forces_killed", "sum"),
        militants_killed       = ("militants_killed", "sum"),
        civilians_killed       = ("civilians_killed", "sum"),
        avg_nuclear_tension    = ("nuclear_tension_index", "mean"),
    ).reset_index()
    yearly["avg_nuclear_tension"] = yearly["avg_nuclear_tension"].round(3)

    print("\nYearly Summary:")
    print(yearly.to_string(index=False))

    # Event type
    et = df.groupby("event_type").agg(
        count=("event_id","count"),
        total_fat=("total_fatalities","sum"),
        avg_fat=("total_fatalities","mean"),
        sec_forces=("security_forces_killed","sum"),
        militants=("militants_killed","sum"),
        civs=("civilians_killed","sum"),
    ).reset_index().sort_values("total_fat", ascending=False)
    et["avg_fat"] = et["avg_fat"].round(2)

    # Weapons analysis
    weapons = df.groupby("weapons_used").agg(
        events=("event_id","count"),
        fatalities=("total_fatalities","sum"),
    ).reset_index().sort_values("fatalities", ascending=False)

    # Location
    loc = df.groupby("location").agg(
        events=("event_id","count"),
        fatalities=("total_fatalities","sum"),
        civilians=("civilians_killed","sum"),
    ).reset_index().sort_values("fatalities", ascending=False)

    # Nuclear tension over time
    nuclear_trend = df.groupby("year_month").agg(
        avg_tension=("nuclear_tension_index","mean"),
        events=("event_id","count"),
    ).reset_index()
    nuclear_trend["avg_tension"] = nuclear_trend["avg_tension"].round(3)

    # SQL queries
    sql_results = {}

    sql_results["yearly_pak_india"] = pd.read_sql_query("""
        SELECT year,
               COUNT(*) AS events,
               SUM(total_fatalities) AS total_killed,
               SUM(security_forces_killed) AS sf_killed,
               SUM(militants_killed) AS militants_killed,
               SUM(civilians_killed) AS civilians,
               ROUND(AVG(nuclear_tension_index),3) AS avg_nuke_tension,
               ROUND(AVG(total_fatalities),2) AS avg_fat_per_event
        FROM pak_india_events
        GROUP BY year ORDER BY year
    """, conn)

    sql_results["deadliest_event_types"] = pd.read_sql_query("""
        SELECT event_type,
               COUNT(*) AS occurrences,
               SUM(total_fatalities) AS total_fatalities,
               SUM(civilians_killed) AS civilian_deaths,
               ROUND(AVG(total_fatalities),2) AS avg_intensity
        FROM pak_india_events
        GROUP BY event_type
        ORDER BY total_fatalities DESC
    """, conn)

    sql_results["location_ranking"] = pd.read_sql_query("""
        SELECT location, region,
               COUNT(*) AS events,
               SUM(total_fatalities) AS total_fatalities,
               SUM(civilians_killed) AS civilian_deaths,
               ROUND(AVG(nuclear_tension_index),3) AS avg_nuclear_tension
        FROM pak_india_events
        GROUP BY location, region
        ORDER BY total_fatalities DESC
    """, conn)

    sql_results["high_tension_events"] = pd.read_sql_query("""
        SELECT event_date, event_type, location,
               total_fatalities, nuclear_tension_index, weapons_used
        FROM pak_india_events
        WHERE nuclear_tension_index >= 0.7
        ORDER BY nuclear_tension_index DESC
        LIMIT 20
    """, conn)

    print(f"\n  Top event types by fatalities:")
    print(et.head(8).to_string(index=False))

    return {
        "yearly": yearly,
        "event_types": et,
        "weapons": weapons,
        "locations": loc,
        "nuclear_trend": nuclear_trend,
        "sql": sql_results,
    }


# ─────────────────────────────────────────────
#  UKRAINE–RUSSIA ANALYSIS
# ─────────────────────────────────────────────

def analyze_ukraine_russia(df, conn):
    print("\n" + "="*60)
    print("UKRAINE–RUSSIA WAR ANALYSIS")
    print("="*60)

    df.to_sql("ukr_russia_events", conn, if_exists="replace", index=False)

    # Yearly
    yearly = df.groupby("year").agg(
        events              = ("event_id", "count"),
        total_fatalities    = ("total_fatalities", "sum"),
        russian_casualties  = ("russian_casualties", "sum"),
        ukrainian_casualties= ("ukrainian_casualties", "sum"),
        civilian_deaths     = ("civilian_deaths", "sum"),
        territory_change    = ("territory_change_km2", "sum"),
    ).reset_index()
    yearly["territory_change"] = yearly["territory_change"].round(1)

    print("\nYearly Summary:")
    print(yearly.to_string(index=False))

    # Oblast analysis
    oblast = df.groupby("oblast").agg(
        events=("event_id","count"),
        total_fat=("total_fatalities","sum"),
        ru_cas=("russian_casualties","sum"),
        ua_cas=("ukrainian_casualties","sum"),
        civ=("civilian_deaths","sum"),
        territory=("territory_change_km2","sum"),
    ).reset_index().sort_values("total_fat", ascending=False)

    # Munitions
    munitions = df.groupby("munitions_used").agg(
        events=("event_id","count"),
        fatalities=("total_fatalities","sum"),
        civilians=("civilian_deaths","sum"),
    ).reset_index().sort_values("fatalities", ascending=False)

    # Monthly
    monthly = df.groupby("year_month").agg(
        events=("event_id","count"),
        fatalities=("total_fatalities","sum"),
        russian_cas=("russian_casualties","sum"),
        ukrainian_cas=("ukrainian_casualties","sum"),
    ).reset_index()

    # SQL queries
    sql_results = {}

    sql_results["yearly_war_stats"] = pd.read_sql_query("""
        SELECT year,
               COUNT(*) AS events,
               SUM(total_fatalities) AS total_killed,
               SUM(russian_casualties) AS russian_dead,
               SUM(ukrainian_casualties) AS ukrainian_dead,
               SUM(civilian_deaths) AS civilian_dead,
               ROUND(SUM(territory_change_km2),1) AS net_territory_km2,
               ROUND(AVG(total_fatalities),2) AS avg_fat_per_event
        FROM ukr_russia_events
        GROUP BY year ORDER BY year
    """, conn)

    sql_results["front_intensity"] = pd.read_sql_query("""
        SELECT oblast, front_region,
               COUNT(*) AS events,
               SUM(total_fatalities) AS total_fatalities,
               SUM(russian_casualties) AS ru_casualties,
               SUM(ukrainian_casualties) AS ua_casualties,
               SUM(civilian_deaths) AS civilian_deaths,
               ROUND(SUM(territory_change_km2),1) AS territory_change_km2
        FROM ukr_russia_events
        GROUP BY oblast, front_region
        ORDER BY total_fatalities DESC
    """, conn)

    sql_results["munitions_analysis"] = pd.read_sql_query("""
        SELECT munitions_used,
               COUNT(*) AS events,
               SUM(total_fatalities) AS fatalities,
               SUM(civilian_deaths) AS civilian_deaths,
               ROUND(AVG(total_fatalities),2) AS avg_kill_per_use,
               ROUND(100.0*SUM(civilian_deaths)/NULLIF(SUM(total_fatalities),0),1) AS civilian_pct
        FROM ukr_russia_events
        GROUP BY munitions_used
        ORDER BY fatalities DESC
    """, conn)

    sql_results["monthly_attrition"] = pd.read_sql_query("""
        SELECT year_month,
               SUM(total_fatalities) AS total_fatalities,
               SUM(russian_casualties) AS ru_dead,
               SUM(ukrainian_casualties) AS ua_dead,
               ROUND(CAST(SUM(russian_casualties) AS FLOAT)/
                   NULLIF(SUM(ukrainian_casualties),0),2) AS ru_ua_ratio,
               COUNT(*) AS events
        FROM ukr_russia_events
        GROUP BY year_month
        ORDER BY year_month
    """, conn)

    print(f"\n  Top oblasts by fatalities:")
    print(oblast.head(8).to_string(index=False))

    return {
        "yearly": yearly,
        "oblast": oblast,
        "munitions": munitions,
        "monthly": monthly,
        "sql": sql_results,
    }


# ─────────────────────────────────────────────
#  COMPARATIVE ANALYSIS
# ─────────────────────────────────────────────

def comparative_analysis(pak_results, ukr_results, pak_df, ukr_df):
    print("\n" + "="*60)
    print("COMPARATIVE ANALYSIS")
    print("="*60)

    comparison = {
        "metric":           ["Total Events","Total Fatalities","Civilian Deaths",
                             "Avg Fatalities/Event","Unique Locations","Analysis Period (days)"],
        "pakistan_india":   [
            len(pak_df),
            int(pak_df["total_fatalities"].sum()),
            int(pak_df["civilians_killed"].sum()),
            round(pak_df["total_fatalities"].mean(), 2),
            pak_df["location"].nunique(),
            (pak_df["event_date"].max() - pak_df["event_date"].min()).days,
        ],
        "ukraine_russia":   [
            len(ukr_df),
            int(ukr_df["total_fatalities"].sum()),
            int(ukr_df["civilian_deaths"].sum()),
            round(ukr_df["total_fatalities"].mean(), 2),
            ukr_df["oblast"].nunique(),
            (ukr_df["event_date"].max() - ukr_df["event_date"].min()).days,
        ],
    }
    comp_df = pd.DataFrame(comparison)
    print("\nSide-by-Side Comparison:")
    print(comp_df.to_string(index=False))
    return comp_df


# ─────────────────────────────────────────────
#  EXPORT DASHBOARD DATA
# ─────────────────────────────────────────────

def export_dashboard_data(pak_results, ukr_results, comp_df, pak_df, ukr_df):
    def dfr(df): return json.loads(df.to_json(orient="records", date_format="iso"))

    # Pakistan-India monthly for timeline
    pak_monthly = pak_df.groupby("year_month").agg(
        events=("event_id","count"),
        fatalities=("total_fatalities","sum"),
        nuclear_tension=("nuclear_tension_index","mean"),
    ).reset_index()
    pak_monthly["nuclear_tension"] = pak_monthly["nuclear_tension"].round(3)

    dashboard = {
        "metadata": {
            "title": "Comparative Conflict Analysis: Pakistan-India & Ukraine-Russia",
            "author": "Ramesh Kadariya",
            "website": "rameshkadariya.com.np",
            "generated": pd.Timestamp.now().isoformat(),
        },
        "pakistan_india": {
            "kpis": {
                "total_events":    int(len(pak_df)),
                "total_fatalities":int(pak_df["total_fatalities"].sum()),
                "civilian_deaths": int(pak_df["civilians_killed"].sum()),
                "civilian_pct":    round(pak_df["civilians_killed"].sum()/max(pak_df["total_fatalities"].sum(),1)*100,1),
                "militant_deaths": int(pak_df["militants_killed"].sum()),
                "sf_deaths":       int(pak_df["security_forces_killed"].sum()),
                "peak_nuclear_tension": round(pak_df["nuclear_tension_index"].max(),3),
                "avg_nuclear_tension":  round(pak_df["nuclear_tension_index"].mean(),3),
                "date_range": f"{pak_df['event_date'].min().date()} – {pak_df['event_date'].max().date()}",
            },
            "yearly":       dfr(pak_results["yearly"]),
            "event_types":  dfr(pak_results["event_types"].head(12)),
            "weapons":      dfr(pak_results["weapons"].head(10)),
            "locations":    dfr(pak_results["locations"].head(12)),
            "monthly":      dfr(pak_monthly),
            "sql_yearly":   dfr(pak_results["sql"]["yearly_pak_india"]),
            "sql_locations":dfr(pak_results["sql"]["location_ranking"]),
            "sql_events":   dfr(pak_results["sql"]["deadliest_event_types"]),
            "high_tension": dfr(pak_results["sql"]["high_tension_events"]),
        },
        "ukraine_russia": {
            "kpis": {
                "total_events":        int(len(ukr_df)),
                "total_fatalities":    int(ukr_df["total_fatalities"].sum()),
                "russian_casualties":  int(ukr_df["russian_casualties"].sum()),
                "ukrainian_casualties":int(ukr_df["ukrainian_casualties"].sum()),
                "civilian_deaths":     int(ukr_df["civilian_deaths"].sum()),
                "civilian_pct":        round(ukr_df["civilian_deaths"].sum()/max(ukr_df["total_fatalities"].sum(),1)*100,1),
                "net_territory_km2":   round(ukr_df["territory_change_km2"].sum(),1),
                "date_range": f"{ukr_df['event_date'].min().date()} – {ukr_df['event_date'].max().date()}",
            },
            "yearly":        dfr(ukr_results["yearly"]),
            "oblasts":       dfr(ukr_results["oblast"].head(15)),
            "munitions":     dfr(ukr_results["munitions"].head(14)),
            "monthly":       dfr(ukr_results["monthly"]),
            "sql_yearly":    dfr(ukr_results["sql"]["yearly_war_stats"]),
            "sql_fronts":    dfr(ukr_results["sql"]["front_intensity"]),
            "sql_munitions": dfr(ukr_results["sql"]["munitions_analysis"]),
            "sql_monthly":   dfr(ukr_results["sql"]["monthly_attrition"].head(40)),
        },
        "comparison": dfr(comp_df),
    }

    out = os.path.join(DASH_DIR, "dashboard_data.json")
    with open(out, "w") as f:
        json.dump(dashboard, f, indent=2, default=str)
    print(f"\nDashboard data → {out} ({os.path.getsize(out)//1024} KB)")
    return dashboard


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    pak_df, ukr_df = load_datasets()
    print(f"Loaded: Pakistan-India={len(pak_df)} events | Ukraine-Russia={len(ukr_df)} events")

    conn = sqlite3.connect(os.path.join(SQL_DIR, "comparative_conflict.db"))

    pak_results = analyze_pak_india(pak_df, conn)
    ukr_results = analyze_ukraine_russia(ukr_df, conn)
    comp_df     = comparative_analysis(pak_results, ukr_results, pak_df, ukr_df)
    dash        = export_dashboard_data(pak_results, ukr_results, comp_df, pak_df, ukr_df)

    conn.close()
    print("\n✅ Project 2 pipeline complete.")
