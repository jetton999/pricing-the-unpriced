# Validation: does a building's past predict its use today?

**Result.** On Greenmount parcels the model had not seen, the back-test **does not pass** the rule agreed with the
sponsor on 9 November 2026. The one-sided shuffle test gives **p = <!--=backtest.p_1960|p-->0.055<!--/-->** against a bar of 0.05, and
on held-out blocks the gain from history cannot be told from zero. What signal there is comes from garages. For
ordinary storefront trades (food and drink, retail goods, personal services) history adds nothing measurable beyond
how common each use is on the street: p = <!--=backtest.p_1960_storefront_trades_only|p-->0.455<!--/-->.

**The candidates themselves (<!--=retest.run_on-->29 November 2026; rerun on 15 December 2026 with 3001 and 3005 Greenmount in the study area<!--/-->).** A second test asks whether the candidates the page shows include
the use that is really there, on block sides held out. It <!--=retest.the_test-->does not show that history improves the candidates<!--/-->: <!--=retest.shown.score-->20<!--/--> of
<!--=retest.storefronts-->38<!--/--> storefronts in use with history, <!--=retest.shown.nohist-->20<!--/--> without, and
<!--=retest.shown.street-->23<!--/--> for a plain guess. The section is below.

Every number in this file is filled in from `team/NUMBERS.md`. The full tables are in `out/backtest_v2.md`, which
`backtest.py` writes on every run, and `out/backtest_v2.json` holds every run.

## What the result means for the page

The plan written for this test (`PLAN_backtest_v2.md`) says what happens if the rule fails: <!--=backtest.if_it_fails-->the money layer shows rent and revenue ranges from comparable listings only, labelled as planning figures, and nothing that ranks uses or plans by history and money together (PLAN_backtest_v2.md)<!--/-->.
The explorer follows that branch. Its rent figures come from listed rents only and are for the space, the same
whatever the use, and nothing on it ranks uses or plans by money. Whether any dollar total stays on the Block plan
page is for the team and the sponsor to decide together.

## The correction of 17 November 2026

The sponsor's review found a leak in the test on the other Greenmount blocks. The export files a National Register
summary row under a building's build year, but the row states the building's use as of 2013. The frontage sample
left such rows out; the other-blocks sample did not, so 12 of them counted as history before 1960. With the same
exclusion applied to both samples:

| | Before the fix (not valid) | After |
|---|---|---|
| Shuffle test, records up to 1960 | p = <!--=backtest.p_1960_before_leak_fix|p-->0.023<!--/--> | **p = <!--=backtest.p_1960|p-->0.055<!--/-->** |
| Food and drink: parcels with it on record before 1960, and how many have it today | <!--=backtest.by_kind.food & drink.of_which_today_before_leak_fix-->6<!--/--> of <!--=backtest.by_kind.food & drink.parcels_with_it_on_record_before_leak_fix-->19<!--/--> | <!--=backtest.by_kind.food & drink.of_which_today-->4<!--/--> of <!--=backtest.by_kind.food & drink.parcels_with_it_on_record-->16<!--/--> (base rate <!--=backtest.by_kind.food & drink.base_rate|pct-->31%<!--/-->) |
| Food and drink adds to the test statistic | <!--=backtest.by_kind.food & drink.adds_to_statistic_before_leak_fix|s2-->+0.52<!--/--> | <!--=backtest.by_kind.food & drink.adds_to_statistic|s2-->-0.50<!--/--> |
| Personal services adds | <!--=backtest.by_kind.personal services.adds_to_statistic_before_leak_fix|s2-->+1.49<!--/--> | <!--=backtest.by_kind.personal services.adds_to_statistic|s2-->+0.47<!--/--> |
| Automotive adds | <!--=backtest.by_kind.automotive.adds_to_statistic_before_leak_fix|s2-->+2.87<!--/--> | <!--=backtest.by_kind.automotive.adds_to_statistic|s2-->+2.87<!--/--> |

The "before" column reproduces the figures in the sponsor's review. Both runs are kept in the JSON (`other_blocks`
and `other_blocks_before_leak_fix`).

## The result, piece by piece (records up to 1960)

