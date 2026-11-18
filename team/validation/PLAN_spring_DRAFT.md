# Spring 2027 validation plan (DRAFT, not lodged)

**Status.** A draft written on 18 November 2026 with AI assistance, for the team to edit. It becomes the plan only
when the team has emailed it, dated, to the faculty advisor **before any new record or outcome is coded**. Until
then nothing here binds anyone, and no new data for this test should be coded. The sponsor's review of 17 November
2026 (finding A7) asked for this: the fall plan was committed four minutes before its code and results.

Lodged with: ____________________ on: __________ by: ____________________

## Why a new test

The fall test (back-test v2) does not pass the rule agreed on 9 November 2026: p = 0.055 at the 1960 cut-off.
`README.md`, "Why the test did not pass", gives the reasons. Three of them decide the design below:

- The fall sample could not tell a moderate effect from none. With the effect fitted on the frontage it would pass
  in about 4 samples in 10.
- History rows and outcomes were coded with AI assistance and not checked by two people.
- What signal there was came from car trades, found after the fact.

Running more analyses on the fall data cannot fix any of these. A new sample can.

## 1. Questions

- **H1 (the test).** A use that is on record at a building before 1960 for more decades is more likely to be there
  today than its frequency on the street predicts.
- **H2 (second, named now so it is not found later).** The effect is larger for buildings built for one purpose
  (garage or showroom, theatre, bank, church) than for ordinary storefronts. Building type is taken from the
  National Register inventory's form field, and is fixed before any outcome is coded.

## 2. Sample (the team decides the frame; these are the conditions)

- Parcels whose use today has **not** been coded or analysed by the team. The 69 frontage parcels and the 52
  other-block parcels of the fall test are used up: the model was chosen on the first, and the second has been
  looked at many ways.
- Enough parcels. From the fall diagnostics, about 150 parcels in use with records like the other blocks' give
  roughly 80% power for an effect the size of the frontage's, and about 200 for the smaller effect fitted on the
  other blocks. Deeper records on fewer parcels do the same job: the frontage has 133 building-use pairs with a
  record against 56 from sponsor records alone on the same parcels.
- The frame, the list of parcels and the count are written here before coding starts: ____________________
- No interim looks. The test is run once, when all parcels are coded.

## 3. Coding

- **History.** Each record is coded from the use it states, at the date it states. A row that states a use as of a
  later date (a summary, a nomination form, a listing) is dated to that later date. One function applies this to
  every sample.
- **Placement.** A record goes on a parcel only through the reviewed address table. Records with no reviewed
  placement are left unassigned.
- **Outcomes.** Use today comes from a walked survey, on a dated sheet, by someone who has not seen that parcel's
  history.
- **Two coders.** Two team members code history and outcomes independently. Agreement is reported for each (percent
  and Cohen's kappa, by use). Disagreements are settled by the third member before the test is run, and the
  settled file is frozen with a commit hash written here: __________
- AI may propose codes. A proposed code counts only after a team member has checked it against the source.

## 4. The test

- The same statistic as the fall test: for every parcel and use, log(1 + decades on record before the cut-off)
  times (use there today minus that use's share of parcels), summed.
- Cut-off 1960. No other cut-off decides anything.
- One-sided permutation test: whole parcel histories shuffled among parcels on the same block side, 10,000
  shuffles, seed written here before the run: __________
- **Pass:** p below 0.05. Nothing else counts as a pass.
- H2 is reported as the same test within each building type, with the difference between the two effects and a
  bootstrap interval. It is a second question, not a second chance at a pass.

## 5. Reported whatever the result

- The result of the test, the p-value, and the table of pairs by decades on record.
- By use; one parcel left out at a time; the held-out gain with its interval; agreement between the two coders.
- Every departure from this plan, with its date and reason, in a list at the end of this file.

## 6. What the result is used for

Agreed with the sponsor before the run, and written here: what a pass and what a fail mean for the dollar figures
on the explorer's plan page. ____________________

## 7. Not in this plan

The test of the tool itself (do the explorer's candidates, built only from records before the cut-off, rank today's
use higher on held-out block sides than a score with no history?) needs its own short plan, lodged the same way,
before it is run.

Checked by: ____________________ Date: __________
