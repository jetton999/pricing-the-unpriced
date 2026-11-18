# Comps library and engine (draft for review)

## Comps engine v1.1

Gives every ground-floor use that has listings a rent range for each Greenmount frontage parcel, on one basis:
what similar space is listed for. Beside it sits an affordability check, pass or fail: do mid-scenario sales for
that kind of business cover the mid asking rent? The explorer (`team/explorer`) shows these for empty
storefronts only. Method, results and limits: `MODEL_CARD.md`.

Changed on 18 November 2026 after the sponsor's review (findings D1 to D6): v1 took the lower of the asking rent
and the affordable rent, which cut the uses that had both figures and left the others untouched, so the money
ranking was an artefact. v1.1 uses the listings for every use, drops the "chance it can pay", labels the sales
figures as low, mid and high scenarios, and reads the Harford Road row as Charles Village, not Waverly.

```bash
python3 team/comps/comps_engine.py                 # standard library only; writes comps_ranges.json
python3 -m unittest team/comps/test_comps_engine.py
python3 team/explorer/build_explorer.py            # rebuild the page with the new ranges
```

| File | What |
|---|---|
| `comps_engine.py` | The engine |
| `engine_inputs.json` | Every assumption, with its source or "team judgement" |
| `library/rents.csv`, `benchmarks.csv`, `operators.csv` | 79 rent rows (58 used: 57 asking rents and one rent in place; no signed lease), 192 benchmarks, 45 operators; every row has its URL, access date and a quote. No row has been verified by a person yet |
| `library/*_notes.md`, `library/SCHEMA.md` | How the library was collected and what each column means |
| `parcel_tax.csv` | City tax and building area per Greenmount parcel, from the city's Real Property layer |
| `comps_ranges.json` | Output (generated; do not edit by hand) |
| `test_comps_engine.py` | Tests |
| `MODEL_CARD.md` | Why each method, what was rejected, results, limits |

## First ten comps

Ten comparable businesses and spaces for two candidate uses, one row per comp, in the column layout of
`team/week1/comps_template.csv`. Six further rows that did not make the first ten are in
`comps_alternates.csv`.

| File | Rows | What |
|---|---|---|
| `comps.csv` | 10 | Five per candidate use |
| `comps_alternates.csv` | 6 | Swap-ins: a closed Pittsburgh cafe (downside case), a DC corner space, a low-end Greenmount rent, two nonprofit salvage stores, a Pittsburgh showroom space |

## The two candidate uses (to be confirmed by the team on 19 October)

Each use is anchored on what the building has already shown it can carry, with the source rows in
`anchor_incident_ids`:

- **Corner cafe / all-day diner**, anchored on 3200 Greenmount (property 752). About 115 years of food and
  drink at this corner: saloon (incident 10424), drugstore soda fountain (5196), White Coffee Pot (18027).
- **Large-format furniture / home-goods showroom**, anchored on 3117 Greenmount (property 742), a purpose-built
  showroom with furniture tenants from 1928 to 1989 (Miller Bros. 11818 and 4929, Moses Zalis 11861 to 11863).

## How to read a row

- `figure_type`: `reported` is a figure the source states; `asking` is a listed rent; `estimated` is an
  industry benchmark. Where we divided one stated number by another (rent per square foot from a rent roll,
  revenue per square foot), the `notes` say "calculated" and show the arithmetic.
- `rent_basis`: NNN, gross or modified gross, as the source states it. CAFE-04 is a rent roll that includes
  tenants' expense payments, so it is entered as gross.
- Revenue from SEC Form C filings is certified by the business owner, not reviewed by an accountant. Revenue
  from IRS Form 990 is program-service revenue and can mix sales with service fees.

## Open checks before these figures are used

- No library row has a human check on record. Two team members verify a sample against the source pages and sign
  below; the review asks for `verified_by` and `verified_on` on each row and an archived copy of each source page.
- R-004 (3217 Greenmount, the one rent in place): the listing gives $62,628 a year on 2,016 sq ft ($31.07 per
  sq ft), and also a net income of $39,578; `parcel_tax.csv` lists 3,130 sq ft, which would give $20.01. A person
  re-reads the listing. Dropping the row moves the Waverly shop median from $17.38 to $15.29.
- Two rents in place that the team holds are not in `library/rents.csv` and so are not in the model: CAFE-04
  (3226 Greenmount, at least $25.23 gross across eight tenants) and CAFE-05 (3010 Greenmount, $11.67 NNN, date
  not stated). A team member enters them with a format and a basis, or records why not.
- Waverly has four rows in the model (two by one broker, one office on Loch Raven Road, one salon). None is a
  shop. The spring plan is 10 to 15 achieved rents by phone, logged.

- SHOW-04, 3700 Falls Rd: the listing says $20.00/SF NNN (re-checked 16 Oct), but the broker flyer's text reads
  "$2 SF/YR". Confirm with the broker.
- SHOW-01: the rent is the asking rate for another suite in the same building, not the showroom's own lease.
- CAFE-04, SHOW-03, SHOW-05: rent per square foot is our calculation from a stated total.
- CAFE-03 and CAFE-07: the shops' floor areas are not published, so no revenue per square foot.
- Figures re-checked against the source page on 16 October 2026: CAFE-03 revenue, CAFE-04 rent roll and
  tenants, SHOW-04 rent.

## Sources and rules

Public listing pages (CityFeet, CommercialCafe, Showcase, broker and MLS pages), SEC EDGAR Form C filings, IRS
Form 990 data on ProPublica, and a furniture chain's 10-K. LoopNet, Crexi and BizBuySell refused automated
access, so their listings were read through the sites that repost them.

## AI use

The rows were drafted with Claude on 16 October 2026 (`entered_by` says so on every row). Before merge, a team
member checks each figure against its `source_url`, as the charter requires.

Checked by: ____________________ Date: __________
