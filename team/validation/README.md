# Validation: does a building's past predict its use today?

**Result (back-test v2, run of 18 November 2026).** The test **does not pass** the rule agreed with the sponsor on
9 November 2026. The rule has two parts, both on the Greenmount blocks outside the frontage at the 1960 cut-off:
a one-sided permutation p below 0.05, and a lower held-out log loss with history than without.

- **Part one fails, narrowly.** p = 0.0546 (52 parcels, 10,000 shuffles). With 100,000 shuffles it is 0.0549, so
  the seed is not the reason.
- **Part two holds in name only.** Held-out log loss goes from 0.6070 to 0.6050. That is a gain of 0.0020 nats per
  row, and the 95% interval is -0.0042 to +0.0087. The gain cannot be told apart from zero. Held-out AUC goes from
  0.631 to 0.632.
- **What signal there is comes from garages.** See "Which uses carry the result" below.

Every result on this page is from `out/backtest_v2.json`, written by `backtest.py`. The tests check that the
headline numbers here and the JSON agree. An earlier run reported p = 0.023; that run had a leak (finding A1
below) and is kept in the JSON for the record only.

What follows for the dollar totals on the explorer's plan page is a separate decision. It is not made in this
folder. The plan says what the money layer may show when the rule is not met (`PLAN_backtest_v2.md`).

## In plain words

Take every pair of a building and a kind of use: for example, 3427 and "automotive". For the other Greenmount
blocks at the 1960 cut-off:

| Record before 1960 | Pairs | Has that use in 2026 | Expected from how common the use is |
|---|---|---|---|
| none | 367 | 47 | 49.5 |
| 1 decade | 38 | 6 | 5.0 |
| 2 or more decades | 11 | 4 | 2.6 |

Uses with a record are there today a little more often than their frequency on the street predicts: 10 against
about 7.5. The numbers are small. Two of the four hits in the bottom row are at one shopping centre (2801), and
one is a garage (3427).

## All results

| Data set | Cut-off | Parcels (with history) | One-sided p, permutation | AUC in sample, base to history | p with a record-depth control |
|---|---|---|---|---|---|
| **Other Greenmount blocks (the test)** | 1960 | 52 (32) | **0.0546** | 0.707 to 0.724 | 0.114 |
| Other Greenmount blocks | 1940 | 52 (31) | 0.0243 | 0.707 to 0.731 | 0.039 |
| Other blocks, low-confidence codes left out | 1960 | 47 (30) | 0.0838 | 0.729 to 0.756 | 0.201 |
| Frontage, all sources (exploratory) | 1960 | 38 (37) | 0.0132 | 0.847 to 0.870 | 0.0055 |
| Frontage, sponsor records only | 1960 | 38 (33) | 0.218 | 0.847 to 0.850 | 0.198 |

| Held-out check the rule uses | Cut-off | Log loss, base to history | Gain per row, 95% interval | AUC, base to history |
|---|---|---|---|---|
| Frontage coefficients (sponsor records) applied to the other blocks | 1960 | 0.6070 to 0.6050 | 0.0020 (-0.0042 to +0.0087) | 0.631 to 0.632 |

Read the tables with these points in mind:

- **The other blocks at 1960 are the test.** The model was chosen on the frontage, so the frontage p-values are
  exploratory and are not claimed. The 1940 cut-off is secondary. Its p is below 0.05, but the rule names 1960.
- **The frontage sample is 38 occupied parcels.** It follows the tenant list as of the sponsor's storefront audit
  of 17 November 2026: 38 parcels with a use today in one of the eight categories, 24 empty storefronts and
  7 houses.
- **The interval.** Whole parcels are resampled 10,000 times, not rows, because a parcel's eight rows belong
  together. The coefficients are held fixed, so the interval leaves out the uncertainty of the frontage fit. An
  interval that included it would be wider. In 72% of resamples the gain is above zero.
- **Sponsor-only records on the frontage are weak** (p = 0.218). The team's directory, permit-card and Sanborn
  transcriptions are what make the frontage signal.
- **The record-depth control.** It adds the number of decades a building is on record for any use. On the other
  blocks at 1960 the signal does not survive it (p = 0.114).
- **Two more held-out checks** are in the JSON for information (`transfer_frontage_all_to_other`,
  `frontage_leave_one_side_out`). The rule does not use them.

## Which uses carry the result (review A3)

The test statistic is a sum over pairs of a parcel and a use. So it splits by use. A use's part is the sum, over
its 52 rows, of log(1 + decades on record before 1960) x (1 if the parcel has the use today, else 0, minus the
share of parcels that have it today). The eight parts add up to the statistic, 2.74.

Other Greenmount blocks, 1960 cut-off:

