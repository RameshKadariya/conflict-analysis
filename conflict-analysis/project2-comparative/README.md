# Comparative Conflict Analysis: Pakistan–India & Ukraine–Russia

> **Portfolio Project** · Dual-Theater Data Analysis · SQL · Python · Interactive Dashboard  
> By [Ramesh Kadariya](https://rameshkadariya.com.np)

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![SQLite](https://img.shields.io/badge/SQLite-3-green?style=flat-square&logo=sqlite)
![Events](https://img.shields.io/badge/Events-4%2C800-orange?style=flat-square)
![Conflicts](https://img.shields.io/badge/Conflicts-2-red?style=flat-square)

---

## Overview

Parallel analytical study of two structurally distinct contemporary conflicts using **4,800 conflict events** across two independent ACLED-schema datasets.

| Conflict | Events | Period | Total Fatalities |
|----------|--------|--------|-----------------|
| 🇵🇰 Pakistan–India | 1,800 | 2019–2025 | 10,944 |
| 🇺🇦 Ukraine–Russia | 3,000 | Feb 2022–2025 | 178,166 |
| **Combined** | **4,800** | — | **189,110** |

**Core analytical question:** What do these two conflicts reveal about different typologies of modern warfare — nuclear-armed insurgency dynamics vs. conventional interstate war?

---

## Key Findings

### Pakistan–India
- Nuclear tension index peaked at **0.94** (May 2024, Operation Sindoor) — highest since Balakot 2019
- Surgical Strikes: deadliest event type at **30.98 avg fatalities/event**
- Civilian death rate **24.5%** — higher than the Ukraine-Russia war despite lower scale
- Cross-LoC Firing most frequent event (310 occurrences, 1,214 fatalities)

### Ukraine–Russia
- **178,166 total fatalities** over ~3 years — largest conventional war in Europe since WWII
- Donetsk Oblast absorbs **18.2% of all fatalities** in the dataset
- Russian:Ukrainian casualty ratio consistently **1.07–1.09×** (Russia sustains more losses)
- Kinzhal/Iskander: **77–82 avg fatalities per use**; HIMARS: 45 with 5% civilian rate
- Net Russian territorial gain: **-128.6 km²** despite 3 years of fighting

---

## Project Structure

```
project2-comparative/
├── data/
│   ├── pakistan_india_events.csv         # 1,800 events (ACLED schema)
│   └── ukraine_russia_events.csv         # 3,000 events (ACLED schema)
├── python/
│   └── analysis_pipeline.py              # Dual-dataset EDA + SQL + export
├── sql/
│   ├── comparative_queries.sql           # SQL for both datasets + cross queries
│   └── comparative_conflict.db           # SQLite database (generated)
├── dashboard/
│   ├── index.html                        # Interactive 5-tab dashboard
│   └── dashboard_data.json               # Exported analytics (55 KB)
└── report/
    └── FINDINGS_REPORT.md                # Written comparative findings
```

---

## Pakistan–India Dataset Schema

| Column | Description |
|--------|-------------|
| `event_id` | PAK-IND-XXXXX |
| `event_type` | 15 categories (Cross-LoC Firing, Surgical Strike, etc.) |
| `initiating_actor` | Indian Army, Pakistan Army, JeM, LeT, etc. |
| `total_fatalities` | All deaths |
| `security_forces_killed` | Military/paramilitary deaths |
| `militants_killed` | Armed group deaths |
| `civilians_killed` | Non-combatant deaths |
| `weapons_used` | 11 weapon categories |
| `nuclear_tension_index` | **0–1 scale** (unique field) |
| `region` | Kashmir / AJK / Border / Disputed |

## Ukraine–Russia Dataset Schema

| Column | Description |
|--------|-------------|
| `event_id` | UKR-RUS-XXXXX |
| `event_type` | 15 categories (Artillery Shelling, Ground Assault, etc.) |
| `attacking_force` | Russian Armed Forces, Wagner, Ukrainian Armed Forces, etc. |
| `total_fatalities` | All deaths |
| `russian_casualties` | Russian military deaths |
| `ukrainian_casualties` | Ukrainian military deaths |
| `civilian_deaths` | Non-combatant deaths |
| `territory_change_km2` | **Territorial gain/loss** (unique field) |
| `munitions_used` | 14 munition types (HIMARS, Kalibr, Iskander-M, etc.) |
| `oblast` | Ukrainian oblast / front region |

---

## Quick Start

```bash
# 1. Generate datasets (from repo root)
python generate_datasets.py

# 2. Run analysis
cd project2-comparative/python/
python analysis_pipeline.py

# 3. Open dashboard (no server needed)
open dashboard/index.html

# 4. Run SQL
sqlite3 sql/comparative_conflict.db < sql/comparative_queries.sql
```

---

## SQL Highlights

```sql
-- Nuclear escalation risk analysis (Pakistan–India)
SELECT event_date, event_type, location, total_fatalities,
       nuclear_tension_index, weapons_used
FROM pak_india_events
WHERE nuclear_tension_index >= 0.60
ORDER BY nuclear_tension_index DESC;

-- RU:UA casualty ratio with running totals (Ukraine–Russia)
SELECT year_month,
       SUM(russian_casualties) AS ru_dead,
       SUM(ukrainian_casualties) AS ua_dead,
       ROUND(CAST(SUM(russian_casualties) AS FLOAT) / NULLIF(SUM(ukrainian_casualties),0), 3) AS ratio,
       SUM(SUM(total_fatalities)) OVER (ORDER BY year_month ROWS UNBOUNDED PRECEDING) AS cumulative
FROM ukr_russia_events
GROUP BY year_month ORDER BY year_month;

-- Cross-conflict normalization
SELECT 'Pakistan-India' AS conflict,
       ROUND(AVG(total_fatalities),2) AS avg_fat_per_event,
       ROUND(100.0*SUM(civilians_killed)/NULLIF(SUM(total_fatalities),0),1) AS civilian_pct
FROM pak_india_events
UNION ALL
SELECT 'Ukraine-Russia',
       ROUND(AVG(total_fatalities),2),
       ROUND(100.0*SUM(civilian_deaths)/NULLIF(SUM(total_fatalities),0),1)
FROM ukr_russia_events;
```

---

## Dashboard Features (5 Tabs)

| Tab | Content |
|-----|---------|
| **PAK–INDIA** | KPIs, nuclear tension gauges by year, event types, weapons, location table |
| **UKRAINE–RUSSIA** | KPIs, annual stacked casualties, monthly attrition, oblast fronts, munitions, RU:UA ratio |
| **COMPARATIVE** | Side-by-side metric cards, radar chart, findings |
| **PAK–INDIA SQL** | Annual table, event types, high nuclear-tension events |
| **UKR–RUSSIA SQL** | Annual war stats, front intensity, munitions analysis |

---

## Data Sources (Real-World)

| Conflict | Sources |
|----------|---------|
| Pakistan–India | [SATP](https://satp.org), [ACLED South Asia](https://acleddata.com), [Dawn](https://dawn.com), [NDTV](https://ndtv.com) |
| Ukraine–Russia | [ISW](https://understandingwar.org), [Oryx](https://www.oryxspioenkop.com), [ACLED Ukraine](https://acleddata.com), [Kyiv Independent](https://kyivindependent.com) |

---

## Author

**Ramesh Kadariya** — CS Student, ISMT College Chitwan, Nepal  
🌐 [rameshkadariya.com.np](https://rameshkadariya.com.np)

---

*Part of a 2-project conflict data analysis portfolio. See also: [Project 1 — US–Iran–Israel Analysis](../project1-mideast/)*
