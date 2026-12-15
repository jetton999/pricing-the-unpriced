# Numbers of record

One file of headline numbers for every document, slide and email to quote. Written by `team/numbers_of_record.py` from the data
and the scripts' own outputs; nothing here is typed by hand. If a document disagrees with this file, the document is out of date.
The same numbers, for scripts, are in `team/numbers_of_record.json`.

The documents listed in `DOCS` in the script quote these figures between two hidden comments (`<!--=key-->` and `<!--/-->`), and each run
of the script rewrites them. To quote a figure in a document, mark it the same way; do not type a headline number by itself.

## The frontage

| | Number | From |
|---|---|---|
| Parcels on the frontage, E 29th to E 33rd St | 71 | `team/explorer/index.html` (built from `team/week1/out` and `team/evidence/blocklot_gaps.csv`) |
| Storefronts | 63 | the same; a house with no shop front is not a storefront |
| Houses | 7 | sponsor's storefront assessments (`residential`) |
| Vacant lots (no building; 3001, added by the sponsor on 7 December 2026) | 1 | sponsor's storefront assessments (`vacant_lot`) |
| **Empty storefronts** | **24** | `team/tenants/current_tenants_2026-10.csv`, which follows the sponsor's storefront audit of November 2026 (24 storefronts as of 17 November) |
| Storefronts in use | 39 | the same |
| Businesses counted (one business in two street numbers counts once: 3133) | 38 | the same |
| Businesses at the same address for 15 years or more | 4 (the oldest since 1977) | the tenant list and dated records |
| In-use rows a person has entered or checked | 5 of 39 | `entered_by` in the tenant list |
| In-use rows whose business name rests on a search listing only | 15 of 39 | `source_type` in the tenant list |

The empty storefronts: 2920, 2930, 2932, 2934, 2942, 2946, 2958, 3010, 3011, 3015, 3019, 3023, 3026, 3029, 3036, 3038, 3107, 3111, 3117, 3120, 3122, 3200, 3211, 3224.

## The historical record

| | Number | From |
|---|---|---|
| Evidence rows | 3,403 | `team/extractor/out/evidence.csv` |
| of which history (the 2026 tenant check left out) | 3,322 | the same |
| of which sponsor records | 509 | the same |
| History rows coded with a use | 1,461 | the same |
| History rows with an inferred address | 758 | `basis = inferred` |
| of which placed on the next parcel down or up | 696 (21% of history rows) | `address_method` |
| Spans in the timelines | 629 | `team/extractor/out/timeline_table.csv` |
| Parcel-and-use rows | 310 (214 proven, 96 single mention) | `team/extractor/out/proven_uses.csv` |
| Uses on record at a storefront or house, by parcel and kind (housing left out) | 235 | `team/explorer/index.html` |
| of which rest on two independent kinds of source at the address and the standing building | 90 | the same |
| Extractor against four hand-built timelines, sources not used to build them | finds 28% (9 of 32); 89% of 28 records agree on the kind of use | `team/extractor/out/validation.md` |
| The same with all sources (not a test: the timelines were built from the same sponsor records) | finds 78%; 88% of 135 | the same |

## The score

Default weights since 24 November 2026: heritage 44, room on the block 25, size 19, neighbours 12; community 0 and precedents 0. The six weights agreed with the sponsor on 9 November 2026 (35 / 20 / 15 / 10 / 10 / 10) are a preset on the page; the sponsor has still to confirm the new default. Read from the built page by `team/explorer/page_numbers.py`.

| | Number |
|---|---|
| A building with no record at all scores, for a cafe or restaurant | 54 of 100, 6 more than for a shop (63 and 14 more with the weights of 9 November) |
| Storefronts whose top candidate is a cafe or restaurant | 29 of 63 (7 of the 24 empty) |
| The same with the heritage weight at zero | 13 of 63; the top candidate changes on 47 |
| Precedent input for a cafe or restaurant, lowest and highest across the storefronts (0 to 100) | 54 to 100; for a showroom 0 to 0 |
| Community input for a cafe or restaurant, the same at every storefront | 100 |
| The same with the six weights agreed on 9 November (community and precedents back in) | 44 of 63 (12 of the empty); the top candidate changes on 21 (11 of the empty) |
| Top candidate changes when today's tenant is counted as history (as the page did until 21 November 2026) | 4 of 63 |
| Top candidate changes when only the firmest records count | 14 of 63 |
| Top candidate changes when the size input reads the whole building, not the ground floor (as the page did until 24 November 2026) | 6 of 63 (4 of the empty) |
| Top candidates that rest on two kinds of source at the address / one kind / inference only / no record of the use there | 43 / 8 / 3 / 9 |
| Top candidates that score no higher than at a building with no record | 0 |

