# Comps engine v1.1: model card (draft for review)

What similar ground-floor space asks in rent on the Greenmount frontage, and whether each kind of business could
afford it (Idea 1). Standard library only: `python3 team/comps/comps_engine.py` writes `comps_ranges.json`,
which the explorer reads. Figures below are from the 18 November 2026 build; `comps_ranges.json` is always the
current source.

## What changed in v1.1 (18 November 2026, after the sponsor's review)

| Review finding | v1 | v1.1 |
|---|---|---|
| D1. The money ranking was an artefact | The rent a use "could support" was the lower of the asking rent and the affordable rent. Uses with both figures were cut (cafe 22%, shop 19%); uses with one were not. A bike shop, with one national sales figure and no listings, came out as the top rent use | One basis for every use: the listings. Affordability is a check beside the figure, pass or fail, and does not change it. A use with no listings has no rent figure. A use with fewer than three listings is not ranked by money |
| D3. "Percentiles" that were not | Sales figures labelled P10, P50, P90, and a "chance it can pay" | The same three figures labelled low, mid and high scenarios. No probability |
| D2. A Harford Road row counted as Waverly | The corridor rule matched "Waverly" in "east of Waverly" first | Most specific rule first. Waverly has 4 rows, not 5 |
| D6. Unexplained calibration value | `private_calibration` in the output | Removed with the private step |

Still open, and not for code to settle: no library row has a human check (D5); the 3217 rent is to be re-read by
a person (D4); two rents in place the team holds are not in the model, and no rent is a signed lease (D2).

## What it is for, and what it is not

- **For:** a planning range of what similar space asks, for an empty storefront, with a rough check on whether
  a use could carry that rent. Every number links to a library row or a named assumption.
