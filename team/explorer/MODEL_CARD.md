# Model card: Greenmount frontage explorer

Working draft, 18 November 2026, after the sponsor's review of 17 November. Covers the use score (v0.5), the block
plan (v2), the comps at three levels, the typical units and the displacement flags. The rent ranges have their own
card: `team/comps/MODEL_CARD.md`. Nothing on this card has been checked by a second person yet.

## What it is for

- **What it does.** It helps the sponsor's team and the CUSP team talk about one question, with sources: what
  could each empty storefront on Greenmount Ave (E 29th to E 33rd St) become, given what it was?
- **What it shows.**
  - For each empty storefront: up to three candidate uses, each with the records behind it, what similar space
    asks in rent, and comparable projects elsewhere. These are candidates to check, not recommendations.
  - For a building in use: its record, and nothing else.
  - For the block: alternative plans for the empty storefronts, with saturation and neighbour checks and a watch
    list of the businesses next door.
- **Who it is for.** Planning conversations, tenant recruiting and owner outreach. It is a pilot for the
  Property Dossier.

## What it must not be used for

- A valuation, appraisal or price for any building, or a promise of income.
- Choosing buildings to buy, or ranking buildings or blocks by money. Plans compare uses for the same parcels.
- Pressuring or replacing a business that trades today. Occupied buildings are never planned, and the page
  shows no other use and no dollar figure for them.
- Reading the score as evidence that a use would succeed. It puts candidates in order. A cafe leads on 46 of 69
  parcels whatever the building, and the back-test does not pass.
- Deciding anyone's eligibility for a programme or a loan.
- Any public use before the sponsor has agreed the weights, the money rule and which names may appear.

## How it works

1. **Rules first.** C-1 zoning (Baltimore code Table 10-301) and the urban renewal plan remove uses that are not
   allowed, and mark conditional ones.
2. **Score.** Each allowed use gets a score from six inputs:
   - **Heritage:** the decades the use is on record at the building. The business there today is not counted
     (v0.5): counting it made the score agree with the present by construction.
   - **Room on the block:** saturation on the block side and on the corridor against its 1920-23 mix.
   - **Size fit:** the floor area against the sourced typical range of the use; a larger building is scored as
     split into units (up to 3, or up to 12 for studios and offices).
   - **Community:** what residents asked for or objected to.
   - **Neighbours:** a matrix grounded in law and research.
   - **Precedents:** how the most similar reuse cases turned out.

   The weights are shares of one score and always add to 100%; they are team judgement, and four presets show how
   much the ranking depends on them. A label says how firm each leading candidate is: the share of 1,000 priority
   mixes in which it comes first. Each candidate is also shown against the score a building with no records, no
   known size and no known neighbours would get, and a table shows the leading use with each input switched off.
3. **Block plan.** Uses are placed one at a time under a cap of three of a kind per block side; each storefront
   gets a sheet with its use, evidence, rent and risks. A search then finds the plan with the most rent at
   asking levels (mid case, low case or halfway) for comparison, and checks itself against an exhaustive search.
   Every use is priced on one basis, so plans differ little in rent. A plan's total is the sum of its sheets, on
   estimated ground-floor areas, and the page leads with the low case. Only storefronts counted as empty are planned. The list is the tenant
   list, which follows the sponsor's storefront audit of November 2026 (24 storefronts as of 17 November). The reader can switch any storefront, and a sheet says so when its
   storefront was switched by the reader.