| Use | Part of the statistic | Parcels with a record before 1960 | Of those, have the use today | Expected from the base rate | Base rate today |
|---|---|---|---|---|---|
| Automotive | +2.87 | 4 | 4 | 0.7 | 9 of 52 (17%) |
| Food and drink | -0.50 | 16 | 4 (25%) | 4.9 | 16 of 52 (31%) |
| Retail goods | -0.32 | 3 | 0 | 0.5 | 8 of 52 (15%) |
| Personal services | +0.47 | 10 | 1 (10%) | 0.8 | 4 of 52 (8%) |
| Production and light industry | +0.59 | 4 | 1 | 0.2 | 2 of 52 (4%) |
| Institutional and religious | -0.24 | 2 | 0 | 0.3 | 9 of 52 (17%) |
| Office | -0.12 | 1 | 0 | 0.2 | 9 of 52 (17%) |
| Entertainment and assembly | 0.00 | 9 | 0 | 0.0 | 0 of 52 |
| Food and drink, retail goods and personal services together | -0.35 | 29 pairs | 5 (17%) | 6.2 | 28 of 156 pairs (18%) |

Automotive is larger than the whole statistic. The other seven uses together come to -0.12. With the automotive
rows left out, the test gives p = 0.48. Automotive tested alone gives p = 0.004; that is one of eight looks at the
same sample, chosen after seeing the results, and it is not corrected.

The same table for the frontage (38 occupied parcels, all sources, 1960 cut-off):

| Use | Parcels with a record before 1960 | Of those, have the use today | Base rate today |
|---|---|---|---|
| Food and drink | 29 | 8 (28%) | 8 of 38 (21%) |
| Retail goods | 25 | 15 (60%) | 20 of 38 (53%) |
| Personal services | 19 | 2 (11%) | 5 of 38 (13%) |
| Office | 14 | 3 (21%) | 5 of 38 (13%) |
| Institutional and religious | 9 | 2 (22%) | 3 of 38 (8%) |
| Automotive | 8 | 0 | 0 of 38 |
| Entertainment and assembly | 12 | 0 | 0 of 38 |
| Production and light industry | 17 | 0 | 0 of 38 |

**What the numbers support.** On the other blocks, history predicts today's use where the building form is
specialised: the four parcels with automotive use on record before 1960 are all automotive today. It does not
predict the general storefront uses: food and drink, retail goods and personal services are at or below what
their frequency alone gives. The statement can be made no stronger than that, for five reasons:

1. It rests on four parcels, on three block sides.
2. It was found after the results were seen. It describes this sample. It is not a tested claim.
3. Two of the four automotive histories include rows the review questions (A8 below). With those two rows left
   out the main test gives p = 0.0768.
4. The frontage does not repeat it. Eight occupied frontage parcels have automotive use on record before 1960
   and none is automotive today.
5. On the frontage, food and drink history does line up with food and drink today (8 of 29 with a record, 0 of 9
   without). That is the sample the model was chosen on, with the team's fuller record, and it does not carry
   over to the other blocks.

## How much single parcels matter (review A4)

Each of the 52 parcels was dropped in turn and the whole test run again (10,000 shuffles each, same seed).

- p runs from 0.028 to 0.148.
- 12 of 52 drops give p below 0.05; 40 give 0.05 or more. Fourteen of the 52 are within two Monte Carlo standard
  errors (0.0022 each) of 0.05, so the count of 12 can move by a few with another seed.
- The three drops that raise p most are automotive parcels: 3427 (0.148), 2739 (0.124) and 3419 (0.096).
- With those three dropped together, p = 0.49. With all four parcels that have an automotive record dropped,
  p = 0.55.
- With 2801 dropped, p = 0.087. It is a multi-tenant shopping centre with four uses today. The review notes that
  its records before 1960 are for earlier buildings on the site. A centre like this should be treated on its
  own; here it is only dropped.

The result leans on three or four buildings. The list of all 52 parcels with their p is in the JSON.

## Empty against occupied storefronts (review A9)

The test can only use parcels that have a use today. The explorer's suggestions are for storefronts that are
empty. So the test says nothing direct about the parcels the suggestions are for. As a first check, the two
groups' records before 1960 are set side by side (frontage, all sources; 24 empty, 38 occupied, 7 houses left out):

| Measure | Empty (24) | Occupied (38) | Two-sided p | Difference it would catch 4 times in 5 (rough) |
|---|---|---|---|---|
| Share with any stated use on record | 21 of 24 (88%) | 37 of 38 (97%) | 0.30 | about 18 points |
| Mean decades with a stated use | 3.9 | 3.7 | 0.74 | about 1.5 decades |
| Mean number of use categories on record | 3.2 | 3.5 | 0.60 | about 1.4 categories |
| Mix of categories (all eight together) | | | 0.49 | |

The largest single gap is retail goods on record: 10 of 24 empty parcels (42%) against 25 of 38 occupied (66%),
p = 0.075, one of eight looks. Sixteen of the 24 empty storefronts are on three of the seven block sides.

