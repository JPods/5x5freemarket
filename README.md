# 5x5FreeMarket.com

The site for the 5x5 Free Market Standard. Hosted on Hostinger. A push to this
repository does not update the live site; the files are uploaded by hand.

## Layout

| Path | What it is | How it is made |
|---|---|---|
| `index.html` | Home page: The Law, Mode Shift Outcome, Why It Works, The Numbers, city examples | Written by hand |
| `images/` | Pictures for the home page | |
| `country/` | Country Package | `python3 build_site.py` in `country/`, from `site.json`, `data-sources.json`, `projects/country-package.json` and the Markdown notes in `projects/` |
| `city/` | City Package | Built from the Country Package plus `city/city.json`. See below |
| `sources/known.json` | The sources database. For each place (`ng`, `ng/lagos`, `us/ok/tulsa`) and each question, every figure found, newest first, with its year and source. Best guess reads it first. | `python3 sources/fetch_world.py` fills every country from the World Bank. `python3 sources/harvest.py <saved forms>` adds returned forms. The build writes `known.js` into `country/` and `city/` |

Edit the Markdown and JSON sources, not the generated HTML pages. A build writes
every generated page again.

### Building the City Package

In `city/`:

1. `python3 build_site.py`
2. `python3 make_workbooks.py` (needs openpyxl)
3. Make the project pictures from `projects/city-package.json`
4. `python3 build_site.py` again

The city build stops if a passage named in `city.json` is no longer in the
Country text. Correct the passage in `city.json` and build again.

## Known errors

Small differences we know of and have not yet fixed are listed in `Error.md`.
They are fixed when measured data replaces calculated data.

## Pictures

The home page column is 880 px wide. A picture is shrunk to fit, so its words
shrink with it. Design every picture for that shown width: no words smaller
than 14 px at shown size. A picture that carries more detail than that links to
its full-size copy.

| Kind of picture | Format |
|---|---|
| Charts, diagrams, and pictures that mix charts with photographs | SVG. Photographs are embedded as JPEG. Keep the file under about 1 MB |
| Photographs alone | JPEG, 1760 px wide (twice the column), 90% quality |
| A copy for email, slides and social posts, which do not take SVG | JPEG, 1760 px wide, 90% quality |

In an SVG, use fonts every machine has (Arial, Helvetica) or export the text as
curves. Never export at 100% quality: the file doubles and nothing is gained.

## Mode Shift Outcome: the basis of the picture

`images/ShareOfTrips_shift.svg`. The picture is kept simple; the basis is
recorded here.

### The 60% shift

The foundation is what Sweden and Denmark did after the 1973 Oil Embargo. In
1973 the United States, Sweden and Denmark each used about 43 MWh of oil a
person a year. Sweden and Denmark changed road policy toward streets safe for
walking and bicycles. The United States did not.

Oil used by each person in a year, MWh (Our World in Data, from the Energy
Institute Statistical Review of World Energy, read 2026-12-01):

| Year | United States | Sweden | Denmark |
|---|---|---|---|
| 1973 | 44.9 | 41.4 | 41.5 |
| 1990 | 36.8 | 22.2 | 21.0 |
| 2015 | 30.3 | 15.5 | 15.9 |
| 2023 | 29.0 | 12.6 | 13.6 |
| 2024 | 29.0 | 13.5 | 13.9 |

- Against their own 1973 use: Sweden is down 67%, Denmark 67%, the United States 35% (2024).
- Against the United States in the same year: Sweden is 53% lower, Denmark 52% lower (2024); 57% and 53% in 2023.

The picture rounds this to "about 60%": a figure people can hold in their
head. Not counted in any of these figures: about $8 trillion spent on oil wars.

To check: this series counts all oil, heating and industry included, not
transport alone. Part of the fall in Sweden and Denmark between 1979 and 1990
came from replacing oil for heating. The share that came from transport is not
yet separated here.

Pedestrian and cyclist deaths for each km walked or cycled are about 4 times
higher in the United States than in Denmark, the Netherlands and Germany
(Buehler and Pucher, as reproduced by Streetsblog, 2020).

### Mode shares

United States today, 91% cars, 5% public transport, 4% walking and bicycles;
Central America and Western Europe bars: The ABC of Mobility, Environment
International, 2024. The projected shares (cars under 30%, transit and podcars
over 35%, proximity over 35%) are a projection, not a measurement.

### Trip distances

Share of US trips by distance, 2021: 28% under 1 mile, 24% from 1 to 3 miles,
12% from 3 to 5 miles. Source to confirm: US Department of Energy, from the
Bureau of Transportation Statistics.

### Cost for each passenger-mile

All figures are the cost to the user. A person using a car pays the amortized
capital cost of the car, so the car figure includes it. A person using transit
carries no capital obligation. A JPods network must repay its own capital, but
that is the network's cost, not the user's; it is answered separately.

- Bus, light rail, commuter rail: operating expense for each passenger-mile, 2025 USDOT/FTA agency profile for MBTA.
- Car: $0.52, AAA.
- JPods: $0.03, projected operating cost.
- Cars and JPods are counted at 1.57 people in each vehicle (Oak Ridge National Laboratory, Transportation Energy Data Book).

### Energy for each passenger-mile

From US Department of Energy data. The Country Package gives the same figures
for each passenger-km: bicycles 10, JPods 47, motorcycles 339, commuter rail
548, cars 641, buses 774, taxis 2,613 Wh. Multiply by 1.609 for a
passenger-mile.

CO2 is gasoline-equivalent: Wh x 8.887 kg / 33,700 Wh. It is a common measure
of the energy, not the actual emissions.

### Walkable land

1.2% of the land in the 35 largest US metropolitan areas is walkable urban
land, and it produces nearly 20% of US GDP (Foot Traffic Ahead, as reported by
the World Economic Forum, 2023).
