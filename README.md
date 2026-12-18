# How clean are the food places around campus?

Every restaurant, takeaway and food shop in England gets a hygiene rating from 0 to 5 after a council inspection. This project looks at about 10,600 rated food businesses in five East London boroughs to see where the low ratings are, what kinds of places get them, and what usually goes wrong. It also includes a small app for looking up ratings near a place.

![Every rated food business in five East London boroughs](charts/map.png)

## Questions

1. Which boroughs have the most low ratings (0, 1 or 2)?
2. Which kinds of places score worst?
3. What goes wrong when a place gets a low rating?
4. How does the area around the UEL Docklands campus compare?

## Data

- Food Standards Agency ratings API, downloaded on 18 December 2026 ([`data/establishments.csv`](data/establishments.csv)).
- Boroughs: Newham, Tower Hamlets, Hackney, Waltham Forest, Barking and Dagenham.
- 11,678 businesses in total. 10,588 have a 0 to 5 rating; the rest are exempt or waiting for their first inspection.
- Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## Findings

**About 1 in 10 rated places has a low rating, but it varies a lot by borough.**

| Borough | Places | Rated 5 | Rated 0 to 2 |
|---|---|---|---|
| Newham | 2,469 | 49% | 14% |
| Waltham Forest | 1,874 | 50% | 13% |
| Barking and Dagenham | 1,268 | 56% | 8% |
| Hackney | 2,088 | 71% | 6% |
| Tower Hamlets | 2,889 | 71% | 6% |

**Small shops and takeaways score worst.** 17% of small shops (newsagents, grocers, off-licences) and 11% of takeaways have a low rating, compared with under 2% of supermarkets, schools and care homes.

![Share with a low rating by type of business](charts/business_types.png)

**Low ratings are mostly about management and the building.** Inspectors score three areas. Among low-rated places, 96% had a serious problem with management and record-keeping, 92% with the building and its cleanliness, and 74% with how food was handled.

**Recent inspections show more low ratings, and that is expected.** Councils go back to low-rated places sooner, so an old inspection usually means the place did well last time.

**The area around the Docklands campus does better than Newham as a whole.** 71% of the 62 rated places within 1 km are rated 5, against 49% across Newham. Part of the reason is the mix: many nearby places are schools, nurseries and care homes, and few are takeaways.

The full analysis is in [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb).

## The app

`app.py` is a Streamlit app. Pick a place (for example UEL Docklands campus or Stratford station) and a distance, and it shows every rated food business nearby on a map and in a table. You can filter by type of place, show only low ratings, or search by name.

```
streamlit run app.py
```

## How to run

```
pip install -r requirements.txt
python src/download.py          # optional: fetch the latest ratings
jupyter notebook notebooks/analysis.ipynb
streamlit run app.py
pytest
```

## Project layout

```
data/establishments.csv    ratings for the five boroughs
src/download.py            downloads the data from the FSA API
src/hygiene.py             cleaning, borough and type summaries, distance search
src/charts.py              the charts
app.py                     the lookup app
notebooks/analysis.ipynb   the analysis, step by step
tests/                     checks for the cleaning and calculations
charts/                    saved charts
```

## Limits

- A rating shows the state of a place on the day of its inspection. It may have changed since.
- About 15% of places have no location, so they are missing from the map and the distance search.
- Distances are straight lines, not walking routes.
