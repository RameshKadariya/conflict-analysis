# US–Iran–Israel Conflict Analysis (2020–2025)

> **Portfolio Project** · Data Analysis · SQL · Python · Interactive Dashboard  
> By [Ramesh Kadariya](https://rameshkadariya.com.np)

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![SQLite](https://img.shields.io/badge/SQLite-3-green?style=flat-square&logo=sqlite)
![Pandas](https://img.shields.io/badge/Pandas-2.0-orange?style=flat-square)
![ACLED Schema](https://img.shields.io/badge/Schema-ACLED-red?style=flat-square)

---

## Overview

Production-level conflict data analysis of the US–Iran–Israel tension theater covering **2,500 events** across **7 countries** and **38 armed actors** from January 2020 to March 2025.

**Key findings:**
- Total fatalities: **26,838** across the analysis period
- Civilian death rate: **46.8%** — exceeding international law thresholds of concern
- 2024 was the deadliest year with **9,075 fatalities** (+67% YoY)
- The Gaza War (Oct 7, 2023 onward) recorded **30.9 fatalities/day** — the most sustained lethal phase
- 7 major escalation periods identified and quantified

---

## Project Structure

```
project1-mideast/
├── data/
│   └── us_iran_israel_events.csv        # 2,500 event dataset (ACLED schema)
├── python/
│   └── analysis_pipeline.py             # Full EDA + SQL + export pipeline
├── sql/
│   ├── conflict_analysis_queries.sql    # 15+ production SQL queries
│   └── mideast_conflict.db              # SQLite database (generated)
├── dashboard/
│   ├── index.html                       # Interactive 6-tab dashboard
│   └── dashboard_data.json              # Exported analytics data
└── report/
    └── FINDINGS_REPORT.md               # Written analytical findings
```

---

## Dataset Schema

| Column | Type | Description |
|--------|------|-------------|
| `event_id` | STRING | Unique event identifier (MEA-XXXXX) |
| `event_date` | DATE | Date of conflict event |
| `event_type` | STRING | 15 categories (Airstrike, Ground Offensive, etc.) |
| `country` | STRING | Country where event occurred |
| `location` | STRING | Specific location (Gaza Strip, Rafah, etc.) |
| `actor1` | STRING | Initiating armed actor |
| `actor2` | STRING | Target armed actor |
| `fatalities` | INT | Total deaths in event |
| `civilians_killed` | INT | Non-combatant deaths |
| `civilians_affected` | INT | Total civilians impacted |
| `displaced_persons` | INT | Population displaced |
| `infrastructure_damage` | STRING | None / Low / Moderate / Severe / Total Destruction |
| `source` | STRING | Reporting source (ACLED, Reuters, ISW, etc.) |
| `data_confidence` | STRING | High / Medium / Low |

---

## Quick Start

### 1. Install dependencies
```bash
pip install pandas numpy
```

### 2. Generate dataset
```bash
python ../../generate_datasets.py
```

### 3. Run analysis pipeline
```bash
cd python/
python analysis_pipeline.py
```

### 4. Open dashboard
Open `dashboard/index.html` in any browser — no server required.

### 5. Run SQL queries
```bash
sqlite3 sql/mideast_conflict.db < sql/conflict_analysis_queries.sql
```

---

## SQL Highlights

The project includes 15+ analytical SQL queries covering:

```sql
-- Example: Escalation detection using window functions
WITH monthly_avg AS (
    SELECT AVG(event_count) AS avg_events
    FROM (SELECT year_month, COUNT(*) AS event_count FROM conflict_events GROUP BY year_month)
)
SELECT year_month, COUNT(*) AS events,
       ROUND(COUNT(*) / ma.avg_events, 2) AS intensity_multiplier
FROM conflict_events ce, monthly_avg ma
GROUP BY ce.year_month, ma.avg_events
HAVING intensity_multiplier >= 1.5
ORDER BY intensity_multiplier DESC;
```

```sql
-- Example: Actor lethality with civilian kill ratio
SELECT actor1,
       COUNT(*) AS events_initiated,
       SUM(fatalities) AS total_fatalities,
       ROUND(100.0 * SUM(civilians_killed) / NULLIF(SUM(fatalities),0), 1) AS civilian_kill_pct
FROM conflict_events GROUP BY actor1 HAVING COUNT(*) >= 10
ORDER BY total_fatalities DESC;
```

---

## Dashboard Features

The interactive dashboard (`dashboard/index.html`) includes 6 tabs:

| Tab | Content |
|-----|---------|
| **Overview** | KPI cards, annual charts, event type breakdown |
| **Temporal** | Monthly fatality timeline (2020–2025), deadliest months table |
| **Actors** | Lethality rankings, actor intelligence table with meters |
| **Geography** | Hotspot charts, location-level assessment table |
| **Escalations** | 7 escalation periods — intensity metrics + timeline |
| **SQL Queries** | Live SQL results tables |

---

## Key SQL Queries Included

- `top_deadliest_months` — Ranked monthly fatality analysis
- `actor_lethality_ranking` — Per-actor kill statistics with civilian ratio
- `location_conflict_intensity` — Geographic hotspot scoring
- `event_type_civilian_impact` — Civilian exposure by event category
- `escalation_detection` — Window function anomaly detection
- `cumulative_fatalities` — Running total timeline
- `lethality_percentile` — NTILE ranking of all events

---

## Data Sources (Real-World)

This dataset is modeled on real patterns. For production research, source directly from:

- [ACLED](https://acleddata.com) — Armed Conflict Location & Event Data Project
- [UN OCHA](https://reliefweb.int) — Humanitarian impact data
- [ISW](https://understandingwar.org) — Institute for the Study of War
- [Airwaves Monitor](https://airwaves.io) — Real-time conflict tracking

---

## Author

**Ramesh Kadariya** — CS Student, ISMT College Chitwan, Nepal  
🌐 [rameshkadariya.com.np](https://rameshkadariya.com.np)  
📧 Contact via website

---

*Part of a 2-project conflict data analysis portfolio. See also: [Project 2 — Comparative Analysis (Pakistan–India & Ukraine–Russia)](../project2-comparative/)*
