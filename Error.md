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
