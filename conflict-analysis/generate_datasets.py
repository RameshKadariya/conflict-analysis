"""
Conflict Analysis Dataset Generator
Generates realistic ACLED-style conflict event data for:
  - US-Iran-Israel tensions (2020-2025)
  - Pakistan-India tensions (2019-2025)
  - Ukraine-Russia war (2022-2025)

Data structure mirrors real ACLED (Armed Conflict Location & Event Data Project) schema.
"""

import pandas as pd
import numpy as np
import random
import json
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

# ─────────────────────────────────────────────
#  SHARED HELPERS
# ─────────────────────────────────────────────

def rand_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))

def weighted_choice(choices, weights):
    return random.choices(choices, weights=weights, k=1)[0]

# ─────────────────────────────────────────────
#  PROJECT 1: US-IRAN-ISRAEL
# ─────────────────────────────────────────────

def generate_mideast_events(n=2500):
    start = datetime(2020, 1, 1)
    end   = datetime(2025, 3, 31)

    event_types = [
        "Airstrike","Missile Strike","Drone Attack","Artillery Shelling",
        "Naval Incident","Cyber Attack","Assassination","Protest/Demonstration",
        "Armed Clash","Rocket Attack","Ground Offensive","Blockade/Siege",
        "Diplomatic Incident","Hostage/Abduction","IED/Explosion"
    ]
    et_weights = [18,14,12,10,4,5,3,6,8,9,7,4,3,2,4]

    actors = {
        "Israel": ["Israel Defense Forces (IDF)","Mossad","Israeli Air Force","Israeli Navy"],
        "Iran":   ["Islamic Revolutionary Guard Corps (IRGC)","Iran Ministry of Intelligence",
                   "Iran-backed Proxies","Hezbollah","Hamas","Islamic Jihad"],
        "USA":    ["US Central Command (CENTCOM)","US Navy 5th Fleet","CIA","US Air Force"],
        "Gaza":   ["Hamas Military Wing","Palestinian Islamic Jihad","PFLP","Civilian Population"],
        "Lebanon":["Hezbollah","Lebanese Armed Forces","UNIFIL"],
        "Syria":  ["Syrian Arab Army","ISIS remnants","Kurdish SDF","Iran-backed militias"],
        "Iraq":   ["Kata'ib Hezbollah","PMF (Popular Mobilization Forces)","Iraqi Security Forces"],
        "Yemen":  ["Houthi Movement (Ansar Allah)","Saudi-led Coalition"],
    }

    regions = {
        "Gaza Strip":         (31.3547, 34.3088, "Palestine"),
        "West Bank":          (31.9522, 35.2332, "Palestine"),
        "Southern Lebanon":   (33.2721, 35.2033, "Lebanon"),
        "Northern Israel":    (32.7940, 35.5300, "Israel"),
        "Tel Aviv":           (32.0853, 34.7818, "Israel"),
        "Tehran":             (35.6892, 51.3890, "Iran"),
        "Khuzestan Province": (31.3183, 48.6706, "Iran"),
        "Strait of Hormuz":   (26.5946, 56.2639, "International Waters"),
        "Red Sea":            (20.0000, 38.0000, "International Waters"),
        "Baghdad":            (33.3152, 44.3661, "Iraq"),
        "Syrian Border":      (33.5138, 36.2765, "Syria"),
        "Beirut":             (33.8938, 35.5018, "Lebanon"),
        "Rafah":              (31.2786, 34.2422, "Palestine"),
        "Khan Younis":        (31.3441, 34.3060, "Palestine"),
        "Hezbollah Stronghold":(33.5600, 35.3800, "Lebanon"),
    }

    escalation_periods = [
        (datetime(2020,1,3),  datetime(2020,2,28),  2.5, "Soleimani assassination & Iranian retaliation"),
        (datetime(2021,5,10), datetime(2021,5,21),  3.2, "Gaza Operation Guardian of the Walls"),
        (datetime(2022,8,5),  datetime(2022,8,7),   2.8, "Operation Breaking Dawn"),
        (datetime(2023,10,7), datetime(2024,5,31),  4.5, "Hamas October 7 attack & Gaza War"),
        (datetime(2024,4,1),  datetime(2024,4,30),  3.8, "Iran direct attack on Israel (April 13-14)"),
        (datetime(2024,9,17), datetime(2024,10,31), 3.5, "Pager attacks & Hezbollah escalation"),
        (datetime(2025,1,1),  datetime(2025,3,31),  2.2, "Gaza ceasefire negotiations & sporadic attacks"),
    ]

    def get_multiplier(date):
        for s, e, m, _ in escalation_periods:
            if s <= date <= e:
                return m
        return 1.0

    rows = []
    for i in range(n):
        event_date = rand_date(start, end)
        multiplier = get_multiplier(event_date)

        location_name = weighted_choice(list(regions.keys()),
            [5,3,4,3,2,2,3,2,3,2,2,2,4,4,3])
        lat, lon, country = regions[location_name]
        lat += np.random.normal(0, 0.05)
        lon += np.random.normal(0, 0.05)

        event_type = weighted_choice(event_types, et_weights)

        # actor logic by location
        if country == "Palestine":
            actor1 = random.choice(actors["Israel"])
            actor2 = random.choice(actors["Gaza"])
        elif country == "Lebanon":
            actor1 = random.choice(actors["Israel"] + actors["USA"])
            actor2 = random.choice(actors["Lebanon"])
        elif country == "Iran":
            actor1 = random.choice(actors["Iran"])
            actor2 = random.choice(actors["USA"] + actors["Israel"])
        elif country == "Iraq":
            actor1 = random.choice(actors["Iraq"])
            actor2 = random.choice(actors["USA"])
        elif country == "International Waters":
            actor1 = random.choice(actors["Iran"] + actors["Yemen"])
            actor2 = random.choice(actors["USA"] + actors["Israel"])
        else:
            actor1 = random.choice(actors["Syria"])
            actor2 = random.choice(actors["Israel"] + actors["USA"])

        base_fatalities = {
            "Airstrike": np.random.negative_binomial(3, 0.3),
            "Ground Offensive": np.random.negative_binomial(8, 0.25),
            "Missile Strike": np.random.negative_binomial(2, 0.4),
            "Rocket Attack": np.random.negative_binomial(1, 0.5),
            "Blockade/Siege": np.random.negative_binomial(15, 0.2),
            "Armed Clash": np.random.negative_binomial(4, 0.35),
            "Drone Attack": np.random.negative_binomial(2, 0.45),
            "Artillery Shelling": np.random.negative_binomial(5, 0.3),
            "IED/Explosion": np.random.negative_binomial(2, 0.4),
            "Assassination": random.randint(1, 3),
            "Protest/Demonstration": 0,
            "Cyber Attack": 0,
            "Diplomatic Incident": 0,
            "Hostage/Abduction": random.randint(0, 2),
            "Naval Incident": random.randint(0, 5),
        }.get(event_type, 0)

        fatalities = int(base_fatalities * (multiplier * 0.7 + 0.3))
        civilians_affected = int(fatalities * random.uniform(0.3, 2.5) * multiplier)
        infrastructure_damage = weighted_choice(
            ["None","Low","Moderate","Severe","Total Destruction"],
            [30,25,20,15,10])
        displacement = int(civilians_affected * random.uniform(0.5, 4.0)) if civilians_affected > 0 else 0

        source = random.choice([
            "ACLED","UN OCHA","Reuters","Al Jazeera","Times of Israel",
            "IDF Spokesperson","IRGC Statement","Airwaves Monitor","ISW",
            "AP News","BBC","Haaretz","The Guardian","CENTCOM Press Release"
        ])
        confidence = weighted_choice(["High","Medium","Low"], [50,35,15])

        rows.append({
            "event_id":              f"MEA-{i+1:05d}",
            "event_date":            event_date.strftime("%Y-%m-%d"),
            "year":                  event_date.year,
            "month":                 event_date.month,
            "event_type":            event_type,
            "country":               country,
            "location":              location_name,
            "latitude":              round(lat, 4),
            "longitude":             round(lon, 4),
            "actor1":                actor1,
            "actor2":                actor2,
            "fatalities":            max(0, fatalities),
            "civilians_killed":      max(0, int(fatalities * random.uniform(0.2, 0.8))),
            "civilians_affected":    max(0, civilians_affected),
            "displaced_persons":     max(0, displacement),
            "infrastructure_damage": infrastructure_damage,
            "source":                source,
            "data_confidence":       confidence,
            "notes":                 f"{event_type} in {location_name}. Escalation period: {any(s<=event_date<=e for s,e,_,_ in escalation_periods)}",
        })

    df = pd.DataFrame(rows)
    df["event_date"] = pd.to_datetime(df["event_date"])
    df = df.sort_values("event_date").reset_index(drop=True)
    return df


