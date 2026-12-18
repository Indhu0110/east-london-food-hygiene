import pandas as pd
import pytest

from download import flatten
from hygiene import by_group, distance_km, load, near, problem_areas

ROWS = [
    # name, type, borough, rating, date, hyg, struct, mgmt, lat, lon
    ("Campus Cafe", "Restaurant/Cafe/Canteen", "Newham", "5", "2026-06-01", 0, 5, 0, 51.5077, 0.0647),
    ("Corner Shop", "Retailers - other", "Newham", "1", "2026-11-01", 10, 15, 20, 51.5100, 0.0650),
    ("Far Takeaway", "Takeaway/sandwich shop", "Hackney", "2", "2025-12-18", 10, 10, 10, 51.5450, -0.0550),
    ("New Place", "Takeaway/sandwich shop", "Hackney", "AwaitingInspection", "", None, None, None, None, None),
    ("School", "School/college/university", "Hackney", "4", "2022-12-18", 5, 5, 5, None, None),
]


@pytest.fixture
def csv_path(tmp_path):
    cols = ["name", "business_type", "borough", "rating", "rating_date", "hygiene_score",
            "structural_score", "management_score", "latitude", "longitude"]
    path = tmp_path / "establishments.csv"
    pd.DataFrame(ROWS, columns=cols).to_csv(path, index=False)
    return path


def test_load_keeps_only_rated_places(csv_path):
    df = load(csv_path, today="2026-12-18")
    assert len(df) == 4
    assert df["rating"].dtype.kind == "i"
    assert df.loc[df["name"] == "Far Takeaway", "years_since_inspection"].item() == 1.0
    assert df.loc[df["name"] == "Corner Shop", "type"].item() == "Shop (other)"


def test_by_group(csv_path):
    t = by_group(load(csv_path, today="2026-12-18"), "borough")
    assert t.loc["Newham", "places"] == 2
    assert t.loc["Newham", "pct_rated_5"] == 50.0
    assert t.loc["Hackney", "pct_rated_0_to_2"] == 50.0


def test_problem_areas(csv_path):
    t = problem_areas(load(csv_path, today="2026-12-18"))
    assert t.loc["Management and records", "Rated 0 to 2"] == 100.0
    assert t.loc["Food handling and hygiene", "Rated 5"] == 0.0


def test_distance_km_known_value():
    # Stratford station to Canning Town station is about 3.2 km in a straight line.
    assert distance_km(51.5416, -0.0033, 51.5136, 0.0083) == pytest.approx(3.2, abs=0.2)


def test_near_sorts_by_distance_and_skips_missing_locations(csv_path):
    out = near(load(csv_path, today="2026-12-18"), "UEL Docklands campus", radius_km=1)
    assert out["name"].tolist() == ["Campus Cafe", "Corner Shop"]


def test_flatten_api_record():
    record = {
        "FHRSID": 1, "BusinessName": "Test", "BusinessType": "Takeaway/sandwich shop",
        "AddressLine1": "1 High St", "AddressLine2": "", "PostCode": "E16 2RD ",
        "LocalAuthorityName": "Newham", "RatingValue": "5", "RatingDate": "2026-01-02T00:00:00",
        "scores": {"Hygiene": 0, "Structural": 5, "ConfidenceInManagement": 0},
        "geocode": {"latitude": "51.5", "longitude": "0.06"},
    }
    row = flatten([record]).iloc[0]
    assert row["address"] == "1 High St"
    assert row["postcode"] == "E16 2RD"
    assert row["rating_date"] == "2026-01-02"