4. **Comps at three levels.** 32 reuse buildings and 22 corridors, each with sources. Buildings are matched on
   type, history, size, age and income context; streets on income, race, anchor, ownership, history, length and
   country. Project costs are total cost divided by floor area, adjusted to 2025 dollars with CPI-U. They are
   not adjusted for local building costs. Eight benchmark neighbourhoods (the sponsor's set) are compared on
   public asking rents, made triple-net equivalent with the comps engine's allowances, on vacancy with its
   definition, and on residents; the comparison sentences are written from the rows at build time.
5. **Typical units.** The typical floor area of 20 uses (sourced) turns a rent per sq ft into a total rent a
   year. Since score v0.4 (team decision, 2 Nov 2026) the size fit uses these sourced ranges; on that date it
   changed the top use of one of the 69 buildings.
6. **Displacement flags.**
   - **Long-standing businesses:** where a dated record or a check documents them (5 so far).
   - **Rent pressure watch list:** the businesses and institutions next door to a storefront in the plan. A list
     for the conversation with owners, not a prediction. The earlier flag compared modelled rents, could never
     switch on, and put rent figures on buildings in use.
   - **Corridors:** each comparison corridor is rated high, moderate, low or unknown under a written rubric
     (`library.json`, `meta.displacement_rubric`).

## How it was checked

| Check | Result | Where |
|---|---|---|
| Use timelines against four hand-built references | 96% of reference uses found where a source covers those years; 88% of 135 coded records agree on the category | `team/extractor` |
| Does history predict use today? Back-test v2, corrected 17 November 2026 | On 52 Greenmount parcels outside the frontage, records up to 1960: one-sided p = 0.055 after a leak was fixed (0.023 before); in-sample AUC 0.707 to 0.724; held-out log loss 0.6070 to 0.6050 (gain 0.0020 per row, 95% interval -0.0042 to +0.0087) and held-out AUC 0.631 to 0.632. Does not pass the rule the sponsor agreed on 9 November 2026. Car trades carry the result (4 of 4 parcels); without them p = 0.484. Leaving out one parcel at a time, p runs from 0.028 to 0.148 | `team/validation` (the README there is the record; these figures are from `out/backtest_v2.json`) |
| Rent ranges on listings the model had not seen | 46 of 57 inside the widened 80% range | `team/comps` |
| Plan search against exhaustive search | 100% of the best plan over each parcel's top five uses | Block plan page |
| Case library, desk research of 26 Oct 2026 | Every added value carries the URL of a page read that day; four claims re-checked by hand, all matched | `research/` |
| Neighbourhood benchmarks | Tests recompute every triple-net equivalent, check Waverly's vacancy against the sponsor's storefront assessments, and check that the comparison quotes the rows | `test_explorer_data.py` |
| No brand names in the public build | A test checks the public files and the built page against hashed names | `test_explorer_data.py` |

## Where it fails or is weak

- **Thin records.** About ten parcels have little on record (the silence map), so history says little about them.
- **Weights are a judgement.** The sponsor agreed the default set on 9 November 2026. A close call (labelled on
  the page) can still flip under other weights.
- **No human check.** Records, tenant rows and comps rows were collected with AI assistance and none has been
  checked by a second person. The sponsor's sample found 14 of 60 coded sponsor rows with the wrong use or decade,
  and 21% of history rows placed by a next-parcel-down rule.
- **The score favours one use.** Community is at its maximum for a cafe, the precedent cases were picked by hand
  and many became cafes, and the 1920s mix was heavy in food. These do not vary by building.
- **Ground-floor areas are estimates.** Whole-building area over the storeys in the National Register inventory,
  capped at the lot; 18 of 69 parcels have no storey count. The size input of the score still uses whole-building
  area.
- **Uses on thin rent evidence.** A use with fewer than three listings (a food maker, a maker workshop) is left
  out of the search for the highest-rent plan, and a use with no listings (a bike shop) has no rent figure. When
  the highest-score plan places one, the sheet says how many listings it rests on.
- **Rare buildings.** Theatres, churches and banks have few comparable projects with costs, so cost ranges are
  wide or missing.
- **Costs.** Project costs differ in scope (some include buying the building) and exclude this building's
  condition.
- **Case statuses age.** Each status is dated, and "operating" needs a 2025 or 2026 source.
- **Displacement ratings.** They rest on published sources. "Unknown" does not mean none.
- **Back-test limits.** It does not pass the agreed rule. It covers buildings that are in use today, and the
  candidates are for empty ones. What it shows is an association, not a cause: buildings suited to a use keep
  attracting it.
- **Neighbourhood comparisons.** Pigtown, U Street and Melrose Hill rest on one or two rent rows (Melrose Hill's is
  one property's projected rent). Vacancy is measured differently from place to place, residents come from
  different geographies, and dollars are nominal, not adjusted for local price levels. Read them as orders of
  magnitude.
- **Typical sizes.** Many come from chains' site criteria, which run larger than old rowhouse storefronts; the
  low end of each range is closer to Greenmount's units.
- **Data refreshes.** A refresh can retire parcel ids (52 in October 2026). Rebuild after each refresh.

## Data, people and rights

- **Data.** Sponsor data is CC BY 4.0. Sensitivity-flagged records are never dropped and never quoted.
- **No private individuals.** The case library names organizations and businesses only.
- **No brand names.** Brand names go in reports only (the sponsor's rule, 26 Oct 2026); reference brands and the
  chains behind the typical sizes stay in the team report.

## Maintenance

Rebuild order: comps engine, then back-test, then explorer (see `README.md`), then run the three test files. When
the case library is updated, keep the URL and access date for every value. Re-rate displacement only under the
written rubric, and keep any earlier rating as `displacement_v1`.