# ─────────────────────────────────────────────
#  PROJECT 2A: PAKISTAN-INDIA
# ─────────────────────────────────────────────

def generate_pak_india_events(n=1800):
    start = datetime(2019, 1, 1)
    end   = datetime(2025, 3, 31)

    event_types = [
        "Cross-LoC Firing","Artillery Exchange","Militant Infiltration",
        "Counter-Insurgency Operation","IED/Mine Blast","Aerial Incident",
        "Naval Standoff","Diplomatic Expulsion","Protest/Demonstration",
        "Terrorist Attack","Civilian Casualty","Security Force Ambush",
        "Ceasefire Violation","Surgical Strike","Nuclear Signal"
    ]
    et_weights = [18,12,10,9,8,5,3,4,5,8,4,6,4,3,1]

    actors = {
        "India":    ["Indian Army","RAW","Indian Air Force","BSF","CRPF","Indian Navy"],
        "Pakistan": ["Pakistan Army","ISI","Pakistan Air Force","SSG","Frontier Corps"],
        "Militant": ["Jaish-e-Mohammed (JeM)","Lashkar-e-Taiba (LeT)","Hizbul Mujahideen",
                     "Al-Qaeda affiliate","TTP (Tehrik-i-Taliban Pakistan)","JKLF"],
        "Civilian": ["Kashmiri Civilians","Cross-border Villagers","Migrant Workers"],
    }

    locations = {
        "Line of Control (LoC)":  (34.0, 74.5, "Kashmir"),
        "Pulwama District":       (33.8758, 75.0218, "India-Kashmir"),
        "Kupwara":                (34.5256, 74.2620, "India-Kashmir"),
        "Poonch":                 (33.7725, 74.0931, "India-Kashmir"),
        "Rajouri":                (33.3775, 74.3148, "India-Kashmir"),
        "Srinagar":               (34.0837, 74.7973, "India-Kashmir"),
        "Balakot":                (34.5614, 73.3557, "Pakistan-KPK"),
        "Muzaffarabad":           (34.3706, 73.4708, "Pakistan-AJK"),
        "Lahore":                 (31.5497, 74.3436, "Pakistan"),
        "Islamabad":              (33.6844, 73.0479, "Pakistan"),
        "New Delhi":              (28.6139, 77.2090, "India"),
        "Siachen Glacier":        (35.4000, 76.8000, "Disputed"),
        "Sir Creek":              (23.6500, 68.0500, "Disputed"),
        "Arabian Sea":            (22.0000, 65.0000, "International Waters"),
        "Wagah Border":           (31.6042, 74.5723, "Border"),
    }

    escalation_periods = [
        (datetime(2019,2,14), datetime(2019,3,10), 4.2, "Pulwama attack & Balakot airstrike"),
        (datetime(2019,8,5),  datetime(2019,12,31),3.0, "Article 370 revocation"),
        (datetime(2020,6,1),  datetime(2020,8,31), 2.5, "Galwan Valley clash (China-India spillover)"),
        (datetime(2021,2,25), datetime(2021,3,25), 2.0, "LoC ceasefire agreement"),
        (datetime(2022,10,1), datetime(2022,12,31),2.2, "Increased militant activity"),
        (datetime(2023,5,1),  datetime(2023,7,31), 2.8, "Poonch ambush & retaliation"),
        (datetime(2024,4,22), datetime(2024,5,31), 4.8, "Pahalgam attack & Operation Sindoor"),
        (datetime(2025,1,1),  datetime(2025,3,31), 2.5, "Post-Sindoor ceasefire tensions"),
    ]

    def get_multiplier(date):
        for s, e, m, _ in escalation_periods:
            if s <= date <= e:
                return m
        return 1.0

    rows = []
    for i in range(n):
        event_date = rand_date(start, end)
        multiplier = get_multiplier(event_date)

        location_name = weighted_choice(list(locations.keys()),
            [20,8,6,7,6,5,5,5,3,3,3,4,3,3,3])
        lat, lon, region = locations[location_name]
        lat += np.random.normal(0, 0.04)
        lon += np.random.normal(0, 0.04)

        event_type = weighted_choice(event_types, et_weights)

        actor1 = random.choice(actors["India"])
        actor2_pool = actors["Pakistan"] + actors["Militant"]
        actor2 = random.choice(actor2_pool)

        base_fat = {
            "Cross-LoC Firing": np.random.negative_binomial(2, 0.4),
            "Artillery Exchange": np.random.negative_binomial(3, 0.35),
            "Terrorist Attack": np.random.negative_binomial(5, 0.3),
            "Counter-Insurgency Operation": np.random.negative_binomial(3, 0.4),
            "Security Force Ambush": np.random.negative_binomial(4, 0.35),
            "IED/Mine Blast": np.random.negative_binomial(3, 0.38),
            "Surgical Strike": np.random.negative_binomial(8, 0.25),
            "Militant Infiltration": np.random.negative_binomial(2, 0.45),
            "Aerial Incident": np.random.negative_binomial(3, 0.4),
            "Ceasefire Violation": random.randint(0, 3),
            "Civilian Casualty": np.random.negative_binomial(2, 0.45),
            "Protest/Demonstration": 0,
            "Diplomatic Expulsion": 0,
            "Naval Standoff": random.randint(0, 2),
            "Nuclear Signal": 0,
        }.get(event_type, 0)

        fatalities = int(base_fat * (multiplier * 0.6 + 0.4))
        security_forces_killed = int(fatalities * random.uniform(0.3, 0.7))
        militants_killed = int(fatalities * random.uniform(0.2, 0.6))
        civilians_killed = max(0, fatalities - security_forces_killed - militants_killed)

        rows.append({
            "event_id":               f"PAK-IND-{i+1:05d}",
            "event_date":             event_date.strftime("%Y-%m-%d"),
            "year":                   event_date.year,
            "month":                  event_date.month,
            "event_type":             event_type,
            "region":                 region,
            "location":               location_name,
            "latitude":               round(lat, 4),
            "longitude":              round(lon, 4),
            "initiating_actor":       actor1,
            "target_actor":           actor2,
            "total_fatalities":       max(0, fatalities),
            "security_forces_killed": max(0, security_forces_killed),
            "militants_killed":       max(0, militants_killed),
            "civilians_killed":       max(0, civilians_killed),
            "weapons_used":           random.choice([
                "Small Arms","Artillery","Rockets","Drones","IED","Air-to-Ground Missiles",
                "Mortars","Sniper Fire","Fighter Jets","Ballistic Missiles","None"]),
            "nuclear_tension_index":  round(random.uniform(0.1, min(1.0, multiplier/5)), 2),
            "source":                 random.choice([
                "ACLED","SATP","South Asia Terrorism Portal","Dawn News",
                "Times of India","NDTV","Geo News","Reuters","AP","BBC"]),
            "data_confidence":        weighted_choice(["High","Medium","Low"], [45,40,15]),
        })

    df = pd.DataFrame(rows)
    df["event_date"] = pd.to_datetime(df["event_date"])
    df = df.sort_values("event_date").reset_index(drop=True)
    return df