| | |
|---|---|
| Parcels, pairs of a parcel and a kind of use, pairs true today | <!--=backtest.parcels-->52<!--/-->, <!--=backtest.pairs-->416<!--/-->, <!--=backtest.pairs_true_today-->57<!--/--> |
| Shuffle test, all eight kinds of use | p = <!--=backtest.p_1960|p-->0.055<!--/--> |
| Records up to 1940 (secondary) | p = <!--=backtest.p_1940|p-->0.024<!--/--> |
| Ordinary storefront trades only | p = <!--=backtest.p_1960_storefront_trades_only|p-->0.455<!--/--> |
| Every kind except automotive | p = <!--=backtest.p_1960_without_automotive|p-->0.484<!--/--> |
| Automotive only | p = <!--=backtest.p_1960_automotive_only|p-->0.004<!--/--> |
| Automotive: parcels with it on record before 1960, and how many are automotive today | <!--=backtest.automotive.of_which_today-->4<!--/--> of <!--=backtest.automotive.parcels_with_it_on_record-->4<!--/--> (base rate <!--=backtest.automotive.base_rate|pct-->17%<!--/-->) |
| One parcel left out at a time | p from <!--=backtest.leave_one_parcel_out.min|p-->0.028<!--/--> to <!--=backtest.leave_one_parcel_out.max|p-->0.148<!--/-->; <!--=backtest.leave_one_parcel_out.below_0_05-->12<!--/--> of <!--=backtest.leave_one_parcel_out.runs-->52<!--/--> runs below 0.05 |
| Without the multi-tenant centre (<!--=backtest.multi_tenant_parcels|list-->2801<!--/--> Greenmount) | p = <!--=backtest.p_1960_without_multi_tenant|p-->0.087<!--/--> |
| History coded from linked businesses and directory lines only | p = <!--=backtest.p_1960_stated_uses_only|p-->0.086<!--/--> |
| Low-confidence codes of today's use left out | p = <!--=backtest.p_1960_without_low_confidence|p-->0.084<!--/--> |
| With a control for how much is on record at the parcel (a likelihood-ratio test, not the shuffle test) | p = <!--=backtest.p_1960_with_a_control_for_how_much_is_on_record|p-->0.114<!--/--> |
| Held-out forecast error (log loss), without and with history | <!--=backtest.held_out_log_loss.0|f4-->0.6076<!--/--> to <!--=backtest.held_out_log_loss.1|f4-->0.6059<!--/--> |
| Held-out gain per row, with a 95% interval | <!--=backtest.held_out_gain_per_row|s4-->+0.0016<!--/--> (<!--=backtest.held_out_gain_ci95.0|s4-->-0.0045<!--/--> to <!--=backtest.held_out_gain_ci95.1|s4-->+0.0082<!--/-->) |
| Held-out ranking measure (AUC), without and with history | <!--=backtest.held_out_auc.0|f3-->0.618<!--/--> to <!--=backtest.held_out_auc.1|f3-->0.624<!--/--> |
| The same measure on the data the model was fitted to. It flatters; do not quote it alone | <!--=backtest.in_sample_auc.0|f3-->0.707<!--/--> to <!--=backtest.in_sample_auc.1|f3-->0.724<!--/--> |

How to read it:

- **History predicts use where the building is specialised.** A garage stays a garage. For an ordinary storefront,
  what was there before 1960 says little about what is there now.
- **The result is fragile.** It moves across the 0.05 line when single parcels are left out.
- **The held-out gain is tiny and its interval spans zero.** The rule's second condition (a lower held-out log loss)
  is met in the letter only.
- **The 1940 cut-off gives a smaller p, but the rule names 1960** as the cut-off that decides, so 1960 is the result.
- **The held-out figures moved after 17 November** because the frontage sample changed: the corrected tenant list
  leaves <!--=backtest.frontage_storefronts_tested-->39<!--/--> storefronts in use to fit the coefficients on.

## Who the test covers

The test can only use storefronts with a business today. On this frontage that is
<!--=backtest.frontage_storefronts_tested-->39<!--/-->; the candidates on the page are for the
<!--=backtest.frontage_empty_storefronts_not_tested-->24<!--/--> that are empty. The two groups have about the same amount of
history on record before 1960 (<!--=backtest.decades_on_record_empty_against_in_use.0|f2-->6.75<!--/--> and
<!--=backtest.decades_on_record_empty_against_in_use.1|f2-->6.69<!--/--> use-decades a parcel; p =
<!--=backtest.decades_on_record_p|p-->0.986<!--/-->), and the mix of uses on record does not differ measurably (p =
<!--=backtest.mix_of_uses_on_record_empty_against_in_use.p|p-->0.214<!--/-->). That does not show the empty storefronts behave like
the ones in use; it shows only that their records look alike.

