"""
01_get_data.py
---------------
Builds the three raw datasets the project runs on.

PRIMARY SOURCE (real data):
    Swiss National Mammal Databank - Larger Carnivores Monitoring Program (KORA),
    published openly via GBIF: https://doi.org/10.15468/5ktxhj
    Wolf / lynx / bear / golden jackal / wildcat occurrences across Switzerland,
    1993 to present, validated by KORA (camera traps, genetics, dead finds,
    livestock kills, tracks, sightings) with SCALP reliability categories.

There are two ways to get the real data:
    1. Programmatic: `pip install pygbif` then run with `--source gbif`
       (downloads the occurrence set filtered to Switzerland).
    2. Manual: download the Darwin Core CSV from the GBIF dataset page above,
       drop it in data/raw/, and run with `--source csv --path <file>`.

FALLBACK (default): if no internet / no GBIF access, this script generates a
realistic synthetic dataset that mirrors the real Darwin Core schema and Swiss
geography (cantons, the 5 wolf management compartments, plausible coordinates,
SCALP categories, seasonal kill patterns). The whole pipeline then runs offline
so the repo is reproducible by anyone, anywhere. Synthetic rows are clearly
flagged with data_source = 'synthetic'.

Usage:
    python src/01_get_data.py                 # synthetic, reproducible
    python src/01_get_data.py --source gbif    # real data via pygbif
"""

import argparse
import os
import numpy as np
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
SEED = 42

# --- Swiss wolf-management geography -----------------------------------------
# 5 main compartments (Swiss Wolf Concept, FOEN). Cantons mapped to the
# compartment where most of their alpine area falls. Wolf presence in CH is
# heavily concentrated in the alpine south-east (Valais, Graubünden, Ticino).
COMPARTMENTS = {
    "I_NE":  ["SG", "AI", "AR", "GL", "SZ"],
    "II_NW": ["BE", "FR", "LU", "OW", "NW"],
    "III_W": ["VD", "VS_W"],
    "IV_SE": ["GR", "GL_E"],          # Graubünden = top wolf hotspot
    "V_S":   ["TI", "VS_E", "UR"],    # Valais east + Ticino = strong presence
}
# relative wolf-presence weight per canton (drives how many observations land where)
CANTON_WEIGHT = {
    "VS_E": 0.20, "GR": 0.22, "TI": 0.12, "VS_W": 0.10, "UR": 0.06,
    "BE": 0.06, "VD": 0.05, "GL": 0.03, "GL_E": 0.03, "SG": 0.03,
    "FR": 0.02, "LU": 0.02, "SZ": 0.01, "OW": 0.01, "NW": 0.01,
    "AI": 0.005, "AR": 0.005,
}
# rough lat/lon centroid per canton key for plausible map points
CANTON_CENTROID = {
    "VS_E": (46.20, 7.95), "VS_W": (46.20, 7.10), "GR": (46.65, 9.55),
    "GL_E": (46.95, 9.10), "TI": (46.35, 8.85), "UR": (46.80, 8.65),
    "BE": (46.55, 7.80), "VD": (46.45, 6.90), "GL": (47.00, 9.05),
    "SG": (47.20, 9.30), "FR": (46.70, 7.10), "LU": (47.05, 8.10),
    "SZ": (47.05, 8.75), "OW": (46.85, 8.25), "NW": (46.95, 8.40),
    "AI": (47.30, 9.42), "AR": (47.38, 9.30),
}
SPECIES = ["Wolf", "Lynx", "Bear", "Golden Jackal", "Wildcat"]
SPECIES_WEIGHT = [0.55, 0.28, 0.03, 0.06, 0.08]
OBS_TYPES = ["camera_trap", "genetic", "dead_find", "livestock_kill",
             "track_sign", "sighting"]
OBS_WEIGHT = [0.30, 0.15, 0.04, 0.18, 0.18, 0.15]
SCALP = [1, 2, 3]            # 1 = hard fact, 2 = confirmed, 3 = unverified
SCALP_WEIGHT = [0.45, 0.30, 0.25]


def _compartment_for(canton: str) -> str:
    for comp, cantons in COMPARTMENTS.items():
        if canton in cantons:
            return comp
    return "II_NW"


def generate_observations(n: int = 6500) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    cantons = list(CANTON_WEIGHT.keys())
    w = np.array(list(CANTON_WEIGHT.values()))
    w = w / w.sum()

    canton = rng.choice(cantons, size=n, p=w)
    species = rng.choice(SPECIES, size=n, p=SPECIES_WEIGHT)

    # wolves expanding over time -> more recent years carry more observations
    year_w = np.array([0.03, 0.04, 0.05, 0.06, 0.07, 0.09,
                       0.11, 0.13, 0.14, 0.15, 0.13], dtype=float)
    years = np.arange(2015, 2026)
    year = rng.choice(years, size=n, p=year_w / year_w.sum())

    # seasonality: livestock kills + sightings spike in the summering season
    month = rng.integers(1, 13, size=n)

    obs_type = rng.choice(OBS_TYPES, size=n, p=OBS_WEIGHT)
    scalp = rng.choice(SCALP, size=n, p=SCALP_WEIGHT)

    rows = []
    for i in range(n):
        c = canton[i]
        m = int(month[i])
        ot = obs_type[i]
        # push livestock_kill events toward Jun-Sep (alpine summering)
        if ot == "livestock_kill" and rng.random() < 0.8:
            m = int(rng.choice([6, 7, 8, 9], p=[0.2, 0.3, 0.3, 0.2]))
        lat0, lon0 = CANTON_CENTROID[c]
        lat = round(lat0 + rng.normal(0, 0.12), 5)
        lon = round(lon0 + rng.normal(0, 0.14), 5)
        n_ind = int(max(1, rng.poisson(1.3))) if species[i] == "Wolf" else 1
        day = int(rng.integers(1, 29))
        rows.append({
            "observation_id": f"OBS{i:06d}",
            "event_date": f"{int(year[i])}-{m:02d}-{day:02d}",
            "year": int(year[i]),
            "month": m,
            "species": species[i],
            "canton": c.replace("_E", "").replace("_W", ""),
            "canton_key": c,
            "compartment": _compartment_for(c),
            "latitude": lat,
            "longitude": lon,
            "observation_type": ot,
            "scalp_category": int(scalp[i]),
            "n_individuals": n_ind,
            "data_source": "synthetic",
        })
    df = pd.DataFrame(rows)
    return df.sort_values("event_date").reset_index(drop=True)


