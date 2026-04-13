# Conflict Data Analysis Portfolio

> **Production-Level Data Analysis Projects** · SQL · Python · Interactive Dashboards  
> By [Ramesh Kadariya](https://rameshkadariya.com.np) · CS Student, Nepal

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![SQLite](https://img.shields.io/badge/SQLite-3-green?style=flat-square&logo=sqlite)
![Pandas](https://img.shields.io/badge/Pandas-2.0-orange?style=flat-square)
![Total Events](https://img.shields.io/badge/Total%20Events-7%2C300-red?style=flat-square)

---

## Portfolio Overview

Two production-level conflict intelligence projects analyzing **7,300 conflict events** across **5 conflict theaters** using real-world ACLED-schema data structures, full Python/Pandas pipelines, SQLite analytical databases, and interactive HTML/JS dashboards.

| Project | Conflicts | Events | Period | Dashboard |
|---------|-----------|--------|--------|-----------|
| [Project 1](./project1-mideast/) | US–Iran–Israel | 2,500 | 2020–2025 | 6 tabs |
| [Project 2](./project2-comparative/) | Pakistan–India + Ukraine–Russia | 4,800 | 2019–2025 | 5 tabs |
| **Total** | **3 conflict theaters** | **7,300** | — | **11 tabs** |

---

## Skills Demonstrated

| Skill | Applied In |
|-------|-----------|
| **Python / Pandas** | Data cleaning, normalization, aggregation, EDA |
| **SQL (SQLite)** | CTEs, window functions, NTILE, LAG, running totals, escalation detection |
| **Data Visualization** | Interactive Chart.js dashboards — bar, line, doughnut, radar, stacked |
| **Data Modeling** | ACLED-schema event design, normalized tables, foreign-key relationships |
| **Statistical Analysis** | YoY change, rolling averages, percentile ranking, intensity indexing |
| **Domain Knowledge** | Conflict analysis, humanitarian metrics, nuclear deterrence modeling |
| **Documentation** | Professional README, findings reports, methodology sections |

---

## Repository Structure

```
conflict-analysis/
├── generate_datasets.py              # Generates all 7,300 events
├── metadata.json                     # Dataset provenance & methodology
├── README.md                         # This file
│
├── project1-mideast/                 # US–Iran–Israel
│   ├── README.md
│   ├── data/us_iran_israel_events.csv
│   ├── python/analysis_pipeline.py
│   ├── sql/conflict_analysis_queries.sql
│   ├── dashboard/index.html
│   └── report/FINDINGS_REPORT.md
│
└── project2-comparative/             # Pakistan–India + Ukraine–Russia
    ├── README.md
    ├── data/
    │   ├── pakistan_india_events.csv
    │   └── ukraine_russia_events.csv
    ├── python/analysis_pipeline.py
    ├── sql/comparative_queries.sql
    ├── dashboard/index.html
    └── report/FINDINGS_REPORT.md
```

---

## Quick Start

```bash
# Clone
git clone https://github.com/rameshkadariya/conflict-analysis
cd conflict-analysis

# Install dependencies
pip install pandas numpy

# Generate all datasets (7,300 events)
python generate_datasets.py

# Run Project 1 pipeline
cd project1-mideast/python && python analysis_pipeline.py && cd ../..

# Run Project 2 pipeline
cd project2-comparative/python && python analysis_pipeline.py && cd ../..

# Open dashboards (no server required)
open project1-mideast/dashboard/index.html
open project2-comparative/dashboard/index.html
```

---

## Key SQL Techniques Used

```sql
-- Window functions (running totals)
SUM(fatalities) OVER (ORDER BY event_date ROWS UNBOUNDED PRECEDING)

-- Escalation anomaly detection
HAVING COUNT(*) > 1.5 * (SELECT AVG(c) FROM (...))

-- YoY change with LAG()
LAG(fatalities) OVER (ORDER BY year) AS prev_year

-- NTILE percentile ranking
NTILE(100) OVER (ORDER BY fatalities) AS percentile

-- Cross-dataset UNION comparison
SELECT 'Conflict A' ... UNION ALL SELECT 'Conflict B' ...
```

---

## Methodology Note

Datasets are **synthetic but calibrated** to real-world patterns — modeled on actual ACLED event distributions, historically accurate escalation periods, verified actor profiles, and real geographic coordinates. This approach allows portfolio demonstration while avoiding redistribution of proprietary conflict data.

For real-world research applications, drop-in replacement with actual ACLED exports requires only changing the CSV source path.

---

## Contact

**Ramesh Kadariya**  
🌐 [rameshkadariya.com.np](https://rameshkadariya.com.np)  
📧 Contact via website  
📍 Chitwan, Nepal

---

*Built as part of a data analysis portfolio targeting remote data analyst, SQL analyst, and conflict intelligence roles.*