## The plan for the empty storefronts

| | Number |
|---|---|
| Sheets | 24 |
| Candidate uses | 8 cafe, 5 office, 4 services, 3 studio, 2 shop, 1 showroom, 1 workshop |
| Fit, on average | 73 of 100, +25 over a building with no record |
| Candidates resting on two kinds of source / one / inference only / no record of the use there | 15 / 4 / 0 / 5 |
| Ground floor of the 24 buildings, estimated | 57,133 sq ft (at most 70,926; the whole buildings are 82,606) |
| Ground floors to measure first | 3 of 24 |
| **What the spaces rent for, a year** | **$538,200 in the low case**; $937,600 in the middle; $1,633,500 high |
| Rent-pressure watch | 4 block sides, 12 businesses, 1 long-standing |

The rent is for the space, from listed rents on this corridor, and is the same whatever the uses. It is not what a building is worth.

## Rents

| | Number | From |
|---|---|---|
| Rents used | 60 (57 asking, 3 in place, 0 newly signed) in 17 corridors | `team/comps/comps_ranges.json` (comps engine v2) |
| Rents in Waverly | 6 (3 asking, 3 in place) | the same |
| Rent level on Waverly's corridor, per sq ft a year, before taxes and insurance | $9.33 low, $16.22 middle, $28.22 high | the same |
| Held-out rents inside the range | 48 of 59 (the range is widened ×1.26; 41 before widening) | the same |
| Sales check, use by use | cafe: too close to call; counter: too close to call; tavern: too close to call; shop: covers; showroom: does not cover; bike: covers; services: covers; fitness: covers | the same |
| Where the sales check rests on a floor area the team assumed | shop: 2,000 sq ft assumed; reads "covers" up to about 3,050 and "does not cover" from about 3,640 (usual size 900 to 2,500); services: 1,250 sq ft assumed; reads "covers" up to about 1,530 and "does not cover" from about 1,830 (usual size 900 to 1,600) | the same |
| Estimators tried on the same held-out rents: error of the middle figure in logs, then the score of the range (lower is better on both) | as built: 0.437, 30.1; each use's multiplier estimated against its corridor's level: 0.457, 33.3; multipliers not shrunk (raw averages): 0.435, 30.7; a multiplier only from two listings up: 0.506, 32.7; a multiplier only from three listings up: 0.552, 36.9; no multipliers by use: 0.572, 38.4 | the same |
| Library rows checked against their source by a person | 0 of 318 | `verified_by` in `team/comps/library/` |

## The test of the candidates themselves

For each of the 38 storefronts in use, everything the page knows about today on its block side is hidden, history is cut at 1960, and the uses are ranked as for an empty storefront. Is the use that is really there among the three candidates the panel would show? **The test does not show that history improves the candidates.** The plan was written and pushed before the code: `team/validation/PLAN_retest_candidates.md`. Computed by the built page; `team/validation/test_retest_candidates.py` rebuilds the intervals.

| Ranking | Use today among the three shown | Use today is the top candidate | Rank measure, 0 to 1 |
|---|---|---|---|
| The score, history up to 1960 | 20 of 38 | 12 of 38 | 0.56 |
| The same score with no history | 20 of 38 | 8 of 38 | 0.46 |
| What is common on the street | 23 of 38 | 19 of 38 | 0.64 |
| The score with the weights agreed on 9 November | 21 of 38 | 10 of 38 | 0.52 |
| The score, history up to 1940 | 20 of 38 | 12 of 38 | 0.54 |
| The score, every history record | 20 of 38 | 12 of 38 | 0.56 |

| Comparison | Among the three shown | Top candidate | Rank measure |
|---|---|---|---|
| The score against the same score with no history (the first cell decides) | 0 points (-23 to +16) | +11 points (-7 to +28) | +0.09 (-0.03 to +0.19) |
| The score against what is common on the street | -8 points (-30 to +14) | -18 points (-41 to -2) | -0.08 (-0.25 to +0.05) |