## The test of the candidates themselves (<!--=retest.run_on-->29 November 2026; rerun on 15 December 2026 with 3001 and 3005 Greenmount in the study area<!--/-->)

The back-test asks whether a use on record predicts the use today. This test asks about what the page puts in front
of a reader, as the sponsor's review asked (finding C2). The plan is `PLAN_retest_candidates.md`. It was committed
and pushed on its own before any code for the test existed, so the rows, the measures and the comparison that
decides were fixed before any result was seen.

Said accurately: the plan, the code and the first result all come from one working session on the evening of
29 November 2026, with AI assistance, and the plan was pushed less than an hour before the first result. It was not
lodged with anyone outside the team. It is a dated plan and not a pre-registration. The seed of the resampling is
not in the plan; it is the date of the run.

**How.** For each of the <!--=retest.storefronts-->38<!--/--> storefronts in use (one business in two street numbers counted once), the page hides
everything it knows about today on that storefront's block side, uses history up to 1960 only, and ranks the uses as
it would for an empty storefront. The ranking is then compared with the kind of use that is really there. The
<!--=retest.block_sides-->7<!--/--> block sides are held out one at a time.

**Result. The test <!--=retest.the_test-->does not show that history improves the candidates<!--/-->.** The use today is among the three candidates the panel would show at
<!--=retest.shown.score-->20<!--/--> of <!--=retest.storefronts-->38<!--/--> storefronts with history and at <!--=retest.shown.nohist-->20<!--/--> without: a difference of
<!--=retest.score_against_no_history.shown.difference|pts-->0<!--/--> points (95% interval <!--=retest.score_against_no_history.shown.interval_95.0|pts-->-23<!--/--> to <!--=retest.score_against_no_history.shown.interval_95.1|pts-->+16<!--/-->). The interval <!--=retest.the_interval_of_the_deciding_comparison-->includes zero<!--/-->. On the same measure a
plain guess, the three most common kinds of use on the other block sides, <!--=retest.a_plain_guess_against_the_score-->is not clearly better or worse than<!--/-->
the score: <!--=retest.shown.street-->23<!--/--> of <!--=retest.storefronts-->38<!--/-->, which puts the score at <!--=retest.score_against_common_on_the_street.shown.difference|pts-->-8<!--/--> points (95% interval <!--=retest.score_against_common_on_the_street.shown.interval_95.0|pts-->-30<!--/--> to <!--=retest.score_against_common_on_the_street.shown.interval_95.1|pts-->+14<!--/-->) against it.

