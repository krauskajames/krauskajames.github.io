# Outside Review Response: Lake Winnebago from Space

**Reviewed:** December 1, 2026  
**Scope:** `00_START_HERE.md`, `1_context/`, `2_code/earth_engine/winnebago_blooms.js`, `2_code/earth_engine/winnebago_boat_match.js`, `2_code/python/build_page.py`, `2_code/python/build_map.py`, `3_data/winnebago_daily.csv`, `3_data/dnr_lake_winnebago_samples_2017_2026.csv`, `3_data/winnebago_boat_match.csv`, `3_data/usgs_flame_winnebago_discrete_samples.csv`, and `5_checks/reproduce_numbers.py`.

---

## Overall Verdict

The statistical association between east–west wind (`wind_u`) and east-minus-west NDCI in `winnebago_daily.csv` is **real and robust** to year-by-year checks, stricter cloud cuts (`clear_frac >= 0.95`), log-ratio scaling (`log(east/west)`), autocorrelation thinning (`>= 6` or `>= 7` days apart), and within-month permutation testing. Rotating the wind vector peaks for wind from **240°–255° (WSW)** (`ρ = 0.465`), roughly perpendicular to Lake Winnebago's ~16°-tilted shoreline.

However, **four substantive interpretation/validation errors and several pipeline bugs** need to be fixed before the project goes back on the portfolio homepage. Several of these are **not** currently listed in `00_START_HERE.md`, and in two places the published prose asserts the opposite of what the CSVs show.

---

## Answers to the 6 Questions in `00_START_HERE.md`

### Q1. Is the published sentence supported as stated, or should it be weaker?

**It should be reframed.**

Published lede (`build_page.py:442`):
> *"After a west wind, the east shore had more chlorophyll than the west on 80% of days, against 60% of all days."*

**Problems (high confidence):**
1. **80% is the best of 8 sectors**, and the 8-sector chart (`build_page.py:33-42`) forces **54 near-calm days** (`speed < 2.2 mph` ≈ `1.0 m/s`, which `wind_words()` at `build_page.py:160` labels `"near calm"` in the scatter plot tooltips) into compass sectors based on noisy near-zero vectors. Excluding `speed < 1.0 m/s` changes NW from `45%` to `59%` and NE from `25%` to `12%`.
2. **Comparing 80% against 60% ("all days") double-counts** the 50 west-wind days inside the baseline.
3. **Against the calm baseline (`|u| < 0.5 m/s`: `36/55 = 65.5%`, 95% Wilson CI `52–77%`), the west-wind lift is statistically marginal:**
   - Westerly `u >= 1.0 m/s`: `72/92 = 78.3%` (95% CI `69–85%`), unadjusted two-proportion `z = 1.70` ($p \approx 0.09$).
   - West sector: `40/50 = 80.0%` (95% CI `67–89%`), unadjusted `z = 1.66` ($p \approx 0.10$).
   - Easterly `u <= -1.0 m/s`: `12/48 = 25.0%` (95% CI `15–39%`), unadjusted `z = -4.11` ($p < 0.0001$).
4. **Seasonality:** In **June** (`n = 60`), there is no east-shore baseline (`50.0%`, median east `16.0` vs west `15.7`) and westerly wind `u >= 1` is only `54.2%` (`13/24`). The strong signal is July–September (`81%–93%` on westerly winds).

**Suggested replacement wording:**
> *"Across 250 clear summer days (2017–2026), a satellite chlorophyll/greenness index (NDCI) was already higher along the east shore on 65% of near-calm days. East–west winds shift that split sharply: the east shore was higher on 78% of days after a westerly wind (≥1 m/s), compared with 25% after an easterly wind — mostly because easterly winds reliably flip the east shore's baseline lead."*

---

### Q2. Is "chlorophyll" the right word for what NDCI measures on this lake?

**No — not without calling it an uncalibrated NDCI bloom/chlorophyll index that is strongly confounded by turbidity.**

**Evidence from `3_data/winnebago_boat_match.csv` (`cs >= 0.65`, `n = 7,315` / `6,896` with turbidity) (high confidence):**
* Pooled `ρ(s2_chl, turbidity) = 0.657` is **higher** than `ρ(s2_chl, phycocyanin) = 0.634`.
* The pooled partial correlation (`0.30`) masks a breakdown **within the largest bloom dates**:

| Boat date | S2 date | Days off | `n` (`n_turb`) | med PC (RFU) | med S2 Chl | `ρ(PC, S2)` | `ρ(S2, Turb)` | `partial(PC, S2 \| Turb)` | `ρ(BChl, S2)` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-08-07 | 2023-08-06 | -1 | 1,518 (1,120) | 1.85 | 27.5 | +0.485 | +0.565 | +0.391 | +0.194 |
| 2023-08-08 | 2023-08-06 | -2 | 441 (440) | 1.65 | 30.0 | +0.539 | +0.482 | +0.304 | +0.073 |
| 2024-06-24 | 2024-06-26 | +2 | 938 (936) | 1.04 | 19.6 | +0.570 | +0.494 | +0.328 | +0.161 |
| 2024-06-25 | 2024-06-26 | +1 | 881 (880) | 1.68 | 21.0 | +0.551 | +0.566 | +0.383 | +0.021 |
| **2024-07-29** | **2024-07-31** | **+2** | **1,530 (1,524)** | **4.30** | **38.6** | **+0.248** | **+0.530** | **−0.231** | **−0.408** |
| **2024-08-19** | **2024-08-20** | **+1** | **1,169 (1,164)** | **3.69** | **34.8** | **+0.182** | **+0.182** | **+0.084** | **+0.182** |
| **2025-07-07** | **2025-07-08** | **+1** | **581 (578)** | **1.47** | **26.1** | **+0.272** | **+0.396** | **+0.018** | **−0.405** |
| **2025-07-08** | **2025-07-08** | **0** | **257 (254)** | **4.75** | **33.2** | **+0.672** | **+0.634** | **+0.390** | **+0.527** |

* On the two heaviest bloom dates (`2024-07-29` and `2024-08-19`, together 37% of all matched cells), controlling for turbidity collapses the within-date correlation to **`−0.23`** and **`+0.08`**.
* In `3_data/dnr_lake_winnebago_samples_2017_2026.csv`, on the 13 matched bloom dates where `DNR >= 50 µg/L`, `ρ = 0.37`, `r = 0.22`, and the satellite reads a median **54%** of lab chlorophyll.

---

### Q3. Triage of the 10 Weaknesses in `00_START_HERE.md`

**Could change the scientific conclusion (address before republishing):**
* **#1 (Turbidity / downwind sediment resuspension):** Highest-priority threat. On a shallow (~15.5 ft mean depth) muddy lake, wind across 10 miles of fetch drives waves and bottom sediment resuspension onto the downwind shore. Until a sediment/turbidity band proxy is checked side by side, an unknown share of the downwind NDCI increase is resuspension rather than algae.
* **#2 (Sen2Cor glint/haze over water):** Confirmed as an active confounder in `winnebago_boat_match.csv` (see Extra Finding #3 below: `s2_swir` hits `0.068` on `2024-06-26` and correlates `−0.58` with `s2_chl`).
* **#3 (Shoreline adjacency, strip asymmetry, and Oshkosh inflow):** Confirmed directly in `usgs_flame_winnebago_discrete_samples.csv` — site `LW1` (Fox River mouth at Oshkosh, inside the west strip) has **2–3× higher fDOM (`128–196 QSU`)** and diatom/green-algae assemblages compared to east-shore `LW3` (`61–101 QSU`, pure cyanobacteria). Combined with a 0 m shoreline buffer (`winnebago_blooms.js:84-88`), a 27% larger west strip (`103` vs `81 km²`), and an arbitrary south-shore split at `splitLon = -88.415`, the two strips are not optically symmetric even in calm water.

**Important caveats (state plainly, unlikely to overturn the east-vs-west wind flip):**
* **#4 (ERA5-Land vector mean & post-overpass hours):** `winnebago_blooms.js:139` uses `d0.advance(-2, 'day')` to `d0.advance(1, 'day')`, which includes ~7 hours of UTC day `d0` *after* Sentinel-2's ~16:50 UTC morning overpass. Easy to fix (`d-3` to `d0` exclusive, or hourly ERA5 pre-overpass).
* **#5 (Wind–weather atmospheric covariance):** Directly testable by exporting `B11` (SWIR) per strip alongside NDCI.
* **#6 (Not mats), #7 (Uncalibrated coefficients), #8 (Clear-day selection), #9 (Fixed parameter choices):** Already documented reasonably well; #9 can be answered with a brief sensitivity check.

