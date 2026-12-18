"""Cleaning and summary functions for the food hygiene data."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data" / "establishments.csv"

# A few places people around the area will know, for distance searches.
LANDMARKS = {
    "UEL Docklands campus": (51.5077, 0.0647),
    "UEL Stratford campus": (51.5413, 0.0056),
    "Stratford station": (51.5416, -0.0033),
    "Canning Town station": (51.5136, 0.0083),
    "Whitechapel station": (51.5195, -0.0598),
    "East Ham station": (51.5394, 0.0518),
}

# Shorter names for the FSA business types.
SHORT_TYPES = {
    "Restaurant/Cafe/Canteen": "Restaurant or cafe",
    "Takeaway/sandwich shop": "Takeaway",
    "Retailers - other": "Shop (other)",
    "Retailers - supermarkets/hypermarkets": "Supermarket",
    "Other catering premises": "Other catering",
    "Caring Premises": "Care home or nursery",
    "School/college/university": "School or college",
    "Pub/bar/nightclub": "Pub or bar",
    "Mobile caterer": "Food van or stall",
    "Hotel/bed & breakfast/guest house": "Hotel or B&B",
    "Manufacturers/packers": "Manufacturer",
    "Distributors/Transporters": "Distributor",
    "Importers/Exporters": "Importer",
    "Farmers/growers": "Farm",
}

RATING_LABELS = {
    5: "5 Very good",
    4: "4 Good",
    3: "3 Generally satisfactory",
    2: "2 Improvement necessary",
    1: "1 Major improvement necessary",
    0: "0 Urgent improvement necessary",
}


def distance_km(lat1, lon1, lat2, lon2):
    """Straight-line distance between two points on Earth (haversine formula)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def load(path: Path = DATA, today: str | None = None) -> pd.DataFrame:
    """Load the raw file and keep only places with a 0 to 5 rating."""
    df = pd.read_csv(path, dtype={"rating": str})
    rated = df[df["rating"].isin(list("012345"))].copy()
    rated["rating"] = rated["rating"].astype(int)
    rated["rating_date"] = pd.to_datetime(rated["rating_date"], errors="coerce")
    today_ts = pd.Timestamp(today) if today else pd.Timestamp.today().normalize()
    rated["years_since_inspection"] = ((today_ts - rated["rating_date"]).dt.days / 365.25).round(1)
    rated["type"] = rated["business_type"].map(SHORT_TYPES).fillna(rated["business_type"])
    rated["low_rating"] = rated["rating"] <= 2
    return rated.reset_index(drop=True)


def by_group(df: pd.DataFrame, column: str, min_places: int = 0) -> pd.DataFrame:
    """Share of places rated 5 and rated 0-2 for each value of `column`."""
    out = df.groupby(column).agg(
        places=("rating", "size"),
        pct_rated_5=("rating", lambda r: round((r == 5).mean() * 100, 1)),
        pct_rated_0_to_2=("low_rating", lambda r: round(r.mean() * 100, 1)),
    )
    return out[out["places"] >= min_places].sort_values("pct_rated_0_to_2", ascending=False)


AREAS = {
    "hygiene_score": "Food handling and hygiene",
    "structural_score": "Building and cleanliness",
    "management_score": "Management and records",
}


def problem_areas(df: pd.DataFrame, serious: int = 10) -> pd.DataFrame:
    """How often each part of the inspection went badly, for low- and top-rated places.

    Inspectors give penalty points in three areas (higher is worse). A score
    of `serious` points or more in an area counts as a serious problem there.
    """
    scored = df.dropna(subset=list(AREAS))
    groups = {"Rated 0 to 2": scored[scored["low_rating"]], "Rated 5": scored[scored["rating"] == 5]}
    out = pd.DataFrame(
        {name: [(g[col] >= serious).mean() * 100 for col in AREAS] for name, g in groups.items()},
        index=list(AREAS.values()),
    )
    return out.round(1)


def near(df: pd.DataFrame, landmark: str, radius_km: float = 1.0) -> pd.DataFrame:
    """Places within `radius_km` of a landmark, closest first."""
    lat, lon = LANDMARKS[landmark]
    located = df.dropna(subset=["latitude", "longitude"]).copy()
    located["distance_km"] = distance_km(lat, lon, located["latitude"], located["longitude"]).round(2)
    return located[located["distance_km"] <= radius_km].sort_values("distance_km")