| Ranking | Use today is among the three shown | Use today is the top candidate | Rank measure, 0 to 1 |
|---|---|---|---|
| <!--=retest.row_names.score-->The score, history up to 1960<!--/--> (the row under test) | <!--=retest.shown.score-->20<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.top.score-->12<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.rank.score|f2-->0.56<!--/--> |
| <!--=retest.row_names.nohist-->The same score with no history<!--/--> | <!--=retest.shown.nohist-->20<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.top.nohist-->8<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.rank.nohist|f2-->0.46<!--/--> |
| <!--=retest.row_names.street-->What is common on the street<!--/--> | <!--=retest.shown.street-->23<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.top.street-->19<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.rank.street|f2-->0.64<!--/--> |
| <!--=retest.row_names.nov9-->The score with the weights agreed on 9 November<!--/--> | <!--=retest.shown.nov9-->21<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.top.nov9-->10<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.rank.nov9|f2-->0.52<!--/--> |
| <!--=retest.row_names.h40-->The score, history up to 1940<!--/--> | <!--=retest.shown.h40-->20<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.top.h40-->12<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.rank.h40|f2-->0.54<!--/--> |
| <!--=retest.row_names.all-->The score, every history record<!--/--> (an upper bound: a recent record can describe today's business) | <!--=retest.shown.all-->20<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.top.all-->12<!--/--> of <!--=retest.storefronts-->38<!--/--> | <!--=retest.rank.all|f2-->0.56<!--/--> |

| Comparison | Among the three shown (decides) | Top candidate | Rank measure |
|---|---|---|---|
| The score against the same score with no history | <!--=retest.score_against_no_history.shown.difference|pts-->0<!--/--> points (95% interval <!--=retest.score_against_no_history.shown.interval_95.0|pts-->-23<!--/--> to <!--=retest.score_against_no_history.shown.interval_95.1|pts-->+16<!--/-->) | <!--=retest.score_against_no_history.top.difference|pts-->+11<!--/--> points (95% interval <!--=retest.score_against_no_history.top.interval_95.0|pts-->-7<!--/--> to <!--=retest.score_against_no_history.top.interval_95.1|pts-->+28<!--/-->) | <!--=retest.score_against_no_history.rank.difference|s2-->+0.09<!--/--> (95% interval <!--=retest.score_against_no_history.rank.interval_95.0|s2-->-0.03<!--/--> to <!--=retest.score_against_no_history.rank.interval_95.1|s2-->+0.19<!--/-->) |
| The score against what is common on the street | <!--=retest.score_against_common_on_the_street.shown.difference|pts-->-8<!--/--> points (95% interval <!--=retest.score_against_common_on_the_street.shown.interval_95.0|pts-->-30<!--/--> to <!--=retest.score_against_common_on_the_street.shown.interval_95.1|pts-->+14<!--/-->) | <!--=retest.score_against_common_on_the_street.top.difference|pts-->-18<!--/--> points (95% interval <!--=retest.score_against_common_on_the_street.top.interval_95.0|pts-->-41<!--/--> to <!--=retest.score_against_common_on_the_street.top.interval_95.1|pts-->-2<!--/-->) | <!--=retest.score_against_common_on_the_street.rank.difference|s2-->-0.08<!--/--> (95% interval <!--=retest.score_against_common_on_the_street.rank.interval_95.0|s2-->-0.25<!--/--> to <!--=retest.score_against_common_on_the_street.rank.interval_95.1|s2-->+0.05<!--/-->) |

How to read it:

- **The deciding comparison was fixed in the plan:** the first measure, the first row against the second. With
  history only, <!--=retest.score_against_no_history.shown.only_the_first_hits-->4<!--/--> storefronts hit where the ranking without history misses, and
  <!--=retest.score_against_no_history.shown.only_the_second_hits-->4<!--/--> the other way round. With each block side left out in turn the difference runs
  from <!--=retest.score_against_no_history.shown.with_one_block_side_left_out.0|pts-->-7<!--/--> to <!--=retest.score_against_no_history.shown.with_one_block_side_left_out.1|pts-->+6<!--/--> points.
- **The intervals are rough.** They come from resampling the <!--=retest.block_sides-->7<!--/--> block sides
  <!--=retest.draws-->10,000<!--/--> times with a fixed seed, and <!--=retest.block_sides-->7<!--/--> groups are few.
- **The test rewards what is common.** The use today is what survived, and retail goods is on
  <!--=retest.by_kind_of_use_today.retail goods.storefronts-->19<!--/--> of the <!--=retest.storefronts-->38<!--/--> storefronts. The room-on-the-block input lowers
  the score of a kind of use that is already common, on purpose, so the score can miss the use today for a reason it
  intends. The plan said so in advance. It does not make the result a pass.
- **By kind of use today** (among the three shown: with history, without, by what is common): retail goods
  <!--=retest.by_kind_of_use_today.retail goods.score-->11<!--/-->, <!--=retest.by_kind_of_use_today.retail goods.nohist-->9<!--/--> and
  <!--=retest.by_kind_of_use_today.retail goods.street-->19<!--/--> of <!--=retest.by_kind_of_use_today.retail goods.storefronts-->19<!--/-->; food and drink
  <!--=retest.by_kind_of_use_today.food & drink.score-->8<!--/-->, <!--=retest.by_kind_of_use_today.food & drink.nohist-->8<!--/--> and
  <!--=retest.by_kind_of_use_today.food & drink.street-->4<!--/--> of <!--=retest.by_kind_of_use_today.food & drink.storefronts-->8<!--/-->; office
  <!--=retest.by_kind_of_use_today.office.score-->1<!--/-->, <!--=retest.by_kind_of_use_today.office.nohist-->0<!--/--> and
  <!--=retest.by_kind_of_use_today.office.street-->0<!--/--> of <!--=retest.by_kind_of_use_today.office.storefronts-->5<!--/-->; personal services
  <!--=retest.by_kind_of_use_today.personal services.score-->3<!--/-->, <!--=retest.by_kind_of_use_today.personal services.nohist-->6<!--/--> and
  <!--=retest.by_kind_of_use_today.personal services.street-->3<!--/--> of <!--=retest.by_kind_of_use_today.personal services.storefronts-->6<!--/-->;
  an institution
  <!--=retest.by_kind_of_use_today.institutional & religious.score-->0<!--/-->, <!--=retest.by_kind_of_use_today.institutional & religious.nohist-->0<!--/--> and
  <!--=retest.by_kind_of_use_today.institutional & religious.street-->0<!--/--> of <!--=retest.by_kind_of_use_today.institutional & religious.storefronts-->3<!--/-->. A storefront with two kinds of use is counted under both.
  Descriptive only; the groups are small.
- **It covers storefronts in use only.** The candidates are for the <!--=frontage.empty-->24<!--/--> that are empty, which
  cannot be tested this way.

The page computes the test, because the score lives in its script; `page_numbers.py` saves what it reports, and the
storefront-by-storefront table is on the Evidence tab and in `team/explorer/out/page_numbers.json`. The table gives
the position of the use that is there and names no other use for a building in use. `test_retest_candidates.py`
rebuilds, with separate code, which storefronts are tested, the history cut at each year, the whole "common on the
street" row, every total and every interval.

### The rerun of 15 December 2026: two parcels joined the study area

On 7 December 2026 the sponsor asked for 3001 and 3005 Greenmount to join the study area, and they were added on
15 December. 3001 is a parking lot, so it is not a storefront. 3005 is a laundromat in use, so the test gained one
storefront. Nothing about the test changed between the two runs: the plan, the code, the measures and the seed are
the same. Both results are kept; the first is the tree at commit `900ca1c`.

| | 29 November 2026 (<!--=before_the_study_area_grew.parcels-->69<!--/--> parcels) | 15 December 2026 (<!--=frontage.parcels-->71<!--/--> parcels) |
|---|---|---|
| Storefronts in use tested | <!--=before_the_study_area_grew.retest.storefronts-->37<!--/--> | <!--=retest.storefronts-->38<!--/--> |
| Use today among the three shown: the score, history up to 1960 | <!--=before_the_study_area_grew.retest.shown.score-->20<!--/--> | <!--=retest.shown.score-->20<!--/--> |
| The same score with no history | <!--=before_the_study_area_grew.retest.shown.nohist-->17<!--/--> | <!--=retest.shown.nohist-->20<!--/--> |
| What is common on the street | <!--=before_the_study_area_grew.retest.shown.street-->27<!--/--> | <!--=retest.shown.street-->23<!--/--> |
| The score against the same score with no history | <!--=before_the_study_area_grew.retest.score_against_no_history.difference|pts-->+8<!--/--> points (<!--=before_the_study_area_grew.retest.score_against_no_history.interval_95.0|pts-->-16<!--/--> to <!--=before_the_study_area_grew.retest.score_against_no_history.interval_95.1|pts-->+24<!--/-->) | <!--=retest.score_against_no_history.shown.difference|pts-->0<!--/--> points (<!--=retest.score_against_no_history.shown.interval_95.0|pts-->-23<!--/--> to <!--=retest.score_against_no_history.shown.interval_95.1|pts-->+16<!--/-->) |
| The score against what is common on the street | <!--=before_the_study_area_grew.retest.score_against_common_on_the_street.difference|pts-->-19<!--/--> points (<!--=before_the_study_area_grew.retest.score_against_common_on_the_street.interval_95.0|pts-->-31<!--/--> to <!--=before_the_study_area_grew.retest.score_against_common_on_the_street.interval_95.1|pts-->-8<!--/-->) | <!--=retest.score_against_common_on_the_street.shown.difference|pts-->-8<!--/--> points (<!--=retest.score_against_common_on_the_street.shown.interval_95.0|pts-->-30<!--/--> to <!--=retest.score_against_common_on_the_street.shown.interval_95.1|pts-->+14<!--/-->) |
| Back-test: shuffle test, records up to 1960 | p = <!--=before_the_study_area_grew.backtest.p_1960|p-->0.055<!--/--> | p = <!--=backtest.p_1960|p-->0.055<!--/--> |
| Back-test: held-out gain per row | <!--=before_the_study_area_grew.backtest.held_out_gain_per_row|s4-->+0.0020<!--/--> (<!--=before_the_study_area_grew.backtest.held_out_gain_ci95.0|s4-->-0.0043<!--/--> to <!--=before_the_study_area_grew.backtest.held_out_gain_ci95.1|s4-->+0.0088<!--/-->) | <!--=backtest.held_out_gain_per_row|s4-->+0.0016<!--/--> (<!--=backtest.held_out_gain_ci95.0|s4-->-0.0045<!--/--> to <!--=backtest.held_out_gain_ci95.1|s4-->+0.0082<!--/-->) |

How to read the change:

- **The deciding comparison gives the same answer.** In both runs the interval for the score against the same score
  with no history includes zero. Neither run shows that history improves the candidates.
- **The plain guess is no longer clearly ahead.** With one block side held out, food and drink and personal services
  had tied for third place among the most common uses on the other block sides, and the tie went to food and drink
  on alphabetical order. One more personal-services business broke the tie the other way, and four food-and-drink
  storefronts on that block side stopped counting as hits.
- **The score with no history moved** because it still reads today's counts on the other block sides and the
  corridor's record, and the two new parcels changed both.
- **The back-test's shuffle test did not move.** It runs on the 52 parcels outside the frontage. Its held-out figures
  moved a little, because that model is fitted on the frontage storefronts in use, which gained one.
- **What this says about the test.** One added storefront moved two of its three rows by three or four storefronts.
  At this sample size the re-test is that sensitive, and "a plain guess beats the score" should not be claimed from it.

## What is not tested yet

- **The candidates for the empty storefronts.** The test above can only use storefronts with a business today.
  Whether a candidate would last at an empty storefront is not something these data can show.
- **The other inputs one by one.** The test compares the score with and without history. It does not test the room
  on the block, size or neighbour inputs separately.
- **The first back-test** (hit or miss, frontage, records up to 1960) scored
  <!--=backtest.first_back_test_1960.hit-->21<!--/--> of <!--=backtest.first_back_test_1960.of-->36<!--/-->, against
  <!--=backtest.first_back_test_1960.plain_guess-->22<!--/--> for a plain guess. It does not beat the guess.

## What a person still has to check

- **The uses today on the other blocks.** All <!--=backtest.outcome_rows-->52<!--/--> rows of
  `outcomes_other_greenmount_2026-10.csv` were coded with AI assistance from the sponsor's storefront summaries,
  without looking at history; a person has checked <!--=backtest.outcome_rows_checked_by_a_person-->0<!--/-->. With so few pairs
  carrying the result, one coding error can change it. `two_coder/` has the sheets for two team members to code
  them independently and a script that reports their agreement.
- **The history codes.** The extractor codes the sponsor's narrative records by keyword, and the review found errors
  in a sample. The run on linked businesses and directory lines only (above) is a partial check. `two_coder/` also
  draws 200 history records for the same two-coder check.
- **The four blind reference timelines** (`blind_timelines/`): the parcels are drawn and each has a reading packet.
  The timelines need a person outside the team and are not started.

## How the plan was written, said accurately

The analysis plan was committed four minutes before the first results, in the same working session
(`PLAN_backtest_v2.md`). It names the cut-off, the test and the rule, but the plan, the coded outcomes and the first
results all come from one working session, so it is not an independent pre-registration. For the spring test the plan will be lodged with the faculty advisor, by dated email,
before any data is coded.

## How it was done

1. **The question.** For each parcel and each of eight kinds of use, is that use there today (yes or no)?
2. **The base model.** One intercept per kind of use: "guess the common uses".
3. **The history model.** The base model plus a coefficient on log(1 + decades on record before the cut-off).
4. **The primary test.** Shuffle whole parcel histories among parcels on the same block side, 10,000 times, and
   count how often the shuffled histories line up with today's uses as well as the real ones. Keeping block sides
   fixed controls for location.
5. **The held-out check.** Coefficients fitted on this frontage are applied without refitting to the other blocks.
   The interval for the gain comes from resampling parcels.
6. **Where the data come from.** Use today on the other blocks: the sponsor's October 2026 storefront summaries.
   History on the other blocks: the sponsor's curated records that state a use, coded with the extractor's rules,
   without the National Register summary rows. Use today on the frontage: the tenant list.

## What this does not show

- **It does not show that history causes the use.** The same buildings suit the same uses, so history partly stands
  in for building form.
- **It is one corridor,** and the parcels are few.
- **A result that does not pass is weak evidence of no effect.** The other blocks have thinner records than the
  frontage.

## Run it

```bash
python3 team/validation/backtest.py              # about a minute; writes out/backtest_v2.json and out/backtest_v2.md
python3 -m unittest team/validation/test_backtest.py
python3 -m unittest team/validation/test_retest_candidates.py    # after build_explorer.py and page_numbers.py
```