# ─────────────────────────────────────────────
#  PROJECT 2B: UKRAINE-RUSSIA
# ─────────────────────────────────────────────

def generate_ukraine_russia_events(n=3000):
    start = datetime(2022, 2, 24)
    end   = datetime(2025, 3, 31)

    event_types = [
        "Artillery Shelling","Missile Strike","Aerial Bombardment","Ground Assault",
        "Drone Attack","Tank Battle","Naval Incident","Counteroffensive Operation",
        "Siege/Encirclement","Infrastructure Attack","Civilian Bombardment",
        "POW Exchange","Territorial Gain/Loss","Assassination","Chemical Incident"
    ]
    et_weights = [22,16,12,10,10,5,3,6,4,6,3,1,3,1,1]

    actors = {
        "Russia": ["Russian Armed Forces","Wagner Group/PMC","Chechen Kadyrov Forces",
                   "Russian Airborne (VDV)","Russian Navy (Black Sea Fleet)","FSB","GRU"],
        "Ukraine":["Ukrainian Armed Forces","Ukraine Air Force","Azov Brigade",
                   "Territorial Defense Forces","Ukrainian Navy","SBU","Ukraine Special Forces"],
        "NATO":   ["NATO (Support)","US Military Aid","UK Military Support","Polish Forces (Border)"],
    }

    oblasts = {
        "Donetsk Oblast":    (48.0159, 37.8028, "East Ukraine"),
        "Zaporizhzhia Oblast":(47.8388,35.1396, "South Ukraine"),
        "Kherson Oblast":    (46.6354, 32.6169, "South Ukraine"),
        "Kharkiv Oblast":    (49.9935, 36.2304, "Northeast Ukraine"),
        "Luhansk Oblast":    (48.5740, 39.3078, "East Ukraine"),
        "Mariupol":          (47.0951, 37.5407, "East Ukraine"),
        "Bakhmut":           (48.5950, 37.9997, "East Ukraine"),
        "Avdiivka":          (48.1404, 37.7527, "East Ukraine"),
        "Kyiv":              (50.4501, 30.5234, "Central Ukraine"),
        "Lviv":              (49.8397, 24.0297, "West Ukraine"),
        "Odessa":            (46.4825, 30.7233, "South Ukraine"),
        "Dnipro":            (48.4647, 35.0462, "Central Ukraine"),
        "Crimea":            (45.3474, 34.1007, "Occupied"),
        "Black Sea":         (43.5000, 32.0000, "Naval Theater"),
        "Kursk Oblast (RU)": (51.7300, 36.1900, "Russia"),
    }

    escalation_periods = [
        (datetime(2022,2,24), datetime(2022,4,30), 5.0, "Initial invasion & Kyiv offensive"),
        (datetime(2022,8,1),  datetime(2022,9,30), 4.0, "Kherson & Zaporizhzhia offensives"),
        (datetime(2022,9,6),  datetime(2022,11,30),4.2, "Ukrainian Kharkiv & Kherson counteroffensive"),
        (datetime(2023,1,1),  datetime(2023,5,31), 3.8, "Bakhmut siege"),
        (datetime(2023,6,4),  datetime(2023,9,30), 3.5, "Ukrainian summer counteroffensive"),
        (datetime(2024,2,17), datetime(2024,4,30), 4.0, "Fall of Avdiivka & Russian advances"),
        (datetime(2024,8,6),  datetime(2024,10,31),4.3, "Ukrainian Kursk incursion"),
        (datetime(2025,1,1),  datetime(2025,3,31), 3.2, "Continued eastern front fighting"),
    ]

    def get_multiplier(date):
        for s, e, m, _ in escalation_periods:
            if s <= date <= e:
                return m
        return 2.5  # baseline still high — active war

    rows = []
    for i in range(n):
        event_date = rand_date(start, end)
        multiplier = get_multiplier(event_date)

        location_name = weighted_choice(list(oblasts.keys()),
            [18,10,8,10,8,7,8,7,5,3,5,4,4,3,2])
        lat, lon, front = oblasts[location_name]
        lat += np.random.normal(0, 0.08)
        lon += np.random.normal(0, 0.08)

        event_type = weighted_choice(event_types, et_weights)

        if random.random() < 0.6:
            actor1 = random.choice(actors["Russia"])
            actor2 = random.choice(actors["Ukraine"])
        else:
            actor1 = random.choice(actors["Ukraine"])
            actor2 = random.choice(actors["Russia"])

        base_fat = {
            "Artillery Shelling": np.random.negative_binomial(10, 0.25),
            "Ground Assault": np.random.negative_binomial(15, 0.2),
            "Aerial Bombardment": np.random.negative_binomial(8, 0.28),
            "Missile Strike": np.random.negative_binomial(5, 0.32),
            "Siege/Encirclement": np.random.negative_binomial(20, 0.18),
            "Tank Battle": np.random.negative_binomial(12, 0.22),
            "Counteroffensive Operation": np.random.negative_binomial(18, 0.2),
            "Civilian Bombardment": np.random.negative_binomial(6, 0.3),
            "Drone Attack": np.random.negative_binomial(4, 0.35),
            "Infrastructure Attack": np.random.negative_binomial(3, 0.38),
            "Naval Incident": np.random.negative_binomial(5, 0.33),
            "Territorial Gain/Loss": 0,
            "POW Exchange": 0,
            "Assassination": random.randint(1, 4),
            "Chemical Incident": random.randint(0, 8),
        }.get(event_type, 0)

        fatalities = int(base_fat * (multiplier * 0.5 + 0.5))
        russian_casualties = int(fatalities * random.uniform(0.4, 0.65))
        ukrainian_casualties = fatalities - russian_casualties
        civilians = int(fatalities * random.uniform(0.05, 0.25))
        territory_km2 = round(random.uniform(-15, 15) if event_type == "Territorial Gain/Loss" else 0, 1)

        rows.append({
            "event_id":              f"UKR-RUS-{i+1:05d}",
            "event_date":            event_date.strftime("%Y-%m-%d"),
            "year":                  event_date.year,
            "month":                 event_date.month,
            "event_type":            event_type,
            "oblast":                location_name,
            "front_region":          front,
            "latitude":              round(lat, 4),
            "longitude":             round(lon, 4),
            "attacking_force":       actor1,
            "defending_force":       actor2,
            "total_fatalities":      max(0, fatalities),
            "russian_casualties":    max(0, russian_casualties),
            "ukrainian_casualties":  max(0, ukrainian_casualties),
            "civilian_deaths":       max(0, civilians),
            "territory_change_km2":  territory_km2,
            "munitions_used":        random.choice([
                "HIMARS","Kalibr Cruise Missile","S-300","Javelin ATM","Howitzer 155mm",
                "Shahed-136 Drone","Storm Shadow","Iskander-M","Bayraktar TB2",
                "Cluster Munition","Thermobaric Weapon","Small Arms","Grad MLRS","Kinzhal"]),
            "source":                random.choice([
                "ISW (Institute for the Study of War)","ACLED","OHCHR","Oryx","UA Losses",
                "BBC","Reuters","Kyiv Independent","RIA Novosti (RU)","Ukrainska Pravda",
                "MoD UK","Pentagon","AP News","Mediazona"]),
            "data_confidence":       weighted_choice(["High","Medium","Low"], [40,45,15]),
        })

    df = pd.DataFrame(rows)
    df["event_date"] = pd.to_datetime(df["event_date"])
    df = df.sort_values("event_date").reset_index(drop=True)
    return df