- **Not for:** valuing buildings, comparing buildings or blocks by money, picking buildings to buy, or
  promising income. These are planning ranges with stated assumptions (the sponsor's proposal: "No appraisals").
  Not for a building with a business in it: the explorer shows no rent figure there.
- **Not yet for:** uses with fewer than 3 listings (food maker, workshop, bike shop), vehicle repair, and
  upper-floor housing.

## Data

| Input | Rows | What |
|---|---|---|
| `library/rents.csv` | 79 (58 used) | 57 asking rents and one rent in place, no signed lease: 4 in Waverly, 34 elsewhere in Baltimore, 20 in six other cities. Dropped: housing, spaces under 300 sq ft, workshops over 6,000 sq ft |
| `library/benchmarks.csv` | 192 | Sales per sq ft, rent as a share of sales, Census receipts per business |
| `library/operators.csv` | 45 | Revenue from SEC Form C and IRS Form 990 filings; used as spot checks |
| `parcel_tax.csv` | 60 | City tax and building area per Greenmount parcel (Baltimore Real Property layer) |
| `engine_inputs.json` | — | Every assumption, with its source or "team judgement" |

## How it works, and why each method

| Step | Method | Why this one | Rejected, and why |
|---|---|---|---|
| Lease basis | Asking rent minus $2 (modified gross) or $4 (gross) | Makes listings comparable | A full adjustment grid: no paired listings to calibrate it |
| Rent level | Empirical Bayes pooling of log rents by corridor toward the city mean (DerSimonian-Laird; closed form) | 58 rows in 17 corridors is the classic thin-cell case. Each corridor's weight on its own rows follows from its sample size, and every estimate is a visible weighted sum of listings | Hedonic regression: about 28 parameters for 58 rows. Quantile regression and random forests: too few rows in the tails, hard to trace. Pooling by three tiers: the between-tier spread comes out as zero. Full Bayesian sampling: needs libraries |
| Use multipliers | Each use's gap from its city mean, shrunk toward 1 by its number of listings | One or two listings should not set a use's rent | Raw averages |
| Range width | Lognormal 80% range, widened by the 80th percentile of held-out standardised residuals (normalised conformal) | The plain range held 68% of unseen listings | Split conformal: wastes half the rows |
| Affordability check | Sales per sq ft in a low, a mid and a high scenario (2025 dollars) × the usual rent share − the parcel's taxes and $1 insurance, set against the mid asking rent: pass or fail | Independent of local listings; says whether a use could carry the rent | A probability that it can pay: the sales figures are scenarios from trade surveys, a webinar deck and Census receipts over an assumed floor area, not a sample |
| One basis | The rent figure is the listing route for every use | Uses can be compared with each other | The lower of the two routes, and a mixture of the two (both v1): they treated uses with a sales figure differently from uses without |
| Revenue | Sales per sq ft × usable area (up to three units of the use) | Matches the size factor's split rule | — |

## Results (18 Nov 2026 build)

- Waverly corridor: 4 rows average $15.79 after format adjustment; pooled $16.49. The local rows carry 67%,
  the Baltimore mean ($18.01) the rest. Spread within a corridor about ±38%; between corridors about ±26%.
- Asking rent at Waverly, mid (low to high), per sq ft a year: cafe $20.86 ($11.62 to $37.44), shop $17.38
  ($9.68 to $31.19), showroom $18.67, services $18.09, office $16.46, fitness $14.10.
- Affordability check, mid sales scenario against mid asking rent: shop, services and fitness pass; cafe and
  counter fail by 2% and 8%, showroom by 31%. A pass or a fail by a few percent is not firm.
- Held out by source (48 sources, 57 predictable rows): the nominal 80% range held 39 (68%; 95% interval
  55-80%), with 8 below and 10 above. Widened ×1.30. Recomputing the widening without each held-out row, the
  widened range holds 46 (81%; 68-90%). Baltimore rows only: 27 of 38 nominal, 32 of 38 widened.
- Interval score (width plus a penalty for misses) is 22% better than the plain 10th-to-90th range of all listings.
- Jackknife+ for a Waverly shop, $9.37-$31.83, agrees with the model's $9.68-$31.19.
- The page's JavaScript reproduces the Python figures to within 0.1% on 234 comparisons (`window.__compsProbe()`).

## Other cities

Other cities' listings enter Waverly's range only through the pooled model. For side-by-side comparison, the
corridor table shows each corridor's pooled mean and the same at Baltimore's price level (BEA all-items
regional price parity, 2024). Predicting each of the 8 other-city corridors from Baltimore's mean, the factor
lowers the median error from 23.8% to 22.3%, so it is kept for comparisons. The housing parity is not used: it
would turn Penn Ave's $16.50 into $27.09. Operators' revenue per sq ft is moved by CPI and the price parity and
checked against the benchmark range: both cafes (Baltimore and DC) fall inside.

## Limits

- Listings are asking rents, not signed leases. Only 3217 is a rent being paid, and it moves Waverly's shop
  median from $15.29 to $17.38. That row is to be re-read by a person (see the README).
- Waverly has four rows and none of them is a shop. Four Greenmount listings say "contact for pricing". Two
  rents in place that the team holds are not in the model yet.
- No library row has been verified by a person.
- The affordability check rests on rent shares that are national medians or vendor guidance, and on sales
  benchmarks from other years and places (Boulder, Ontario). It is a rough screen.
- The explorer multiplies the rent per sq ft by a ground-floor area that is an estimate until measured.
- Plan scenarios share half of each building's uncertainty across the corridor. That share, the same-use
  haircut (15%) and the neighbour pull (4%) are team judgement.
- Coverage checks with 57 rows can catch a badly wrong range, not a slightly wrong one.

## Checks to rerun after any change

1. `python3 team/comps/comps_engine.py`, then `python3 -m unittest team/comps/test_comps_engine.py` (sources, pooling
   arithmetic, own-listing exclusion, quantile order, the corridor rule order, one basis for every use, the
   affordability check, no probability in the output, guardrail words, determinism).
2. `python3 team/explorer/build_explorer.py`, and open `index.html`.
3. Read the sensitivity table on the page: lease allowances, the 3217 lease, the borrowed spread and the rent
   shares.

## AI use

Built with Claude on 20 October 2026 from the team's comps research and the sources linked in the library;
changed to v1.1 with Claude on 18 November 2026 after the sponsor's review.
Before merge, a team member reruns the tests, spot-checks ten library rows against their sources, and signs
below.

Checked by: ____________________ Date: __________
