# Known errors

Small differences we know of and have chosen not to fix yet. They are fixed
when measured data from a working network replaces calculated data. Add to this
list freely; remove a line when it is fixed.

Started 2026-12-01.

## Mode Shift picture (`images/ShareOfTrips_shift.svg`)

| # | What the picture says | What the source or calculation gives | Size |
|---|---|---|---|
| 1 | JPods 78 Wh a passenger-mile | 76 (47 Wh a passenger-km x 1.609) | 2 Wh |
| 2 | Bike 15 Wh a passenger-mile | 16 (10 Wh a passenger-km x 1.609) | 1 Wh |
| 3 | JPods CO2 0.0206, Bike 0.0040 kg | 0.0200 and 0.0042, following 1 and 2 | small |
| 4 | 13x car energy / JPods energy | 13.6, so 14x, following 1 | small |
| 5 | About 60% shift | Sweden and Denmark are 52 to 53% below the US (2024) and 67% below their own 1973 use | rounded on purpose |
| 6 | US cars 91% | The source bar for North America reads 92 / 5 / 4, which adds to 101 | 1 point |
| 7 | 1.2% of land in US cities | The source measures the 35 largest US metropolitan areas | wording |
| 8 | Smallest words are under 14 px when shown in the 880 px column | The standard is 14 px at shown size | footnotes and side labels small; sharp since the change to SVG |
| 9 | Words cut off behind the "City-scale mesh" label | | appearance |

## To settle with measured data

- JPods cost of $0.03 a passenger-mile and energy of 47 Wh a passenger-km are projected, not measured.
- The projected mode shares (cars under 30%, transit and podcars over 35%, proximity over 35%) are a projection.
- The oil-per-person series counts all oil, heating and industry included. The share from transport is not separated.
- Source of the US trip-distance shares is to be confirmed.
- Transit cost figures come from one agency (MBTA).

## Elsewhere on the site

- The home page shows trips by distance twice: in the Mode Shift picture and under Top-Down vs. Bottom-Up.
- Land Use and Capacity: open figures are listed under "To check" on that page (`country/projects/land-use.md`).

## Land Use picture (`country/projects/images/land-use-capacity.svg`)

Corrected in the SVG on 2026-12-01: motorcycles 30 m² (was 15), JPods 0.7 m²
(was 0.9), "One guideway" (was "Dual guideway"), bars grey (were red; red and
blue are kept for inbound and outbound). The working copies were replaced
with the corrected SVG the same day.

| # | What the picture says | What the page calculates | Size |
|---|---|---|---|
| 1 | Table words are under 14 px when shown in the page column | The standard is 14 px at shown size | hard to read; the page's own table below carries the same figures |

## Environment page pictures (`country/projects/images/`), added 2026-12-07

| # | Picture | What it says | What the calculation gives | Size |
|---|---|---|---|---|
| 1 | `jpods-solar-energy-flow.jpg` | Useful passenger 13.34%, vehicle mass 23.37% of captured energy | Split by mass (200 lb of 751 lb, 26.6%), transport's 37.5% gives about 10.0% and 27.5%. The picture's own box below uses the mass split (20.8 and 57.2 Wh a mile) | the two parts of one picture disagree |
| 2 | `jpods-solar-energy-flow.jpg` | Energy self-reliance ratio 2.40x | 2.40 is energy after delivery losses (5.86 MWh) over demand (2.44); captured over demand is 2.67 | which ratio is meant should be stated |
| 3 | `energy-flow-car-bus-rail.svg` | Useful energy 3% of primary energy | A gasoline car's payload share is 4.76% (PER picture): 15% x 4.76% = 0.7%. 3% fits a bus or rail payload share near 20% | "Illustrative" on the picture; one figure for three modes |
| 4 | `energy-flow-car-bus-rail.svg` | Refining: crude oil into diesel fuel | The picture shows a car, which uses gasoline | wording |
| 5 | Page text | Cars 1,381 Wh a mile | That is a vehicle-mile (24.4 mpg). The PER picture gives 1,032 Wh a passenger-mile. Both are right; the page names which | wording |
| 6 | `energy-to-move-a-person.jpg` | JPods: 1-2% losses, 73.37% vehicle, 26.63% person, adding to over 100% | 73.37 and 26.63 are shares of wheel energy. After 1-2% losses they are about 72.3% and 26.2% of the original energy, as the car and EV panels already do. Bicycle the same (16.67 / 83.33) | under 1.5 points |
| 7 | `energy-to-move-a-person.jpg` | 900 px wide; the "% of wheel energy" notes and footnotes are under 14 px when shown | The standard is 1760 px and 14 px at shown size | hard to read; no larger copy found |
