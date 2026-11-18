# Greenmount frontage explorer (working draft, 18 November 2026)

For each of the 69 frontage parcels on Greenmount Ave, E 29th to E 33rd St, one page shows what the building was
used for. For the 24 storefronts that are empty, it also shows:

- candidate uses, each with the records behind it at that building;
- what similar space asks in rent, on an estimated ground-floor area, low case first;
- whether the mix works as a block.

A building with a business in it shows its record only: no other use, no rent figure, no cost figure.

## What changed after the sponsor's review of 17 November 2026

| Review finding | What the page does now |
|---|---|
| C1. Cafe leads almost everywhere | Each candidate is shown against the score a building with no records would get. A table on Evidence and method shows the leading use with each input switched off: a cafe leads on 46 of 69 parcels as built, and on 54 with heritage off |
| C2. Today's tenant counted as heritage | The 2026 tenant check is shown as a record and left out of the heritage input (score v0.5) |
| C3. Vacancy list | 24 empty storefronts from the sponsor's audit; a vacant house is not planned; 3127 and 3133 are one store and count once; a tenant name that rests on a search result alone says so |
| C4. Rent on whole-building area | Rent uses ground-floor area: whole-building area divided by the storeys in the National Register inventory, never more than the lot. `team/evidence/ground_floor_areas.csv` lists every parcel; a measured area entered there replaces the estimate. The low case leads |
| C5. Replacement uses on occupied buildings; a flag that cannot fire | No use or dollar figure on a building in use. The rent-pressure flag is now a watch list of the businesses next door to a storefront in the plan |
| C6. Legal rule from the sponsor | The plan is cited directly (p. 5; Ordinance 1029 of 1979; Amendment No. 2, Ordinance 664 of 1995), with "not legal advice" |
| C7. Back-test shown selectively | The page leads with the corrected result (does not pass) and shows the held-out figures |
| D1, D3. Money ranking and percentiles | See `team/comps/MODEL_CARD.md`: one rent basis, an affordability check, no probability |

Not done here, because people have to do it: two team members checking the records and signing the "Checked by"
lines; the four blind timelines; measuring the ground floors.

Every answer links to its source. To view it, download `index.html` and open it in a browser. GitHub shows the
source, not the page.

## What is on the page

