"""Download food hygiene ratings for five East London boroughs.

Data comes from the Food Standards Agency's public ratings API
(https://api.ratings.food.gov.uk), published under the Open Government Licence.

    python src/download.py
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import pandas as pd

API = "https://api.ratings.food.gov.uk/Establishments"
HEADERS = {"x-api-version": "2", "accept": "application/json"}
OUT = Path(__file__).resolve().parents[1] / "data" / "establishments.csv"

# FSA local authority ids
BOROUGHS = {
    "Newham": 112,
    "Tower Hamlets": 117,
    "Hackney": 99,
    "Waltham Forest": 118,
    "Barking and Dagenham": 88,
}


def fetch_borough(authority_id: int, page_size: int = 5000) -> list[dict]:
    rows, page = [], 1
    while True:
        url = f"{API}?localAuthorityId={authority_id}&pageSize={page_size}&pageNumber={page}"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.load(resp)
        rows += data["establishments"]
        if page >= data["meta"]["totalPages"]:
            return rows
        page += 1


def flatten(raw: list[dict]) -> pd.DataFrame:
    """Keep the useful fields and give them simple column names."""
    return pd.DataFrame(
        {
            "fhrs_id": r["FHRSID"],
            "name": r["BusinessName"],
            "business_type": r["BusinessType"],
            "address": ", ".join(p for p in (r["AddressLine1"], r["AddressLine2"]) if p),
            "postcode": r["PostCode"].strip(),
            "borough": r["LocalAuthorityName"],
            "rating": r["RatingValue"],
            "rating_date": (r["RatingDate"] or "")[:10],
            "hygiene_score": r["scores"]["Hygiene"],
            "structural_score": r["scores"]["Structural"],
            "management_score": r["scores"]["ConfidenceInManagement"],
            "latitude": r["geocode"]["latitude"],
            "longitude": r["geocode"]["longitude"],
        }
        for r in raw
    )


def main() -> None:
    frames = []
    for name, authority_id in BOROUGHS.items():
        df = flatten(fetch_borough(authority_id))
        print(f"{name:22s} {len(df):>6,} places")
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)
    out.to_csv(OUT, index=False)
    print(f"Saved {len(out):,} rows to {OUT}")


if __name__ == "__main__":
    main()