def generate_pastures(n: int = 220) -> pd.DataFrame:
    """Alpine summering pastures (Sömmerungsbetriebe) with their livestock and
    current herd-protection level. Mirrors Swiss agricultural-census structure."""
    rng = np.random.default_rng(SEED + 1)
    cantons = list(CANTON_WEIGHT.keys())
    w = np.array(list(CANTON_WEIGHT.values()))
    w = w / w.sum()
    rows = []
    protection_levels = ["none", "fence", "guard_dog", "watchman"]
    prot_w = [0.45, 0.25, 0.22, 0.08]
    for i in range(n):
        c = rng.choice(cantons, p=w)
        lat0, lon0 = CANTON_CENTROID[c]
        lt = "sheep" if rng.random() < 0.7 else rng.choice(["goat", "cattle"])
        n_animals = int(rng.integers(40, 600)) if lt == "sheep" else int(rng.integers(20, 180))
        rows.append({
            "pasture_id": f"ALP{i:04d}",
            "pasture_name": f"Alp {c}-{i:03d}",
            "canton": c.replace("_E", "").replace("_W", ""),
            "canton_key": c,
            "compartment": _compartment_for(c),
            "elevation_m": int(rng.integers(1400, 2500)),
            "latitude": round(lat0 + rng.normal(0, 0.13), 5),
            "longitude": round(lon0 + rng.normal(0, 0.15), 5),
            "livestock_type": lt,
            "n_animals": n_animals,
            "herd_protection": rng.choice(protection_levels, p=prot_w),
            "data_source": "synthetic",
        })
    return pd.DataFrame(rows)


def generate_deployments(n: int = 140) -> pd.DataFrame:
    """OPPAL volunteer watch-night deployments (the intervention we evaluate)."""
    rng = np.random.default_rng(SEED + 2)
    cantons = ["VS_E", "GR", "TI", "VS_W", "UR", "BE", "VD"]
    rows = []
    for i in range(n):
        c = rng.choice(cantons)
        year = int(rng.choice([2022, 2023, 2024, 2025], p=[0.15, 0.25, 0.3, 0.3]))
        month = int(rng.choice([6, 7, 8, 9], p=[0.2, 0.3, 0.3, 0.2]))
        rows.append({
            "deployment_id": f"DEP{i:04d}",
            "year": year,
            "month": month,
            "canton": c.replace("_E", "").replace("_W", ""),
            "canton_key": c,
            "compartment": _compartment_for(c),
            "volunteer_nights": int(rng.integers(1, 6)),
            "data_source": "synthetic",
        })
    return pd.DataFrame(rows)


def fetch_gbif():
    """Real-data path. Requires `pip install pygbif` and internet access."""
    from pygbif import occurrences as occ  # noqa
    print("Querying GBIF (KORA dataset, Switzerland) ...")
    # datasetKey for the KORA Larger Carnivores Monitoring Program:
    dataset_key = "e232367a-6346-4069-9830-f1bcbd67631a"
    recs, offset, limit = [], 0, 300
    while True:
        page = occ.search(datasetKey=dataset_key, country="CH",
                          limit=limit, offset=offset)
        recs.extend(page["results"])
        if page["endOfRecords"] or offset > 9000:
            break
        offset += limit
    df = pd.json_normalize(recs)
    print(f"  pulled {len(df)} real occurrence records")
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["synthetic", "gbif"], default="synthetic")
    args = ap.parse_args()
    os.makedirs(RAW_DIR, exist_ok=True)

    if args.source == "gbif":
        try:
            raw = fetch_gbif()
            raw.to_csv(os.path.join(RAW_DIR, "gbif_raw.csv"), index=False)
            print("Saved real GBIF pull to data/raw/gbif_raw.csv "
                  "(map its columns to the schema in 02_build_database.py).")
        except Exception as e:  # noqa
            print(f"GBIF pull failed ({e}); falling back to synthetic.")
            args.source = "synthetic"

    if args.source == "synthetic":
        obs = generate_observations()
        past = generate_pastures()
        dep = generate_deployments()
        obs.to_csv(os.path.join(RAW_DIR, "carnivore_observations.csv"), index=False)
        past.to_csv(os.path.join(RAW_DIR, "alpine_pastures.csv"), index=False)
        dep.to_csv(os.path.join(RAW_DIR, "oppal_deployments.csv"), index=False)
        print(f"Wrote {len(obs)} observations, {len(past)} pastures, "
              f"{len(dep)} deployments to data/raw/")


if __name__ == "__main__":
    main()