| Tab | What it does |
|---|---|
| Buildings | **Map and ledger:** the map of the frontage, and the use ledger (the main use in each decade, 1880s to today).<br>**Building panel:**<br>- for an empty storefront, up to three candidate uses, each with the records behind it, how far its score is above a building with no records, and what similar space asks in rent (low case first) with an affordability check;<br>- a label for how firm the leading candidate is (holds up, close call, or depends on priorities), from 1,000 mixes of priorities;<br>- the rules that apply;<br>- a heritage-revival name where one is documented;<br>- for retail, the trade and its modern version;<br>- long-standing businesses, marked with the years they have traded there.<br>A building with a business in it shows its record only: no other use and no dollar figure.<br>**Also:** compare up to three uses; three concepts drafted with AI assistance. |
| Block plan | **The plan:** one candidate use for each empty storefront, placed one at a time under a cap of three of a kind per block side, shown on a map.<br>**Which storefronts are empty:** the tenant list, which follows the sponsor's storefront audit of November 2026. Any storefront can be switched between empty and in use (on this page or in the building panel), and several can be marked at once by street number. A reader's changes are kept in the browser and stated on the sheet, in the print view and in the CSV.<br>**A sheet per storefront:** the use, its score, the evidence, the rent at asking levels on the ground floor (low case first, with the effect of its neighbours stated) and the affordability check, who the use is for and their first obstacle, a first range for the conversion cost, what to watch, the next-best use and how firm the choice is. Any use can be changed.<br>**Block by block:** businesses today and after the plan, saturation, long-standing businesses, and a rent-pressure watch list: the businesses and institutions next door to a storefront in the plan.<br>**Plans compared:** highest score, highest rent and (when no other plan beats it on both) balanced, on score, rent at asking levels and the watch list. A plan's total is its sheets added up.<br>**Output:** print view and CSV. |
| Money | **Use by use:** where each use's asking rent usually falls, what such a business could afford in the mid sales scenario, a typical unit's rent a year (`typical_sqft.json`, 20 uses, sourced) and the affordability check (pass or fail, no probability).<br>**One building:** the same figures for an empty storefront's six highest-scoring uses, at its own ground-floor area and taxes. A building in use shows none.<br>**Comps engine (`team/comps`), folded:** the full table, the trail from each figure to its source rows, other cities' corridors, held-out checks.<br>**Why dollar figures are shown:** the sponsor's rule, the test result (p-value and held-out log loss) and the date the sponsor agreed the rule. |
| Who it is for | Seven customer groups (first-time tenants, owner-occupant buyers, co-ops, nonprofits and arts groups, investors, tax-credit developers, incubator tenants): who they are, what they need from a building, what stops them, the programmes that help, and the empty buildings that fit each group. Plan sheets and the building panel link here. |
| Comps | **Three levels, from the building out:**<br>- **Buildings like this one:** the selected building side by side with its three closest reuse cases (size, uses, operator, cost, money sources, time to open, 2025-26 status, lesson); what projects like it spent per sq ft in 2025 dollars; filters.<br>- **Streets like Greenmount:** 22 corridors with a Waverly-today row, the comps engine's corridor rent beside each street, the displacement rubric, milestones and evidence per street; filters.<br>- **Neighbourhoods like Waverly:** the sponsor's benchmark set (Waverly, Pigtown, Hampden, Ohio City, Fishtown, U Street, Melrose Hill, Bed-Stuy) on public asking rents (made triple-net equivalent), a typical shop's rent a year, vacancy with how it was measured, residents and displacement; a chart, cards with every row and source, and "how Greenmount compares", written from the rows at build time. |
| Evidence and method | **Weights:** one pie that always adds to 100%. Move one slider and the others give way in proportion; four presets (team default, history first, neighbourhood first, proven elsewhere) set all six at once. Feedback (votes) exists only on the shared claude.ai page, where it changes scores only when switched on; a plain copy of the page hides it.<br>**Back-test v2:** the results from `team/validation`.<br>**Also:** the rules, community and neighbour layers, retail broken into seven trades, customer groups, the screening table. |
| Roadmap | The road to the final deliverable, with what is done |

"Today" shows the team's tenant check next to the sponsor's October 2026 storefront assessments
(`storefront_assessments.csv`). Where the team's check found no listing at an address but the sponsor found a
business, a church or a house, the page says so. Houses with no shop front are left out of the block plan.

## Rebuild

```bash
python3 team/comps/comps_engine.py           # rent and revenue ranges (optional; the page uses the last comps_ranges.json)
python3 team/validation/backtest.py          # back-test v2 (optional; the page uses the last out/backtest_v2.json)
python3 team/explorer/build_explorer.py       # standard library only; writes index.html
python3 -m unittest team/explorer/test_explorer_data.py team/validation/test_backtest.py team/comps/test_comps_engine.py
```

| File | What |
|---|---|
| `build_explorer.py` | Reads the extractor outputs, the evidence and tenant files (and writes the ground-floor estimates to `team/evidence/ground_floor_areas.csv`, keeping any measured areas entered there), `properties.csv`, `storefront_assessments.csv`, `team/comps/comps_ranges.json` and `team/validation/out/backtest_v2.json`, and writes `index.html`. The `PTU_*` variables let the team build a private copy from files kept outside the repo; unset, it reads repo files only |
| `template.html` | The page: layout, score engine and views |
| `concepts.json` | The three drafted concepts (written with AI assistance), every fact with its source |
| `library.json` | The case library (32 reuse buildings, 22 corridors) and the evidence behind the community, neighbour and customer layers. Every entry has its sources; `meta.displacement_rubric` holds the rating rule |
| `research/` | The 26 Oct 2026 desk research merged into `library.json` (costs, floor areas, timelines, financing, 2025-26 statuses, displacement evidence, milestones, three added corridors), and the script that merged it |
| `extras.py` | The sponsor's storefront check, heritage-revival names, retail trades, survey-photo counts, long-standing businesses, typical sizes, and the neighbourhood benchmarks (rents made triple-net equivalent, Waverly's own rents and vacancy, and the comparison sentences) |
| `retail_types.json` | Seven retail trades: the modern version, usual size and cautions, every claim with its source. No reference brands (see Rules kept) |
| `typical_sqft.json` | The typical floor area of 20 uses (low, typical, high), 96 sources read on 26 Oct 2026; chains' filings and sites are labelled by kind |
| `research/neighbourhoods_2026-10-26.json` | The eight benchmark neighbourhoods as researched: asking rents with the lease type as stated, vacancy with its definition, residents, displacement evidence and sources |
| `DISPLACEMENT.md` | What the displacement rating measures and how it could be used in planning (note for the sponsor, 26 Oct 2026) |
| `MODEL_CARD.md` | What the page is for, what it must not be used for, how it was checked and where it fails |
| `index.html` | The built page (generated; do not edit by hand) |

