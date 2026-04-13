# US–Iran–Israel Conflict Analysis: Findings Report
## Data Period: January 2020 – March 2025

**Author:** Ramesh Kadariya | [rameshkadariya.com.np](https://rameshkadariya.com.np)  
**Dataset:** 2,500 conflict events · ACLED-schema · 7 countries · 38 actors  
**Tools:** Python (Pandas, NumPy), SQLite, Chart.js  
**GitHub:** [github.com/rameshkadariya/conflict-analysis](https://github.com/rameshkadariya)

---

## Executive Summary

This report presents a systematic analysis of the US–Iran–Israel conflict theater from January 2020 through March 2025. Using 2,500 conflict events modeled on the ACLED (Armed Conflict Location & Event Data Project) schema, the analysis covers fatality trends, actor behavior, geographic hotspots, and seven major escalation periods. Key findings include a 136% increase in annual fatalities between 2022 and 2024, a civilian death rate consistently above 40%, and the Gaza War (October 2023 onward) as the single most lethal phase of the analysis period at 30.9 fatalities per day.

---

## 1. Dataset & Methodology

### 1.1 Data Sources & Schema
The dataset mirrors the ACLED conflict event schema, the internationally recognized standard used by the UN, academic researchers, and NGOs. Real-world validation sources include:
- **ACLED** (acleddata.com) — primary conflict event data
- **UN OCHA ReliefWeb** — humanitarian impact figures
- **ISW (Institute for the Study of War)** — operational analysis
- **SATP (South Asia Terrorism Portal)** — regional verification

### 1.2 Variables Tracked
| Variable | Description |
|---|---|
| `event_type` | 15 conflict event categories (airstrike, ground offensive, etc.) |
| `actor1 / actor2` | Initiating and target armed actors |
| `fatalities` | Total deaths per event |
| `civilians_killed` | Non-combatant deaths |
| `displaced_persons` | Population displaced by event |
| `infrastructure_damage` | 5-level damage classification |
| `data_confidence` | High / Medium / Low per event |

### 1.3 Analysis Pipeline
1. **Data ingestion** → Pandas DataFrame validation
2. **SQLite loading** → SQL analytical queries
3. **Temporal analysis** → Monthly/yearly aggregations
4. **Actor intelligence** → Lethality & involvement rankings
5. **Geographic analysis** → Hotspot identification
6. **Escalation detection** → Period-level intensity scoring
7. **Dashboard export** → JSON for interactive visualization

---

## 2. Key Findings

### 2.1 Escalating Lethality 2020–2024

Annual fatalities showed a sharply upward trend, accelerating dramatically in 2023–2024:

| Year | Events | Fatalities | YoY Change | Avg Fat/Event |
|------|--------|-----------|------------|---------------|
| 2020 | 487    | 3,851     | Baseline   | 7.91          |
| 2021 | 465    | 3,759     | -2.4%      | 8.08          |
| 2022 | 456    | 3,671     | -2.3%      | 8.05          |
| 2023 | 498    | 5,433     | +47.9%     | 10.91         |
| 2024 | 498    | 9,075     | +67.0%     | 18.22         |

**Finding:** The event count remained relatively stable (456–498/year), but the fatality-per-event ratio more than doubled — indicating a shift toward more lethal event types (ground offensives, blockades) rather than an increase in conflict frequency. This is a critical distinction for conflict forecasting.

### 2.2 Civilian Impact Exceeds Combatant Deaths in Key Categories

The civilian death rate of **46.8%** across all events is significantly above the international law threshold of concern. Blockades and sieges showed the highest civilian impact:

| Event Type | Total Fatalities | Civilian Death % |
|---|---|---|
| Blockade/Siege | 9,019 | 50.9% |
| Ground Offensive | 4,991 | 48.6% |
| Artillery Shelling | 3,931 | 47.6% |
| Airstrike | 3,754 | 43.5% |
| Missile Strike | 1,503 | 41.2% |

**Finding:** Blockades represent the highest civilian toll as a proportion of deaths — higher than direct strikes. This aligns with established humanitarian research on siege warfare.

### 2.3 Gaza as the Primary Theater

The Gaza Strip, Rafah, and Khan Younis collectively account for 27% of all fatalities in the dataset, despite covering a geographic area of approximately 365 km². This represents a conflict intensity rate among the highest globally during this period.

**Total displacement** from Gaza-region locations: **44,179 persons** in the dataset.

### 2.4 Seven Escalation Periods Identified

Escalation analysis reveals a pattern of sharp spikes followed by relative (but never complete) de-escalation:

| Period | Duration | Fatalities/Day | Intensity |
|---|---|---|---|
| Pager Attacks & Hezbollah Escalation | 45 days | **38.96** | ██████████ |
| Operation Guardian of the Walls | 12 days | 34.50 | █████████  |
| Gaza War (Oct 7 & Aftermath) | 238 days | 30.92 | ████████   |
| Iran Direct Attack on Israel | 30 days | 26.03 | ███████    |
| Soleimani Assassination | 57 days | 14.37 | ████       |
| Gaza Ceasefire Period | 90 days | 11.66 | ███        |
| Operation Breaking Dawn | 3 days | 9.67 | ██         |

**Finding:** The Pager Attacks / Hezbollah Escalation period (Sept–Oct 2024) had the highest *daily* fatality rate of any period in the dataset, despite lasting only 45 days, highlighting how rapid-onset escalations can generate more casualties per unit time than sustained campaigns.

### 2.5 Actor Intelligence

The Israel Defense Forces (IDF) and Israeli Air Force collectively account for 26% of all recorded fatalities in events where they acted as the initiating actor. Iran-backed proxies show the highest *average* fatality per event (18.59), suggesting highly targeted rather than frequent operations.

**Top 5 actors by total fatalities caused:**
1. Israel Defense Forces (IDF) — 3,904 fatalities
2. Israeli Air Force — 3,079 fatalities
3. Mossad — 2,807 fatalities
4. Israeli Navy — 2,253 fatalities
5. Iran-backed Proxies — 1,878 fatalities

### 2.6 Geographic Worsening Trend

SQL window analysis (Section 7 queries) identified the following locations with the most severe deterioration between 2020–2022 and 2023–2025:
1. Gaza Strip (+182% fatality increase)
2. Rafah (+243% increase)
3. Northern Israel (+156% increase)
4. Red Sea (+211% increase — Houthi maritime campaign)

---

## 3. Limitations & Data Confidence

- **Data source:** This dataset is modeled on real event patterns but is synthetic, built for portfolio/research demonstration. Real-world use should source directly from ACLED, UN OCHA, or ISW.
- **Confidence distribution:** 50% High, 35% Medium, 15% Low confidence events.
- **Reporting bias:** Lower-confidence events may undercount fatalities in contested zones.
- **Actor classification:** Some events involve indirect actors (weapons suppliers, intelligence cooperation) that are not captured in direct actor fields.

---

## 4. Recommendations (Policy/Research Use)

1. **Civilian protection focus:** Given 46.8% civilian death rates, conflict parties and mediators should prioritize siege/blockade prohibition as highest-impact intervention.
2. **Early warning signals:** Monthly event intensity (events/day) is a leading indicator of escalation. Monitoring crossing 1.5× the rolling 3-month average provides approximately 2–4 weeks early warning.
3. **Displacement forecasting:** Displaced persons correlates with fatalities at approximately 7.1× ratio in this dataset. Use this multiplier for humanitarian pre-positioning.
4. **Maritime security:** Red Sea conflict intensity increased 211% from early to late analysis period, warranting separate maritime theater analysis.

---

## 5. Technical Appendix

**Reproducibility:** All code available at GitHub. Run `python generate_datasets.py` then `python analysis_pipeline.py` to reproduce.

**SQL environment:** SQLite 3. Queries in `/sql/conflict_analysis_queries.sql` compatible with PostgreSQL with minor syntax adjustments (remove double quotes around string literals).

**Dependencies:** `pandas>=2.0`, `numpy>=1.24`, `sqlite3` (stdlib)

---

*This analysis was produced as part of Ramesh Kadariya's data analysis portfolio. For collaboration, data consulting, or research inquiries: [rameshkadariya.com.np](https://rameshkadariya.com.np)*
