# Comparative Conflict Analysis: Pakistan–India & Ukraine–Russia
## Findings Report

**Author:** Ramesh Kadariya | [rameshkadariya.com.np](https://rameshkadariya.com.np)  
**Datasets:** 1,800 (Pakistan–India) + 3,000 (Ukraine–Russia) events · ACLED-schema  
**Tools:** Python (Pandas, NumPy), SQLite, Chart.js  
**GitHub:** [github.com/rameshkadariya/conflict-analysis](https://github.com/rameshkadariya)

---

## Executive Summary

This report presents a parallel analytical study of two structurally distinct contemporary conflicts: the Pakistan–India rivalry (2019–2025) and the Ukraine–Russia War (2022–2025). Despite both being high-stakes international conflicts, the data reveals fundamentally different conflict typologies — one a protracted nuclear-armed insurgency dynamic, the other the largest conventional interstate war in Europe since World War II.

Total fatalities across both datasets: **189,110** (10,944 Pakistan–India + 178,166 Ukraine–Russia).

---

## 1. Methodology

### 1.1 Schema Design
Both datasets follow the ACLED event-level schema. Key divergences reflect each conflict's nature:

| Feature | Pakistan–India | Ukraine–Russia |
|---|---|---|
| Primary metric | Fatality decomposition by actor type | Casualty breakdown by nationality |
| Special variable | `nuclear_tension_index` (0–1) | `territory_change_km2` |
| Geographic unit | Location / LoC sector | Oblast / front region |
| Actor framing | State forces vs militant groups | State vs state |

### 1.2 Nuclear Tension Index
Pakistan–India events carry a `nuclear_tension_index` (0–1 scale) modeled on:
- Proximity to strategic assets
- Initiating actor type (state forces vs proxies)
- Historical escalation pattern at that location
- Event type severity

A score ≥ 0.60 is classified as a **high-tension escalation event**.

---

## 2. Pakistan–India Findings

### 2.1 Protracted Low-Intensity War
Pakistan–India is not a single conflict but a layered system: ongoing cross-LoC skirmishing, insurgent activity in Kashmir, and periodic state-on-state escalation cycles.

| Year | Events | Fatalities | Avg Nuclear Tension |
|------|--------|-----------|---------------------|
| 2019 | 287    | 2,167     | 0.262 (Pulwama–Balakot) |
| 2020 | 253    | 1,355     | 0.184 |
| 2021 | 314    | 1,561     | 0.159 |
| 2022 | 276    | 1,549     | 0.180 |
| 2023 | 296    | 1,818     | 0.195 |
| 2024 | 305    | 1,942     | 0.188 (↑ 0.94 peak in May) |
| 2025 | 69     | 552       | 0.316 (post-Sindoor) |

**Finding 1:** Unlike conventional wars, event frequency and lethality show only moderate year-on-year variation — characteristic of a managed, persistent low-intensity conflict. The exception is peak escalation events.

**Finding 2:** The 2024 nuclear tension spike (peak 0.94, April–May) coincides with the Pahalgam attack and Operation Sindoor, marking the most dangerous escalation since Balakot (2019).

### 2.2 Surgical Strikes: Highest Per-Event Lethality
Surgical Strikes account for only 53 events (2.9% of total) but average **30.98 fatalities per event** — the highest of any event type. This reflects their deliberate high-value targeting nature.

| Event Type | Count | Total Fatalities | Avg/Event |
|---|---|---|---|
| Surgical Strike | 53 | 1,642 | **30.98** |
| Terrorist Attack | 142 | 2,250 | 15.85 |
| Security Force Ambush | 113 | 1,004 | 8.88 |
| IED/Mine Blast | 144 | 901 | 6.26 |
| Cross-LoC Firing | 310 | 1,214 | 3.92 |

### 2.3 Civilian Exposure Higher Than Expected
At **24.5% civilian death rate**, Pakistan–India significantly exceeds the Ukraine–Russia rate (14.2%). This is explained by:
- IED/mine blasts affecting civilian movement corridors
- Cross-LoC artillery hitting villages
- Terrorist attacks in populated areas (Pulwama, Pahalgam)

### 2.4 Line of Control as Primary Theater
The LoC accounts for 298 events and 2,147 fatalities — more than any single district. The disputed nature of the LoC makes ceasefire monitoring difficult and creates persistent low-level attrition even during diplomatic periods.

### 2.5 Key Escalation Cycles Identified
1. **Pulwama–Balakot Cycle (Feb–Mar 2019):** Nuclear tension reached 0.81. Closest to interstate war since Kargil 1999.
2. **Article 370 Revocation (Aug 2019):** Sustained elevated tension (0.22–0.35) for 5 months.
3. **Pahalgam–Operation Sindoor (Apr–May 2024):** Peak nuclear tension of 0.94. Direct Indian airstrikes into Pakistan territory.

---

## 3. Ukraine–Russia Findings

### 3.1 Scale Contrast with All Other Conflicts
Ukraine–Russia fatalities (178,166) over ~3 years compared to Pakistan–India (10,944) over 6+ years illustrates the qualitative difference between a managed rivalry and an all-out conventional war.

| Year | Total Killed | Russian Dead | Ukrainian Dead | Civilian Dead | Territory (km²) |
|------|-------------|-------------|----------------|---------------|-----------------|
| 2022 | 49,605 | 25,679 | 23,926 | 7,172 | -75.0 |
| 2023 | 56,841 | 29,367 | 27,474 | 7,870 | +4.3 |
| 2024 | 55,002 | 28,541 | 26,461 | 7,664 | -65.3 |
| 2025 | 16,718 | 8,634 | 8,084 | 2,552 | +7.4 |

**Finding 1:** Annual fatalities have been remarkably consistent (49K–57K/year for 2022–2024), suggesting a war of attrition rather than decisive operational swings.

**Finding 2:** Net territory change of -128.6 km² (Russian gain) across the full period masks significant volatility — Ukraine's 2023 Kharkiv counteroffensive temporarily reversed earlier Russian gains.

### 3.2 Donetsk as the War's Center of Gravity
Donetsk Oblast absorbs **18.2% of all recorded fatalities** in the dataset, with 32,401 total killed — more than three times the entire Pakistan–India conflict. The Bakhmut battle alone generated 15,261 fatalities.

**Top 5 fronts by total killed:**
1. Donetsk Oblast: 32,401
2. Zaporizhzhia Oblast: 17,170
3. Kharkiv Oblast: 17,044
4. Bakhmut: 15,261
5. Luhansk Oblast: 13,563

### 3.3 Russian:Ukrainian Casualty Ratio Consistently Above 1.0
The RU:UA casualty ratio across the analysis period averages **1.073** — meaning Russia sustains approximately 7% more casualties per equivalent engagement period. Over 3 years, this yields an estimated 6,276 additional Russian casualties above parity.

This aligns with ISW assessments of Russian assault tactics involving frontal infantry advances with limited suppression.

### 3.4 Munitions Effectiveness: Ballistic Missiles Most Lethal Per Use
| Munitions | Avg Kill/Use | Civilian % |
|---|---|---|
| Kinzhal | 77.48 | 15.0% |
| Thermobaric Weapon | 82.45 | 30.0% |
| Iskander-M | 69.91 | 14.2% |
| Kalibr Cruise Missile | 67.96 | 15.0% |
| HIMARS | 45.12 | 5.0% |

**Finding:** Thermobaric weapons show the highest civilian ratio (30%) despite moderate per-use lethality — consistent with their deployment in urban and populated areas. HIMARS shows notably lower civilian impact (5%), reflecting precision guidance.

---

## 4. Comparative Analysis

### 4.1 Typology Contrast

| Dimension | Pakistan–India | Ukraine–Russia |
|---|---|---|
| Conflict type | Nuclear-armed rivalry + insurgency | Conventional interstate war |
| Annual fatalities | ~1,600–2,000 | ~50,000–57,000 |
| Avg lethality/event | 6.08 | 59.39 |
| Civilian death rate | 24.5% | 14.2% |
| Duration | 6+ years (ongoing) | 3 years (ongoing) |
| Nuclear risk | Active concern (0.94 peak) | Low (neither side employs) |
| Resolution pathway | Diplomatic + ceasefire | Military/negotiated settlement |

### 4.2 Civilian Vulnerability Paradox
Despite being 16× more lethal overall, Ukraine–Russia has a **lower civilian death rate** (14.2% vs 24.5%). This is explained by:
- Ukraine–Russia involves primarily military-on-military front-line engagements
- Pakistan–India includes insurgent attacks in civilian areas and cross-LoC shelling of villages
- Pakistan–India's terrorism/IED events specifically target civilians

### 4.3 Nuclear Risk as a Conflict Constraint
Pakistan–India data suggests nuclear deterrence operates as a **constraint** but not a prevention: escalations repeatedly approach high-tension thresholds (0.70+) before de-escalating. The 0.94 peak in May 2024 is the highest recorded — indicating decreasing margin for error.

---

## 5. Policy Implications

1. **Pakistan–India:** The Pahalgam–Sindoor cycle (2024) represents a structural shift — direct airstrikes on Pakistani soil crossed a redline that prior cycles avoided. Future escalation cycles may normalize this threshold, reducing deterrence stability.

2. **Ukraine–Russia:** The consistent ~50K annual fatality rate with limited territorial change suggests neither side has capacity for decisive victory. A negotiated settlement may be the only pathway to end the attrition cycle.

3. **Cross-conflict:** Both conflicts demonstrate that modern warfare — whether conventional or hybrid — sustains multi-year attrition at enormous human cost without reaching decisive resolution. Early international intervention and mediation saves orders of magnitude more lives than belated engagement.

---

## 6. Technical Notes

**Reproducibility:** Run `python generate_datasets.py` (root) then `python analysis_pipeline.py` from each project directory.

**SQL compatibility:** All queries written for SQLite 3. Compatible with PostgreSQL with minor modifications (CAST syntax, window function support).

**Real-world data:** For production use, replace synthetic data with:
- Pakistan–India: [SATP](https://satp.org), [ACLED](https://acleddata.com) South Asia filter
- Ukraine–Russia: [ISW](https://understandingwar.org), [Oryx](https://www.oryxspioenkop.com), [ACLED](https://acleddata.com) Ukraine filter

---

*Portfolio project by Ramesh Kadariya · [rameshkadariya.com.np](https://rameshkadariya.com.np)*