No large difference shows. That is weak comfort. With 24 against 38 parcels the comparison can only find large
differences, as the last column says. It is a description with its sample sizes, not a test agreed in advance,
and it does not show that the model works for empty storefronts.

## What the review found and what changed

The sponsor's review of 17 November 2026 made ten findings on this folder. The checks for A3, A4, A5 and A9 were
written after the results were seen. They describe the result. They are not part of the rule.

| Finding | What we did | Where the number is |
|---|---|---|
| A1. A leak: 12 National Register summary rows, dated to the build year but stating the use as of 2013, counted as history on the other blocks | Fixed on 17 November. Both samples now leave these rows out. The first run is kept for the record. p went from 0.0228 to 0.0546 | `other_blocks`, `other_blocks_before_leak_fix` |
| A2. With the leak fixed, the rule narrowly fails | Said at the top of this page. Without low-confidence codes p = 0.0838. The review's two other ways to treat the rows are not run here | `decision`, `other_blocks_without_low_confidence` |
| A3. The signal is automotive | Reported by use, for both samples, with the plain statement above | `per_category` |
| A4. Fragile | Leave-one-parcel-out range, the named parcels dropped together, 2801 dropped, and the main test with 100,000 shuffles | `leave_one_parcel_out`, `other_blocks_more_shuffles` |
| A5. The transfer gain cannot be told apart from zero | Gain and a parcel-level bootstrap interval reported beside the log loss, with held-out AUC | `transfer_frontage_sponsor_to_other` (`gain`, `gain_ci95`, `n_boot`) |
| A6. The 52 outcome rows are not verified | **Not done.** The rows in `outcomes_other_greenmount_2026-10.csv` are AI-assisted. Two team members still need to code the 52 parcels independently and report how often they agree. The file is unchanged | none yet |
| A7. The plan is four minutes older than the results | Described as it is. The plan was committed at 20:22 local time on 26 October (`fac73ce`) and the code, outcomes and results at 20:26 (`d54d743`), in one working session. It is not an independent pre-registration. For spring: a dated plan lodged with the faculty advisor before any data is coded | `PLAN_backtest_v2.md`, note of 18 November |
| A8. Hindsight in the text that is coded | **Not fixed.** Some history rows are coded from a sentence about a later use. The fix is to code each row from the use stated at its date, which is extractor work, and then to run this test again. A rough run with the two rows the review named left out gives p = 0.0768. A third row at 3427 (id 41460, dated 1888) looks like a keyword misread and is still counted; a person should check it | `other_blocks_without_rows_named_in_a8` |
| A9. Selection: the test covers occupied parcels, the suggestions are for empty ones | Stated, and the two groups' histories compared | `selection_empty_vs_occupied` |
| A10. Stale text | This page and the plan now quote one run. The frontage sample is 38 occupied parcels. The only log loss quoted is the one the rule uses. `test_backtest.py` checks the headline numbers here against the JSON | `test_backtest.py` |

## How it was done

1. **The question.** For each parcel and each of eight kinds of use (food and drink, retail goods,
   personal services, automotive, entertainment and assembly, institutional and religious,
   office, light industry), is that use there today (yes or no)?
2. **The base model.** One intercept per kind of use. This is "guess the common uses".
3. **The history model.** The base model plus beta x log(1 + decades on record before the cut-off).
4. **The primary test.** Shuffle whole parcel histories among parcels on the same block side,
   10,000 times, and count how often the shuffled histories line up with today's uses as well as
   the real ones. Keeping block sides fixed controls for location.
5. **Where the data come from:**
   - **Other blocks, use today:** coded from the sponsor's October 2026 storefront summaries, without
     looking at history (`outcomes_other_greenmount_2026-10.csv`). The coding is AI-assisted and has not been
     checked by a person (A6).
   - **Other blocks, history:** the sponsor's curated records that state a use (the week-1 class A
     rule), coded with the extractor's rules. National Register summary rows are left out (A1).
   - **Frontage, use today:** the team's tenant list (`team/tenants/current_tenants_2026-10.csv`).

## What this does not show

- **It does not prove that history causes the use.** The same buildings suit the same uses
  (garages most of all), so history is partly a stand-in for building form.
- **It is one corridor.** The parcels are few, and the result leans on three or four of them.
- **The uses today are not verified** (A6), **and some history rows carry hindsight** (A8).
- **It does not test the explorer's suggestions.** It tests one part of them, the history signal, on parcels
  that are in use.
- **The spring validation repeats the test** on the four blind reference timelines, under a plan lodged before
  any data is coded.

## Run it

```bash
python3 team/validation/backtest.py              # about 40 seconds; writes out/backtest_v2.json
python3 -m unittest team/validation/test_backtest.py
```

## Blind reference timelines

The four blind reference timelines the plan calls for are set up in `blind_timelines/`: the parcels are drawn and each has a reading packet. The timelines themselves are not started and need a person; see `blind_timelines/README.md`.
