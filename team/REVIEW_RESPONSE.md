# Response to the sponsor's review of 17 November 2026

Finding by finding: what was done, where to see it, and what is still open. Written on 21 November 2026 for the
branch `team/week7-review-fixes` and updated on 24 November 2026 for `team/week8-explorer-comps-review` (rows C1, C2,
C4, D2 and D3) and on 15 December 2026 for `team/week10-study-area-3001-3005`, after the sponsor's answers of
7 December (rows A2, C1 and C3). Every number is filled in from `team/NUMBERS.md`.

**Status words.** *Done*: changed and covered by a test. *Partly*: the page or the report now says it; the cause is
not fixed. *Open*: not started, with who has to do it. Work that only a person can do (checking, signing, coding by
two people, reading a source) is marked *People*.

## In short

- **Done:** the back-test leak and everything that reports the test (A1 to A5, A9, A10, C7); the empty list, houses
  and one business counted once (C3); ground floors and the low case first (C4); no recommendation and no dollars on
  a building in use (C5); the rule cited to the plan (C6); the rent engine on one basis with no ranking by money
  (D1, D3, D6); the private step and the statements about the sponsor (F1 to F3); one generated numbers file that
  the documents quote (E6, C8).
- **Partly:** the default weights now leave out community and precedents, which the sponsor confirmed on 7 December 2026,
  and a cafe is still the top candidate on about half of the storefronts (C1); history without today's tenant is
  in, and the test of the candidates themselves is done but <!--=retest.the_test-->does not show that history improves the candidates<!--/--> (C2); the evidence grade shows which candidates rest on inferred
  placements, but the extractor still makes them (B1 to B3); the stale counts in the extractor README are listed, not
  yet changed (B7).
- **Open, people:** every human check (A6, B6, D4, D5, F4, E7): <!--=human_checks.checked_by_lines_signed-->0<!--/--> of
  <!--=human_checks.checked_by_lines-->8<!--/--> "Checked by" lines are signed,
  <!--=human_checks.outcome_rows_checked_by_a_person-->0<!--/--> of <!--=human_checks.outcome_rows-->52<!--/--> outcome rows and
  <!--=human_checks.comps_library_rows_checked_by_a_person-->0<!--/--> of <!--=human_checks.comps_library_rows-->318<!--/--> library rows are
  checked, and <!--=human_checks.blind_timelines_built-->0<!--/--> of <!--=human_checks.blind_timelines_needed-->4<!--/--> blind timelines are
  built. The sheets and scripts for that week are in place.
- **Open, extractor:** the address table, the coding of narrative records, the definition of "proven", the crosswalk
  and the silent drops (B1 to B5, A8).
- **Open, literature review:** E1 to E5. Its quoted back-test result is the one from before the leak was fixed.

## A. Validation

| # | Finding | Status | What was done, and where |
|---|---|---|---|
| A1 | Leak: National Register summary rows counted as history on the other blocks | Done | The same exclusion on both samples. p = <!--=backtest.p_1960|p-->0.055<!--/--> after, <!--=backtest.p_1960_before_leak_fix|p-->0.023<!--/--> before; both runs are kept. A test fails if such a row reaches either sample. `team/validation/backtest.py`, `test_backtest.py` |
| A2 | With the leak fixed the rule fails | Done; one decision open | Every document and the page say "does not pass". The page follows the failure branch written in the plan: rent from listed rents only, for the space, and nothing ranked by money. **Decided by the sponsor on 7 December 2026:** the Block plan shows the low case only, labelled "from asking rents"; the middle and high cases are on the Money page |
| A3 | The signal is automotive | Done | Results by kind of use: ordinary storefront trades p = <!--=backtest.p_1960_storefront_trades_only|p-->0.455<!--/-->, every kind except automotive <!--=backtest.p_1960_without_automotive|p-->0.484<!--/-->, automotive only <!--=backtest.p_1960_automotive_only|p-->0.004<!--/-->. `team/validation/out/backtest_v2.md`, the page's Evidence tab |
| A4 | Fragile; multi-tenant centre | Done | One parcel left out at a time: p from <!--=backtest.leave_one_parcel_out.min|p-->0.028<!--/--> to <!--=backtest.leave_one_parcel_out.max|p-->0.148<!--/-->. Without <!--=backtest.multi_tenant_parcels|list-->2801<!--/--> Greenmount: <!--=backtest.p_1960_without_multi_tenant|p-->0.087<!--/--> |
| A5 | Transfer gain not distinguishable from zero | Done | Gain <!--=backtest.held_out_gain_per_row|s4-->+0.0016<!--/--> a row, 95% interval <!--=backtest.held_out_gain_ci95.0|s4-->-0.0045<!--/--> to <!--=backtest.held_out_gain_ci95.1|s4-->+0.0082<!--/-->; held-out AUC <!--=backtest.held_out_auc.0|f3-->0.618<!--/--> to <!--=backtest.held_out_auc.1|f3-->0.624<!--/-->, quoted beside the log loss wherever the result appears |
| A6 | Outcomes unverified | Open, people | `team/validation/two_coder/` has a blank sheet per coder for the <!--=backtest.outcome_rows-->52<!--/--> parcels, a script that reports agreement and Cohen's kappa, and a way to rerun the back-test on the agreed codes |
| A7 | The plan is four minutes older than the results | Done for the fall; open for spring | `PLAN_backtest_v2.md` and `README.md` now say so. Spring: lodge the plan with the faculty advisor by dated email before any data is coded |
| A8 | Hindsight in the text being classified | Partly | A run that codes history from linked businesses and directory lines only: p = <!--=backtest.p_1960_stated_uses_only|p-->0.086<!--/-->. The keyword rules are unchanged (see B2) |
| A9 | Selection: the test covers storefronts in use, the plan is for empty ones | Done | Stated wherever the test is reported. The two groups' records before 1960 are compared in `out/backtest_v2.md` |
| A10 | Stale results file; "awaits sign-off"; two different log-loss figures | Done | Regenerated; one figure per quantity, from `team/NUMBERS.md` |