Intervals are 95%, from resampling the 7 block sides 10,000 times. Only storefronts in use can be tested; the candidates are for the 24 that are empty.

## The back-test

Does a use on record before 1960 predict the use today, on 52 Greenmount parcels outside the frontage? **The test does not pass the rule agreed with the sponsor on 9 November 2026.** From `team/validation/out/backtest_v2.json`.

| | Number |
|---|---|
| One-sided shuffle test, records up to 1960 | **p = 0.055** (416 pairs, 57 true today) |
| The same before the leak found on 17 November 2026 was fixed (not valid) | p = 0.023 |
| Records up to 1940 | p = 0.024 |
| Ordinary storefront trades only | p = 0.455 |
| Every kind of use except automotive | p = 0.484 |
| Automotive: parcels with it on record before 1960, and how many are automotive today | 4 of 4 (base rate 17%) |
| Leaving one parcel out at a time | p from 0.028 to 0.148; 12 of 52 runs below 0.05 |
| Without the multi-tenant centre (2801 Greenmount) | p = 0.087 |
| History coded from linked businesses and directory lines only | p = 0.086 |
| Low-confidence codes of today's use left out | p = 0.084 |
| Held-out forecast error (log loss), without and with history | 0.6076 to 0.6059 |
| Held-out gain per row, with a 95% interval | +0.0016 (-0.0045 to +0.0082): not distinguishable from zero |
| Held-out ranking (AUC), without and with history | 0.618 to 0.624 |
| The same measure on the data the model was fitted to (flatters; do not quote alone) | 0.707 to 0.724 |
| Frontage storefronts the test can use, and empty ones it cannot | 39 and 25 |
| First back-test (hit or miss, frontage, records up to 1960) | 21 of 36, against 22 for a plain guess |

If the rule fails: the money layer shows rent and revenue ranges from comparable listings only, labelled as planning figures, and nothing that ranks uses or plans by history and money together (PLAN_backtest_v2.md).

## What a person has checked

| | Checked | Of |
|---|---|---|
| Tenant rows entered or checked by a person | 23 | 81 |
| "Use today" rows on the other blocks | 0 | 52 |
| Comps library rows | 0 | 318 |
| Blind reference timelines built | 0 | 4 |
| "Checked by" lines signed | 0 | 8 |

Unsigned: `team/comps/MODEL_CARD.md`, `team/comps/README.md`, `team/evidence/README.md`, `team/explorer/README.md`, `team/extractor/README.md`, `team/precedent/README.md`, `team/prototype_v0/README.md`, `team/tenants/README.md`.

## Documents that quote other numbers

Living documents in `team/` whose counts differ from the data today. They are listed here for their authors; this script changes no document.

| Document | What | It says | The data today |
|---|---|---|---|
| `team/extractor/README.md` | rows in evidence.csv | 3,156 | 3,403 |
| `team/extractor/README.md` | spans in timeline_table.csv | 566 | 629 |
| `team/extractor/README.md` | rows in proven_uses.csv | 283 | 310 |
| `team/extractor/README.md` | uses graded "proven" | 186 | 214 |
| `team/extractor/README.md` | sponsor records read | 326 | 509 |
| `team/extractor/README.md` | rows the inferred-address count is out of | 3,156 | 3,403 |
| `team/extractor/README.md` | records scored for category agreement, all sources | 117 | 135 |

## To rebuild

```bash
python3 team/extractor/extract.py            # if the tenant list or a source changed
python3 team/comps/comps_engine.py
python3 team/validation/backtest.py          # about a minute
python3 team/explorer/build_explorer.py
python3 team/explorer/page_numbers.py        # needs Playwright for Python; reads the numbers off the built page
python3 team/numbers_of_record.py
python3 -m unittest team/extractor/test_extract.py team/comps/test_comps_engine.py team/validation/test_backtest.py team/validation/blind_timelines/test_blind_kit.py team/explorer/test_explorer_data.py team/explorer/test_page_rules.py team/explorer/test_page_browser.py team/validation/two_coder/test_two_coder.py team/validation/test_retest_candidates.py team/test_numbers_of_record.py
```
