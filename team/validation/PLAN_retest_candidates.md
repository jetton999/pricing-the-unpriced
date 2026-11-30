# Plan: a test of the candidates themselves (written 29 November 2026, before the test code)

The sponsor's review of 17 November 2026 (finding C2, and the plan for 30 November to 6 December) asks the team to
test the recommendation itself on held-out block sides, against a baseline with no history, with intervals. The
back-test in this folder asks a narrower question (does a use on record predict the use today?) and does not test
what the page puts in front of a reader.

**What this document is.** A plan written and committed before any code for this test existed. It was pushed to
GitHub on its own first, so the time is on record there. It was not lodged with anyone outside the team, so it is a
dated plan and not a pre-registration. It was written with AI assistance (Claude).

## The question

For a storefront whose use today is known, hide everything the page knows about today on its block side. Do the
candidates the page would then show include the kind of use that is really there? And do they include it more often
with the history input than without it?

## What had been seen when this was written

- **Seen.** The tenant list: 38 storefronts in use on the frontage, of which 20 have retail goods, 8 food and drink,
  5 an office, 5 personal services and 3 an institution (two storefronts have two kinds). The back-test results
  (p = 0.055; the first back-test's 21 of 35 against 22 for a plain guess). The page's top candidates and the table
  of what moves them.
- **Not seen.** Any comparison of the page's candidates with the use today, with or without a block side held out.
  No number this plan asks for had been computed.

## Data

- **Storefronts tested.** Every frontage storefront in use on the tenant list (`team/tenants/current_tenants_2026-10.csv`),
  one business in two street numbers counted once: 37. Houses and the 24 empty storefronts cannot be tested, because
  they have no use today to compare with.
- **The outcome.** The kinds of use at the storefront today, from the tenant list. A storefront can have more than
  one; a match with any of them counts.
- **Held out.** The seven block sides, one at a time. For the block side held out, every parcel on it is treated as
  of unknown use today: its businesses leave the counts behind the room-on-the-block input, and they are unknown as
  neighbours. Uses today on the other six block sides stay.
- **History.** Records dated up to 1960 only, so that no record can describe the business that is there now. The
  2026 tenant check is not history. The sponsor's summary rows of the National Register entry, which file a 2013
  use under the build year, are left out, as in the corrected back-test. Second cut-off: 1940.

## What is compared

Each row is a way of ranking the uses for a held-out storefront.

1. **The score** as the page computes it, default weights of the branch under review (heritage 44, room 25, size
   19, neighbours 12; community and precedents 0), history up to 1960. This is the row under test.
2. **The same score with the heritage weight at zero.** The baseline with no history.
3. **What is common on the street:** kinds of use ordered by how many storefronts in use have them on the other
   six block sides (ties in alphabetical order).
4. The score with the six weights agreed on 9 November 2026, history up to 1960.
5. The score, history up to 1940.
6. The score with every history record, as the page uses them. Reported as an upper bound only: a record from
   recent years can describe the business that is there today.

## Measures

- **Shown (primary).** The use today is the kind of use of one of the three candidates the panel would show. For
  row 3, one of its three most common kinds; that row names three different kinds, while three candidates can share
  a kind, so it has an advantage on this measure.
- **Top.** The use today is the kind of use of the top candidate.
- **Rank.** One divided by the position of the use today in the list of kinds of use, in the order the ranking
  first reaches them; zero if it never appears. Averaged over storefronts.

## The comparison that decides, and its interval

**Shown, row 1 minus row 2**: the share of the 37 storefronts whose use today is among the three candidates, with
history and without. The interval is from resampling the seven block sides with replacement 10,000 times with a
fixed seed (2.5th to 97.5th percentile). Seven groups are few, so the range of the difference with each block side
left out in turn is reported beside it, and the number of storefronts where one row hits and the other misses.

The same difference and interval are reported for row 1 against row 3, and for Top and Rank, as secondary results.
A table by kind of use today is descriptive only.

## What the page will say

- **The whole interval is above zero:** on held-out block sides, the candidates include today's use more often with
  history than without.
- **The interval includes zero:** the test does not show that history improves the candidates. The page says so on
  the Evidence tab beside the back-test, and keeps showing candidates as a list with evidence grades, not as a
  recommendation.
- **The whole interval is below zero:** on this measure history made the candidates worse, and the page says that.

Whatever the result, every row and measure above is reported, with the storefront-by-storefront table.

## Limits known in advance

- **What it rewards.** The use today is what survived, and retail is on more than half of the storefronts in use.
  The room-on-the-block input lowers the score of a kind of use that is already common, on purpose. A ranking can
  therefore miss the use today for a reason the score intends. Row 3 shows how far "the most common use" alone gets.
- **Selection.** Only storefronts in use can be tested; the candidates are for the 24 that are empty.
- **Small sample.** 37 storefronts on seven block sides. The interval will be wide.
- **The records.** About one history record in five is placed by a neighbouring street number, and the coding of
  narrative records has known errors (review findings B1 and B2). Both feed every row that uses history.
- **Kinds of use are coarse.** A liquor store counts as retail goods, though a new one is barred.
- **The outcome codes** come from the tenant list, of which 15 in-use rows rest on a search listing only.