## B. Historical-evidence pipeline

The extractor's method is unchanged in this branch. What changed is what the page does with its output.

| # | Finding | Status | What was done, and where |
|---|---|---|---|
| B1 | The next-parcel rule credits other buildings' histories | Partly. Open, extractor | <!--=evidence.placed_by_the_next_parcel-->696<!--/--> history rows (<!--=evidence.share_placed_by_the_next_parcel|pct-->21%<!--/-->) are placed this way. Each candidate on the page now shows how many of its records name the address and how many were placed by inference, and a candidate that rests on inference only is graded so. The reviewed address table is not built |
| B2 | Keyword coding of narrative summaries | Open, extractor and people | `team/validation/two_coder/` draws 200 coded history records (100 from the sponsor's records) for two people to code. The rules are unchanged |
| B3 | "Proven" is too easy to earn | Partly | The page says "on record", and grades each use by the review's definition (two independent kinds of source, a stated address, a named trade, the standing building): <!--=evidence.of_which_two_kinds_of_source_at_the_address-->90<!--/--> of <!--=evidence.uses_on_record_parcel_by_kind-->235<!--/--> uses on record meet it. The ranking with only those records is in the table on the Evidence tab. The extractor's own rule is unchanged |
| B4 | Crosswalk errors | Open, extractor | |
| B5 | Silent drops | Open, extractor | |
| B6 | Circular validation; 96% and 91% quoted | Partly. Open, people | The page and the model card lead with the independent figure: <!--=evidence.extractor_against_hand_timelines.independent.recall-->28<!--/-->% (<!--=evidence.extractor_against_hand_timelines.independent.found-->9<!--/--> of <!--=evidence.extractor_against_hand_timelines.independent.rows-->32<!--/-->). The two-coder gold set is ready to be coded |
| B7 | Stale READMEs | Partly | `team/NUMBERS.md` lists each count in the extractor README that differs from the data today, and a test keeps that list current. The README is its author's file, so it is not changed here |
| B8 | 3001 and 3005 missing; prototype has no banner | Partly | The page's known limits list every Greenmount parcel in the export between 2900 and 3299 that it leaves out, with 3001 and 3005 named. **Open:** a "superseded" banner on `team/prototype_v0/README.md`, which is its author's file; and confirming with the sponsor whether 3001 and 3005 belong |

## C. Explorer and scoring model

| # | Finding | Status | What was done, and where |
|---|---|---|---|
| C1 | Cafe prior | Done; the sponsor confirmed the default on 7 December 2026 | Since <!--=score.default_since-->24 November 2026<!--/--> community and precedents carry no weight by default, because neither is sourced building by building; the other four keep the proportions agreed on 9 November (<!--=score.default_weights.h-->44<!--/--> / <!--=score.default_weights.s-->25<!--/--> / <!--=score.default_weights.f-->19<!--/--> / <!--=score.default_weights.a-->12<!--/-->). A cafe is the top candidate on <!--=score.top_candidate_is_a_cafe.of_storefronts-->29<!--/--> of <!--=frontage.storefronts-->63<!--/--> storefronts (<!--=score.with_the_weights_agreed_9_nov.cafe_top-->44<!--/--> with the weights of 9 November; the top candidate differs on <!--=score.with_the_weights_agreed_9_nov.top_candidate_changes-->21<!--/-->), and starts <!--=score.cafe_head_start_over_a_shop_with_no_record.default-->6<!--/--> points ahead of a shop at a building with no record instead of <!--=score.cafe_head_start_over_a_shop_with_no_record.agreed_9_nov-->14<!--/-->. Every score is shown with its lift over such a building. The set of 9 November is a preset, and the Evidence tab shows both rankings. **Confirmed by the sponsor on 7 December 2026:** the default stays, with the set of 9 November as a preset. **Not fixed:** with the heritage weight at zero the top candidate changes on <!--=score.if_heritage_weight_is_zero.top_candidate_changes-->47<!--/--> storefronts, so the ranking rests on the history input, which C2 has still to test |
| C2 | Today's tenant counts as heritage | Done; the re-test is done and does not favour the candidates | The 2026 tenant check no longer feeds the heritage score; the top candidate changed on <!--=score.with_todays_tenant_as_history.top_candidate_changes-->4<!--/--> storefronts. A test fails if it returns. Since 24 November the history input also counts independent kinds of source, as the evidence grade does, so a sponsor's copy of a directory is no longer a second source. **The re-test (<!--=retest.run_on-->29 November 2026; rerun on 15 December 2026 with 3001 and 3005 Greenmount in the study area<!--/-->; plan pushed before the code, in the same working session, `team/validation/PLAN_retest_candidates.md`):** <!--=retest.storefronts-->38<!--/--> storefronts in use, one block side held out at a time, history up to 1960. The test <!--=retest.the_test-->does not show that history improves the candidates<!--/-->: the use today is among the three candidates at <!--=retest.shown.score-->20<!--/--> of <!--=retest.storefronts-->38<!--/--> with history and <!--=retest.shown.nohist-->20<!--/--> without: <!--=retest.score_against_no_history.shown.difference|pts-->0<!--/--> points (95% interval <!--=retest.score_against_no_history.shown.interval_95.0|pts-->-23<!--/--> to <!--=retest.score_against_no_history.shown.interval_95.1|pts-->+16<!--/-->). A plain guess, the three most common kinds of use on the other block sides, <!--=retest.a_plain_guess_against_the_score-->is not clearly better or worse than<!--/--> the score: <!--=retest.shown.street-->23<!--/--> of <!--=retest.storefronts-->38<!--/-->. All six rows and three measures are on the Evidence tab and in `team/validation/README.md`. **Open:** what follows from it is for the team and the sponsor to decide |
| C3 | Vacancy list | Done | <!--=frontage.empty-->24<!--/--> empty, from the tenant list, which follows the sponsor's audit. <!--=frontage.houses-->7<!--/--> houses are left out of the plan, and so is the parking lot at 3001, which joined the study area with 3005 on 15 December 2026. One business in two street numbers counts once. Each in-use row says how the list knows it: <!--=frontage.in_use_named_from_a_search_listing_only-->15<!--/--> of <!--=frontage.in_use-->39<!--/--> rest on a search listing only |
| C4 | Rent total used whole-building area | Done as an estimate; measuring is open | Ground floor estimated from building outlines: <!--=plan.ground_floor_sq_ft-->57,133<!--/--> sq ft for the <!--=plan.sheets-->24<!--/--> empty storefronts (the whole buildings are <!--=plan.whole_building_sq_ft-->82,606<!--/-->). The low case leads: <!--=plan.space_rent_low|usd-->$538,200<!--/--> a year, <!--=plan.space_rent_mid|usd-->$937,600<!--/--> in the middle. <!--=plan.to_measure-->3<!--/--> ground floors are marked "measure first". Since 24 November the size input of the score reads the same ground-floor estimate and no longer the whole building; the top candidate changed on <!--=score.with_the_whole_building_as_the_size.top_candidate_changes-->6<!--/--> storefronts (<!--=score.with_the_whole_building_as_the_size.of_empty-->4<!--/--> empty) |
| C5 | Rent-pressure flag cannot fire; replacement uses with dollars on occupied buildings | Done | A watch that fires where the plan fills three or more storefronts on a block side (<!--=plan.pressure.block_sides-->4<!--/--> block sides, <!--=plan.pressure.businesses-->12<!--/--> businesses today). A building in use shows no recommendation and no rent; a browser test opens every such panel |
| C6 | Legal rule stated as fact | Done; one reading open | Cited to the plan (Ordinance 1029 of 24 May 1979, Amendment No. 2 of 4 December 1995), with no attribution to the sponsor and "not legal advice" on every panel. **People:** open the plan once and confirm the page numbers |
| C7 | Back-test shown selectively | Done | Held-out figures lead; the in-sample figure is labelled as flattering; the first back-test is described as it is (<!--=backtest.first_back_test_1960.hit-->21<!--/--> of <!--=backtest.first_back_test_1960.of-->36<!--/--> against <!--=backtest.first_back_test_1960.plain_guess-->22<!--/-->) |
| C8 | Stale documents | Done; signing is open | Rewritten, with every figure filled in from `team/NUMBERS.md` |
| C9 | Tests cover sourcing only; jargon | Done | `test_page_rules.py` and `test_page_browser.py` cover the score, the plan, the empty list, names and the sponsor terms. Lease jargon is replaced by "before taxes and insurance"; "log loss" and "AUC" appear only beside a plain description |

## D. Comps engine

| # | Finding | Status | What was done, and where |
|---|---|---|---|
| D1 | The money ranking is an artifact | Done | Engine v2: one basis for every figure (listed rents), the sales check as a flag with three answers, and nothing ranked by money. `team/comps/MODEL_CARD.md` |
| D2 | Thin local evidence | Partly. Open, people | The rule order is fixed and the two Greenmount rents in place are read (R-080, R-081): <!--=comps.waverly.rows-->6<!--/--> Waverly rows. Rents by phone are planned for spring. Since 24 November a use with one or two listings says beside its rent how much of its gap from the city's mean is kept, and the model card compares the estimator with five others on the held-out listings |
| D3 | "Percentiles" that are not | Done | Labelled low, mid and high scenarios; no probability. Since 24 November the page says, beside the check for a shop and for services, that the sales figure is Census receipts per business divided by a floor area the team assumed, and up to what size the answer holds (<!--=comps.sales_check_floor_area.shop.covers_up_to_sq_ft-->3,050<!--/--> sq ft for a shop, <!--=comps.sales_check_floor_area.services.covers_up_to_sq_ft-->1,530<!--/--> for services) |
| D4 | R-004 | Open, people | Flagged in the library, and the model card shows what rests on it. A person re-reads the listing |
| D5 | No verification on record | Open, people | `verified_by` and `verified_on` columns added to the three library files; <!--=comps.library_rows_checked_by_a_person-->0<!--/--> of <!--=comps.library_rows-->318<!--/--> filled |
| D6 | BENCH strings; unexplained sigma | Done | Both removed |

## E. Written work

| # | Finding | Status | What was done, and where |
|---|---|---|---|
| E1 to E5 | The literature review | Open, review owner | Version 2.1 is in the repo. It still quotes the back-test from before the leak was fixed and describes the withdrawn "supportable rent"; the corrected figures are in `team/NUMBERS.md` |
| E6 | Inconsistent numbers across documents | Done | `team/NUMBERS.md` and `team/numbers_of_record.json`, generated. Documents quote them through markers that the script fills, and a test fails when one is stale |
| E7 | No progress-report material in the repo | Open, team | |

## F. Public repo and the client agreement

| # | Finding | Status | What was done, and where |
|---|---|---|---|
| F1 | The private step for sales data | Done; one answer owed | The step and every mention are removed from the team's files. **The team still owes the sponsor the answer to its question** whether any such file was ever received |
| F2 | Statements about the sponsor | Done | The eleven places listed in the review are changed and the page rebuilt. A test searches the team's files and the built page for the phrases, by hash |
| F3 | A phrase about one apartment's tenant | Done | Removed from the library row |
| F4 | Team review of AI-collected content | Open, people | The verification week: `team/validation/two_coder/`, `team/validation/blind_timelines/`, the `verified_by` columns and the "Checked by" lines |

## What is on the sponsor

The review lists what the export cannot give yet. Three of those shape this branch: the export has whole-building
floor area only (so ground floors are estimates), National Register rows are filed under the build year (so they are
left out of the test), and the empty list is the sponsor's audit (so the page follows it and lets a reader change
it).
