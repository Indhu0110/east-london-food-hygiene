"""Find food hygiene ratings near a place in East London.

    streamlit run app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from hygiene import LANDMARKS, RATING_LABELS, load, near  # noqa: E402

st.set_page_config(page_title="Food hygiene near me", layout="wide")


@st.cache_data
def get_data():
    return load()


df = get_data()

st.title("Food hygiene ratings near you")
st.write(
    "Ratings from the Food Standards Agency for five East London boroughs. "
    "5 is very good, 0 means urgent improvement is needed."
)

with st.sidebar:
    place = st.selectbox("Near", list(LANDMARKS))
    radius = st.slider("Distance (km)", 0.25, 3.0, 1.0, 0.25)
    types = st.multiselect("Type of place", sorted(df["type"].unique()))
    only_low = st.checkbox("Only show ratings of 0 to 2")
    search = st.text_input("Search by name")

results = near(df, place, radius)
if types:
    results = results[results["type"].isin(types)]
if only_low:
    results = results[results["low_rating"]]
if search:
    results = results[results["name"].str.contains(search, case=False, na=False)]

c1, c2, c3 = st.columns(3)
c1.metric("Places found", f"{len(results):,}")
c2.metric("Rated 5", f"{(results['rating'] == 5).mean() * 100:.0f}%" if len(results) else "-")
c3.metric("Rated 0 to 2", f"{results['low_rating'].sum():,}")

if results.empty:
    st.info("No places match. Try a bigger distance or fewer filters.")
    st.stop()

colours = {5: "#3c7a5a", 4: "#7fa86b", 3: "#d6a73a", 2: "#d0812f", 1: "#b8432f", 0: "#7a1f14"}
st.map(results.assign(colour=results["rating"].map(colours)), latitude="latitude", longitude="longitude",
       color="colour", size=25)

table = results.assign(
    rating=results["rating"].map(RATING_LABELS),
    inspected=results["rating_date"].dt.strftime("%d %b %Y"),
)[["name", "type", "address", "postcode", "rating", "inspected", "distance_km"]]
st.dataframe(table, hide_index=True, width="stretch")
st.caption("Source: Food Standards Agency food hygiene rating data, Open Government Licence v3.0.")
