# Lake Winnebago from Space: review packet

This is the brief from the packet given to the outside reviewer. Folder names below (`1_context/` and so on) refer to that packet; in this repository the same files are in `projects/lake-winnebago-blooms/` and its `data/` and `media/` folders, and the checks script is beside this file.

Prepared December 1, 2026 for an outside review. James Krauska took this project's card off his portfolio homepage because he is not satisfied the math adds up. He wants the analysis checked before it goes back up. Please look for what is wrong or overstated. Nothing here needs defending.

The page under review is still online, unlinked: https://krauskagis.com/lake-winnebago.html
A PDF of it as published is in `1_context/page_as_published.pdf`, and its text is in `1_context/page_text.txt`.

## The claim being tested

James's grandmother said of the family's cottage shore at Pipe, on the east side of Lake Winnebago, Wisconsin: "The west wind blows the blue-green algae from the other side of the lake."

The page's version of that claim, as published:

> After a west wind, the east shore had more chlorophyll than the west on 80% of days, against 60% of all days.

## Who did what

- **James:** set up Earth Engine, ran every Earth Engine script and export, wrote the opening story, supplied the family photos and dates, found the public bloom reports and the USGS boat data, and raised the questions that led to the bias check and the color-scale change.
- **Claude (Anthropic's assistant):** wrote the Earth Engine scripts (adapted from an MIT-licensed monitor by Parisa Abbasalizadehrezaei), the Python that builds the page, the statistics, and most of the page text.

So the analysis design and code are mostly machine-written and have had one human reader. That is a reason to check them hard.

## Method in brief

1. **Images.** Sentinel-2 surface reflectance (`COPERNICUS/S2_SR_HARMONIZED`), June to September, 2017 to 2026. Tiles from the same day are mosaicked.
2. **Cloud and water masks.** Cloud Score+ `cs_cdf` of 0.65 or more, scene class not snow/ice, and JRC Global Surface Water occurrence of 80% or more.
3. **Chlorophyll-a estimate.** NDCI = (B5 − B4) / (B5 + B4), then the Mishra and Mishra (2012) polynomial: 14.039 + 86.115·NDCI + 194.325·NDCI², floored at 0, in mg/m³. The coefficients were not fitted to this lake.
4. **Two shore strips.** The outer 2 km of the lake between latitudes 43.80 and 44.15, split at longitude −88.415 into an east strip and a west strip. Each day's value is the median of the clear pixels in the strip, at 60 m.
5. **Wind.** ERA5-Land daily mean 10 m wind, averaged over the lake plus a 10 km ring of shore, then averaged over the image day and the two days before. `wind_u` above zero blows toward the east shore.
6. **Clear days.** Days with at least half the lake clear and a value in both strips: 250 of 466 image days.
7. **Test.** East minus west, compared across wind directions (eight 45-degree sectors) and against the east-west wind component.

Settings are in the `CONFIG` block at the top of `2_code/earth_engine/winnebago_blooms.js`. Part A of that script produced `3_data/winnebago_daily.csv`, which every wind number comes from.

## Results as published

| | Days | East strip higher | Median east minus west (mg/m³) |
|---|---|---|---|
| Wind from the west (sector) | 50 | 80% | +7.9 |
| Wind from the northeast (sector) | 36 | 25% | −4.1 |
| East-west wind from the west side, 1 m/s or more | 92 | 78% | +6.0 |
| Almost no east-west wind, under 0.5 m/s | 55 | 65% | +2.5 |
| East-west wind from the east side, 1 m/s or more | 48 | 25% | −3.1 |
| All clear days | 250 | 60% | +1.5 |

- Spearman correlation between `wind_u` and east minus west: 0.44. Linear r²: 0.11.
- Against Wisconsin DNR lab chlorophyll-a at three mid-lake stations (29 dates with a clear image within two days): Spearman 0.75; the satellite lake median runs at roughly 70 to 80% of the sample mean.
- Against USGS boat phycocyanin (7,315 cells of 60 m on eight dates): Spearman 0.63 pooled, 0.67 on the one same-day pair, 0.30 with turbidity held constant.

## Checks run for this review (December 1, not on the page)

`5_checks/reproduce_numbers.py` rebuilds the table above from the CSV and then stresses it. A saved run is in `reproduce_numbers_output.txt`. It needs only Python's standard library.

What those checks found:

- **Every summer points the same way.** Spearman is positive in each of the ten years (0.28 to 0.63), and dropping any one year leaves it between 0.42 and 0.47.
- **The effect grows with wind speed.** East higher on 17% of days with a strong east-side wind, rising step by step to 80% with a strong west-side wind.
- **It survives a stricter cloud rule.** Requiring 95% of the lake clear leaves 151 days and the same percentages.
- **It is not the bloom's size.** Using the ratio of the strips in place of the difference gives 0.45.
- **Neighbouring days are not independent.** The gap on one clear day correlates 0.33 with the next. Keeping only days six or more apart leaves 124 days, Spearman 0.38, and 74% against 29%.
- **Shuffling the wind within each year and month** never reached the observed correlation in 5,000 tries.
- **June is weaker.** Spearman 0.29 in June against 0.46 to 0.52 in July to September, and the east strip is higher on only 50% of June days.

So the statistical association looks sturdy. The open questions are about what is being measured and what the association means.

## Where we think it is weakest

Please test these first.

1. **Is the satellite seeing algae or something else that also follows the wind?** NDCI over turbid, shallow water also responds to suspended sediment. Waves on the downwind shore stir up the bottom. The boat data shows the satellite estimate correlates 0.66 with turbidity, and only 0.30 with phycocyanin once turbidity is held constant. The published claim may partly be "the downwind shore is murkier".
2. **Surface reflectance over water.** The Sentinel-2 L2A product (Sen2Cor) is a land correction. No water-specific atmospheric correction or sun-glint correction was applied. Glint and haze vary across the swath, and the two strips sit 15 to 20 km apart east to west.
3. **Land adjacency in the strips.** The strips are the outer 2 km of the lake. Pixels near shore pick up light scattered from land, and the red-edge band (B5) is 20 m resampled. The two shores differ: the east has the Niagara Escarpment and farm fields, the west has Oshkosh and marsh. That could produce a standing east-west offset, and might explain why the east is higher on 65% of near-calm days.
4. **Wind product.** ERA5-Land is a 9 km land reanalysis; the lake is averaged with a ring of shore. A three-day mean of vector wind cancels shifting winds and includes the hours after the late-morning overpass on the image day. No station wind (Oshkosh or Fond du Lac airports) was compared.
5. **Wind and weather travel together.** In Wisconsin a west or northwest wind often follows a cold front with dry, clear air, and an east wind often comes with haze and moisture. Atmosphere and lighting may differ by wind direction in ways that change the index.
6. **Total chlorophyll is not the surface mat.** The grandmother's claim is about floating blue-green scum. The Floating Algae Index showed no relationship with boat phycocyanin (−0.17). Nothing here detects mats.
7. **The algorithm was never calibrated here.** The Mishra and Mishra coefficients come from other waters. The DNR comparison uses three mid-lake stations, none near either shore, against a lake-wide median within two days.
8. **Clear days are not a random sample of days.** 250 of 466 image days passed, and clouds follow weather systems that also set the wind.
9. **Choices made after seeing the data.** Strip width (2 km), split longitude, latitude limits, the three-day wind window and the eight sectors were set once and not varied. The "80%" headline is the best of eight sectors.
10. **Possible code errors.** Sign conventions for wind (`wind_u` positive means blowing toward the east; "from" direction computed with `atan2(-u, -v)`), the `clear_frac` value exceeding 1.0 on 90 days, and 27 days with a lake median but a missing strip.

## Questions for the reviewer

1. Is the published sentence supported by the data as stated, or should it be weaker? What wording would you accept?
2. Is "chlorophyll" the right word for what NDCI measures on this lake, given the turbidity result?
3. Which of the ten weaknesses above would change the conclusion, and which are only caveats?
4. What single added analysis would most raise or lower your confidence? Candidates we thought of: station wind in place of ERA5-Land; a water-specific atmospheric correction; strips moved 500 m off shore; a turbidity proxy as a control; varying the wind window from one to five days.
5. Are there errors in the Earth Engine scripts or in the Python statistics?
6. Is anything on the page stated with more confidence than the evidence allows?

## What is in this folder

| Folder | Contents |
|---|---|
| `1_context/` | The page as published (PDF and text), the opening story, `FINDINGS.md` (every result with its numbers), `LAB_GUIDE.md` (the plan James followed), the roadmap entry, and the data-flow diagram source |
| `2_code/earth_engine/` | `winnebago_blooms.js` (daily statistics, filmstrips, Landsat), `winnebago_boat_match.js` (boat-to-satellite matchup), `monitor_config_winnebago.js` (settings for the monthly monitor) |
| `2_code/python/` | `build_page.py` (all page statistics and charts; the wind statistics are near the top), `build_map.py`, `build_card.py` |
| `3_data/` | `winnebago_daily.csv` (the wind test), monthly medians, DNR samples, USGS boat data and its dictionary, the boat-to-satellite matchup, the lake outline. `README.md` lists sources |
| `4_figures/` | Filmstrips for 2019 and 2026, frame sheets, the Landsat sheet, the cloud check for boat dates, screenshots of two page sections, and the homepage card animation |
| `5_checks/` | `reproduce_numbers.py` and a saved run |

## Not included

- The monthly monitor script itself. It is third-party: github.com/RisaRezaei/gee-lake-chlorophyll (`lake_chlorophyll.js`). Only the settings block used with it is here.
- The 2025 seasonal GeoTIFF (8 MB) and the raw USGS continuous file (40 MB). Source for the latter: https://doi.org/10.5066/P1XHRFKZ
- Family photos, apart from the blurred versions that appear in the page PDF.
- The Earth Engine exports cannot be rerun without an Earth Engine account. Everything downstream of the CSV files can.

## Things James has already corrected

- The remembered wind was first given as northwest, then corrected to west.
- An early draft said the bloom "moves with the wind". The data shows where chlorophyll sits on separate days, not motion, and the page now says so.
- The 60% baseline (bias check) was added on November 24 after James asked for it.
- Two bloom reports supplied by another AI tool, with no sources (August 11, 2025 at Menasha; early July 2026 at South Asylum Bay), were kept off the page.

## Sending critiques back

Any format works. Most useful: the file and line or the page sentence, what is wrong, and how sure you are. Full repository: https://github.com/krauskajames/krauskajames.github.io (project files under `projects/lake-winnebago-blooms/`).