## Data vintage

- Built from the extractor's October 2026 rerun (PR #12), on the sponsor's 69-parcel frontage.
- Parcel facts (owner type, vacant-building notices, permits) come from the October `properties.csv`.
- The case library was last checked on 26 October 2026. Statuses say "operating" only where a 2025 or 2026 source
  says so.

## Rules kept

- **Uses, not buildings.** The page ranks uses for a building and compares plans for the same parcels. It never
  ranks buildings or blocks by money. There is no valuation, appraisal language or acquisition targeting.
- **Ownership.** The owner of record comes from the state
  assessment snapshot.
- **Feedback.** Team and sponsor votes are shown beside each score. They change scores only when switched on,
  because the sponsor's rules say the sponsor cannot override model results.
- **Displacement.** Buildings with a business in them are never planned, and the page shows no other use and no
  dollar figure for them. The block plan lists the businesses next door to a planned storefront (the rent-pressure
  watch list), and long-standing businesses are named. `DISPLACEMENT.md` explains the rating.
- **Named businesses.** This public version names no business as a possible tenant. Brand names go in reports
  only, not the public repo (the sponsor's rule, 26 Oct 2026): the reference brands are kept in the team report, and
  a test checks the public files and the built page for them by hash. National chains whose filings, sites or
  listings back a size or a benchmark are cited by link and labelled by kind ("a drive-thru coffee chain's 10-K").
  The page still names businesses already trading on or next to the frontage (as the sponsor's storefront data
  does), the reuse projects and corridors in the case library, and the local operators whose own figures are
  checked against the ranges.
- **Sources.** Every outside fact links to its source. The pipeline never drops the export's 126
  sensitivity-flagged records, as the repo requires. None of them is among the frontage records, and none is quoted
  on the page.

## Known limits

See `MODEL_CARD.md`. In short:

- **Nothing has a second person's check yet.** The records, the tenant list and the comps rows were collected
  with AI assistance. The "Checked by" lines are blank until two team members have checked them.
- **The score favours one use whatever the building.** A cafe leads on 46 of 69 parcels, and a building with no
  records scores 61 out of 100 for it. Read a candidate with its evidence line.
- **Ground-floor areas are estimates** until measured (18 of 69 parcels have no storey count on record).
- **The size input of the score still uses whole-building area,** while rent uses the ground floor. To be settled
  with the sponsor.
- **The weights are team judgement,** agreed with the sponsor as the default on 9 November 2026.
- **Back-test v2 does not pass the agreed rule on blocks the model had not seen** (p = 0.055 after a leak was fixed on
  17 November 2026; 0.023 before). On held-out blocks the gain over "how common is this use" is not distinguishable
  from zero, and history does not show cause.
- **Project costs are adjusted for inflation only.** Scope differs between projects.
- **The displacement rubric is applied by the team** from published sources. "Unknown" does not mean none.
- **Long-standing businesses are found only where a record or a check documents them.** Others may exist.

## AI use

Built with Claude (October 2026) from the team's notes and the sources linked in the data, and changed with
Claude on 18 November 2026 after the sponsor's review. Before merge, a team
member reviews the code, checks a sample of the case library and the concept facts against their sources, and
signs below.

Checked by: ____________________ Date: __________