**#10 (Possible code errors) — verified:**
* **Wind sign & `atan2(-u, -v)` (`build_page.py:33-34`):** **Correct.** `u > 0` blows east (from west, `270°`, sector `6 = W`); `u < 0, v < 0` blows SW (from NE, `45°`, sector `1 = NE`).
* **`clear_frac > 1.0` on 90 days (max `1.002`):** **Benign.** Grid mismatch between JRC EPSG:4326 (`nWater`, `winnebago_blooms.js:90-92`) and Sentinel-2 UTM Zone 16N (`CHL_count`, line 129) at 60 m.
* **27 days with a lake median but a missing strip:** **Benign.** All 27 have `clear_frac < 0.08` (max `0.078`), so none entered the 250-day clear subset. *(However, see Pipeline Bug #5 below regarding missing per-strip clear-fraction checks.)*

---

### Q4. Single highest-value added analysis

**One updated GEE export of `winnebago_blooms.js` (no new data sources needed)** that adds:
1. **An inward shoreline buffer** (e.g., 300–500 m to 2 km) and **excludes the Fox River mouth / south shore** (or compares 0–2 km vs 0.5–2 km), plus **per-strip clear pixel counts**.
2. **Per-strip `B4` (red), `B5` (red-edge), and `B11` (SWIR)** medians alongside NDCI.

This single rerun answers four weaknesses at once:
* Tests whether **glint/haze (`B11`)** varies with wind direction (#2, #5), and lets you test glint-canceling **`B5 − B4`** (which jumped from `ρ = 0.67` to **`0.83`** on the same-day `2025-07-08` boat pass).
* Tests whether a **turbidity/sediment proxy (`B4` or `B4 − B11`)** spikes on the downwind shore as strongly as NDCI (#1).
* Tests whether the **65% calm-day east bias** comes from shoreline adjacency / Oshkosh river dilution (#3).
* Paired with a **calm-day spatial composite map** (`speed < 1 m/s`), it also tells you whether the calm east-shore lead hugs east-shore creek mouths (watershed runoff) or reflects Fox River flushing on the west shore.

---

### Q5 & Q6. Concrete Bugs and Overstatements Found (Not Listed in `00_START_HERE.md`)

#### 1. Backwards claim in the Bias Check (`build_page.py:532`) — *High confidence*
* **Page text:** *"The wind moves the result both ways from that starting point, but not evenly. A west wind widens the east shore's lead more than an east wind reverses it."*
* **What the data actually shows (`reproduce_numbers_output.txt:19-21`):**
  * Calm (`|u| < 0.5`, `n = 55`): `65.5%`, median `+2.5`, mean `+7.2`
  * West (`u >= 1.0`, `n = 92`): `78.3%` (**`+12.8 pts`**), median `+6.0` (**`+3.5`**), mean `+11.6` (**`+4.4`**)
  * East (`u <= -1.0`, `n = 48`): `25.0%` (**`−40.5 pts`**), median `−3.1` (**`−5.6`**), mean `−4.5` (**`−11.7`**)
* The prose compared `+6.0` vs `−3.1` against **zero** instead of against the `+2.5` calm starting point. In reality, **an east wind reverses the east shore's lead 2–3× more than a west wind widens it**.
* The Bias Check table (`build_page.py:522-530`) also omits **55 days** with `0.5 <= |u| < 1.0`:
  * `0.5 <= u < 1.0` (`n = 32`): `59.4%` east higher, median `+1.3` (*lower* than calm!).
  * `-1.0 < u <= -0.5` (`n = 23`): `52.2%` east higher, median `+0.2`.
* In `reproduce_numbers_output.txt:74-75`, the dose-response **plateaus** above `u = +1 m/s` (`+1..+2`: `77%`, `+6.1`; `+2..+9`: `80%`, `+5.9`), consistent with strong winds mixing buoyant algae downward.

#### 2. Simpson's paradox on the boat chlorophyll claim (`build_page.py:667`) — *High confidence*
* **Page text:** *"The satellite estimate follows the boat's blue-green pigment, and it does not follow the boat's own chlorophyll channel (rank correlation −0.19). Blue-green algae give off little of the fluorescence that channel reads. So on this lake in summer, the chlorophyll number from space is mostly a measure of blue-green algae."*
* **What `winnebago_boat_match.csv` actually shows:**
  * Within individual dates, `ρ(chlorophyll_rfu, s2_chl)` is **positive on 6 of 8 dates** (`+0.19, +0.07, +0.16, +0.02, +0.18`) and **`+0.53` on the only same-day date (`2025-07-08`)**.
  * The pooled `−0.19` is Simpson's paradox caused by `med(chlorophyll_rfu)` shifting sharply downward across years (`3.87` in 2023 → `2.89` in 2024 → `1.18` in 2025, as diatoms/greens give way to cyanobacteria and/or sensor baseline shifts) while `s2_chl` moves in the opposite direction.
* Remove or rewrite this claim; the `−0.19` pooled correlation does not prove what the sentence says.

#### 3. SWIR glint/haze inflation and 5-scene pseudoreplication in the boat matchup (`winnebago_boat_match.js:28-37`, `build_page.py:659-668`) — *High confidence*
* **"8 dates" uses only 5 unique Sentinel-2 scenes:** `2023-08-06`, `2024-06-26`, and `2025-07-08` are each reused for two consecutive boat dates, and 7 of 8 dates are 1–2 days offset from the satellite overpass.
* **Severe unremoved glint/haze across scenes:** Median `s2_swir` (`B11`, 1610 nm, ~0 over pure water) is **`0.068`** on `2024-06-26` (low-algae June boat runs) vs **`0.005`** on `2024-07-31` and **`0.014`** on `2024-08-20` (high-algae summer runs).
* Because additive glint/haze inflates the NDCI denominator (`B5 + B4 + 2Δ`) and suppresses NDCI, `s2_swir` correlates **`−0.578` with `s2_chl`** and **`−0.592` with boat phycocyanin** across the pooled dataset.
* Holding `s2_swir` constant drops pooled `ρ(PC, s2_chl)` from `0.632` to **`0.441`**.
* Conversely, a simple band difference `B5 − B4` (which cancels flat additive glint) outperforms NDCI on 6 of 8 dates and jumps from **`0.672` to `0.833`** on the one same-day pair (`2025-07-08`).

#### 4. DNR lab sample QA/QC bugs (`build_page.py:78-90`) — *High confidence*
* **`N_DNR = len(dnr)` (`build_page.py:79`) counts 120 rows, including 4 empty values** (`STORET-747696027` flagged *"Analyzed past the 28 days holding time"*, plus `STORET-912808000`, `STORET-951587496`, `STORET-1041783979`). Actual numeric results: **116**.
* **20 station-dates have 2–3 replicate rows**, and `build_page.py:82,90` averages all rows flatly rather than averaging within each station first — giving duplicated stations 2–3× weight.
* **3 rows are 0.28–0.57 µg/L** on dates when those exact stations read `18–58 µg/L` (`713244` on `2019-09-16`: `0.566` vs `18.4, 19.3`; `713245` on `2019-09-16`: `0.307` vs `58.4, 58.4`; `713243` on `2020-09-14`: `0.282` vs `21.4`) — almost certainly unflagged field blanks averaged straight into the daily mean.
* Cleaning these (dropping empty rows and `< 2 µg/L` blanks, averaging per station first) slightly improves the DNR matchup (`ρ = 0.75 → 0.77`, `r = 0.63 → 0.64`, median sat/DNR ratio `0.76`).
* Also note: only **3 of 29** matched DNR dates are same-day (`Lag = 0`), and DNR station `713243` (`44.183°N`) sits outside the shore-strip latitude band (`43.80–44.15°N`).

#### 5. Minor pipeline & mask gaps (`winnebago_blooms.js:111, 129-148`) — *Medium-high confidence*
* **No per-strip clear-fraction check:** `clear_frac >= 0.5` is checked lake-wide, not per strip. A day at `clear_frac = 0.55` can have one strip heavily clouded or dominated by cloud-edge pixels.
* **Incomplete SCL mask (`winnebago_blooms.js:111`):** `SCL.neq(11)` only masks snow/ice; it does not mask SCL cloud shadow (`3`), land/vegetation (`4, 5`), or cirrus (`10`). This likely explains unflagged early-summer outliers in `winnebago_daily.csv` such as `2017-06-15` (lake median `39.0`, p90 `77.0` while shores are `14.9` and `22.5`) and `2026-06-23` (west `78.5`, east `24.8` in June).