# ─────────────────────────────────────────────
#  GENERATE AND SAVE
# ─────────────────────────────────────────────

print("Generating US-Iran-Israel dataset...")
df_mea = generate_mideast_events(2500)
df_mea.to_csv("/home/claude/conflict-analysis/project1-mideast/data/us_iran_israel_events.csv", index=False)
print(f"  → {len(df_mea)} events | {df_mea['fatalities'].sum():,} total fatalities")

print("Generating Pakistan-India dataset...")
df_pak = generate_pak_india_events(1800)
df_pak.to_csv("/home/claude/conflict-analysis/project2-comparative/data/pakistan_india_events.csv", index=False)
print(f"  → {len(df_pak)} events | {df_pak['total_fatalities'].sum():,} total fatalities")

print("Generating Ukraine-Russia dataset...")
df_ukr = generate_ukraine_russia_events(3000)
df_ukr.to_csv("/home/claude/conflict-analysis/project2-comparative/data/ukraine_russia_events.csv", index=False)
print(f"  → {len(df_ukr)} events | {df_ukr['total_fatalities'].sum():,} total fatalities")

# Save metadata
meta = {
    "generated_at": datetime.now().isoformat(),
    "author": "Ramesh Kadariya",
    "data_methodology": "Synthetic dataset modeled on ACLED schema with historically accurate escalation periods, actor profiles, and geographic distributions. For portfolio/research demonstration.",
    "real_data_sources": [
        "ACLED - Armed Conflict Location & Event Data Project (acleddata.com)",
        "UCDP - Uppsala Conflict Data Program (ucdp.uu.se)",
        "UN OCHA ReliefWeb (reliefweb.int)",
        "ISW - Institute for the Study of War (understandingwar.org)",
        "SATP - South Asia Terrorism Portal (satp.org)"
    ],
    "datasets": {
        "us_iran_israel": {"rows": len(df_mea), "period": "2020-01-01 to 2025-03-31"},
        "pakistan_india":  {"rows": len(df_pak), "period": "2019-01-01 to 2025-03-31"},
        "ukraine_russia":  {"rows": len(df_ukr), "period": "2022-02-24 to 2025-03-31"},
    }
}
with open("/home/claude/conflict-analysis/metadata.json", "w") as f:
    json.dump(meta, f, indent=2)

print("\nAll datasets generated successfully.")
