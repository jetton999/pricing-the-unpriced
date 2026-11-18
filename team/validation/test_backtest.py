"""Tests for back-test v2 (standard library only):  python3 -m unittest team/validation/test_backtest.py"""
import csv
import json
import math
import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest as B  # noqa: E402


class TestStatistics(unittest.TestCase):
    def test_logit_recovers_known_coefficients(self):
        rng = random.Random(1)
        X, y = [], []
        for _ in range(4000):
            j = rng.randrange(2)
            x = rng.random() * 2
            z = (-1.0 if j == 0 else 0.5) + 0.8 * x
            X.append([1.0 if j == 0 else 0.0, 1.0 if j == 1 else 0.0, x])
            y.append(1.0 if rng.random() < 1 / (1 + math.exp(-z)) else 0.0)
        beta, _ = B.fit_logit(X, y)
        self.assertAlmostEqual(beta[0], -1.0, delta=0.15)
        self.assertAlmostEqual(beta[1], 0.5, delta=0.15)
        self.assertAlmostEqual(beta[2], 0.8, delta=0.12)

    def test_score_is_zero_when_history_is_flat(self):
        rows = [('a', 0, 1.0, 0, 1.0), ('a', 1, 1.0, 0, 0.0), ('b', 0, 1.0, 0, 0.0), ('b', 1, 1.0, 0, 1.0)]
        self.assertAlmostEqual(B.score_stat(rows, [r[2] for r in rows]), 0.0)

    def test_auc(self):
        self.assertEqual(B.auc([0.9, 0.8, 0.1], [1, 1, 0]), 1.0)
        self.assertEqual(B.auc([0.1, 0.9], [1, 0]), 0.0)
        self.assertEqual(B.auc([0.5, 0.5], [1, 0]), 0.5)

    def test_permutation_p_is_a_probability_and_repeatable(self):
        data = B.other_blocks()
        rows = B.design(data, 1960)
        p1, _ = B.permutation_p(rows, data, n=300, seed=5)
        p2, _ = B.permutation_p(rows, data, n=300, seed=5)
        self.assertEqual(p1, p2)
        self.assertTrue(0 < p1 <= 1)


class TestData(unittest.TestCase):
    def test_records_after_the_cut_are_never_used(self):
        d = B.decades([('p', 'retail goods', 1955), ('p', 'retail goods', 1961), ('p', 'office', 1990)], 1960)
        self.assertEqual(d['p']['retail goods'], {1950})
        self.assertNotIn('office', d['p'])

    def test_outcome_coding(self):
        with open(os.path.join(HERE, 'outcomes_other_greenmount_2026-10.csv'), encoding='utf-8') as fh:
            rows = list(csv.DictReader(fh))
        frontage = {r['property_id'] for r in csv.DictReader(open(os.path.join(B.REPO, 'team', 'week1', 'out', 'focus_area_properties.csv'), encoding='utf-8-sig'))
                    if r['block_side_id'] in B.FRONTAGE_SIDES}
        props = {r['id'] for r in csv.DictReader(open(os.path.join(B.REPO, 'properties.csv'), encoding='utf-8-sig'))}
        for r in rows:
            self.assertIn(r['property_id'], props)
            self.assertNotIn(r['property_id'], frontage)
            self.assertIn('blind to history', r['coded_by'])
            if r['included'] == 'yes':
                cats = r['use_today'].split(' ; ')
                self.assertTrue(cats and all(c in B.CATS for c in cats), r)
                self.assertIn(r['coding_confidence'], ('high', 'medium', 'low'))
            else:
                self.assertTrue(r['reason'].startswith('left out'))

    def test_frontage_is_the_same_69(self):
        self.assertEqual(B.frontage()['n_unoccupied'] + len(B.frontage()['parcels']), 69)


class TestResults(unittest.TestCase):
    def test_results_follow_the_plan(self):
        with open(os.path.join(HERE, 'out', 'backtest_v2.json'), encoding='utf-8') as fh:
            r = json.load(fh)
        self.assertEqual(r['permutations'], 10000)
        self.assertEqual([a['cut'] for a in r['other_blocks']], [1960, 1940])
        self.assertIn('p_perm', r['decision'])
        self.assertEqual(r['decision']['passes'], r['decision']['p_perm'] < 0.05 and r['decision']['transfer_better'])


def toy(now, records, sides=None):
    """A small sample for hand checks: parcels a to d, a and b on one block side, c and d on another."""
    parcels = sorted(now)
    return dict(parcels=parcels, now=now, records=records, address={p: f'{p} Greenmount Ave' for p in parcels},
                group=sides or {p: ('north' if p in 'ab' else 'south') for p in parcels})


class TestReviewAdditions(unittest.TestCase):
    """The checks added after the sponsor's review of 17 November 2026 (findings A3, A4, A5, A9)."""

    # a: a garage before the cut-off and today. b: no record, a shop today. c: no record, a garage today. d: nothing.
    GARAGE = dict(now={'a': {'automotive'}, 'b': {'retail goods'}, 'c': {'automotive'}, 'd': set()},
                  records=[('a', 'automotive', 1925), ('a', 'automotive', 1975)])

    def test_fast_shuffle_gives_the_same_p_as_the_main_test(self):
        for data in (B.other_blocks(), B.frontage()):
            for cut in B.CUTS:
                rows = B.design(data, cut)
                p_main, s_main = B.permutation_p(rows, data, n=300, seed=5)
                obs, sims = B.perm_scores(rows, data, n=300, seed=5)
                self.assertEqual(len(sims), 300)
                self.assertAlmostEqual(sum(obs), s_main, places=9)
                self.assertEqual(B.p_upper(sum(obs), [sum(s) for s in sims]), p_main)

    def test_per_category_by_hand(self):
        r = B.per_category(toy(**self.GARAGE), 1960, n=400, seed=3)
        cat = {c['category']: c for c in r['categories']}
        self.assertEqual([c['category'] for c in r['categories']], B.CATS)
        auto = cat['automotive']
        # one decade on record (the 1975 record is after the cut-off); 2 of 4 parcels are garages today
        self.assertAlmostEqual(auto['score_contribution'], math.log(2) * (1 - 0.5), places=3)
        self.assertEqual((auto['with_history'], auto['with_history_use_today'], auto['hit_rate']), (1, 1, 1.0))
        self.assertEqual((auto['use_today'], auto['base_rate'], auto['expected_from_base_rate']), (2, 0.5, 0.5))
        self.assertEqual((auto['without_history'], auto['without_history_use_today']), (3, 1))
        # the history can only move to b, which is not a garage: about half the shuffles score as high
        self.assertTrue(0.4 < auto['p_perm_category'] < 0.6, auto)
        self.assertEqual(r['p_perm'], auto['p_perm_category'])
        self.assertAlmostEqual(auto['score_without'], 0.0, places=3)
        # a category with no history cannot move: no p is given
        self.assertIsNone(cat['retail goods']['p_perm_category'])
        self.assertEqual(cat['retail goods']['score_contribution'], 0.0)

    def test_per_category_adds_up_to_the_totals(self):
        for data in (B.other_blocks(), B.frontage()):
            rows = B.design(data, 1960)
            a = B.per_category(data, 1960, n=200)
            b = B.per_category(data, 1960, n=200)
            self.assertEqual(a, b)                                    # same seed, same answer
            self.assertEqual(len(a['categories']), len(B.CATS))
            self.assertAlmostEqual(sum(c['score_contribution'] for c in a['categories']), a['score'], delta=0.005)
            self.assertAlmostEqual(a['score'], B.score_stat(rows, [r[2] for r in rows]), delta=0.001)
            self.assertEqual(sum(c['use_today'] for c in a['categories']), int(sum(r[4] for r in rows)))
            self.assertEqual(sum(c['with_history'] for c in a['categories']), sum(1 for r in rows if r[2] > 0))
            table = {g['group']: g for g in B.by_history(rows)}
            self.assertEqual(sum(c['with_history_use_today'] for c in a['categories']),
                             table['1 decade']['present'] + table['2 or more decades']['present'])
            for c in a['categories']:
                self.assertEqual(c['with_history'] + c['without_history'], a['parcels'])
                self.assertLessEqual(c['with_history_use_today'], min(c['with_history'], c['use_today']))
                self.assertEqual(c['use_today'], c['with_history_use_today'] + c['without_history_use_today'])
                self.assertTrue(c['p_perm_category'] is None or 0 < c['p_perm_category'] <= 1)
                self.assertTrue(0 < c['p_perm_without'] <= 1)
            shop = a['general_storefront']
            three = [c for c in a['categories'] if c['category'] in B.STOREFRONT]
            for key in ('with_history', 'with_history_use_today', 'use_today'):
                self.assertEqual(shop[key], sum(c[key] for c in three))

    def test_leave_one_parcel_out(self):
        data = B.other_blocks()
        a = B.leave_one_parcel_out(data, 1960, n=60)
        self.assertEqual(a, B.leave_one_parcel_out(data, 1960, n=60))
        each = a['dropped_one_at_a_time']
        self.assertEqual(len(each), len(data['parcels']))             # one run for every parcel
        self.assertEqual(sorted(d['property_id'] for d in each), sorted(data['parcels']))
        self.assertEqual(a['parcels'], len(data['parcels']))
        self.assertEqual(a['n_perm'], 60)
        self.assertEqual(a['p_min'], min(d['p_perm'] for d in each))
        self.assertEqual(a['p_max'], max(d['p_perm'] for d in each))
        self.assertEqual(a['n_below_0_05'] + a['n_at_or_above_0_05'], len(each))
        self.assertEqual(a['n_below_0_05'], sum(1 for d in each if d['below_0_05']))
        for d in each:
            self.assertTrue(0 < d['p_perm'] <= 1)
            self.assertTrue(d['address'].endswith('Greenmount Ave'))
        rows = B.design(data, 1960)
        p_main, _ = B.permutation_p(rows, data, n=60)
        self.assertEqual(a['p_all_parcels'], round(p_main, 4))        # nothing dropped: the main test
        sets = a['dropped_together']
        self.assertEqual(sorted(x.split(' ')[0] for x in sets['review_three_parcels']['dropped']), ['2739', '3419', '3427'])
        self.assertEqual(sets['review_three_parcels']['parcels_left'], len(data['parcels']) - 3)
        self.assertEqual([x.split(' ')[0] for x in sets['multi_tenant_centre']['dropped']], ['2801'])
        self.assertEqual(sets['multi_tenant_centre']['parcels_left'], len(data['parcels']) - 1)
        self.assertTrue(set(sets['review_three_parcels']['property_ids']) <= set(sets['all_with_automotive_history']['property_ids']))

    def test_leave_one_parcel_out_by_hand(self):
        a = B.leave_one_parcel_out(toy(**self.GARAGE), 1960, n=200, seed=3)
        by = {d['property_id']: d for d in a['dropped_one_at_a_time']}
        self.assertEqual(sorted(by), ['a', 'b', 'c', 'd'])
        # without a there is no history left: the score is 0 and every shuffle ties with it
        self.assertEqual((by['a']['score'], by['a']['p_perm']), (0.0, 1.0))
        # without b the history has nowhere to move, so again every shuffle ties
        self.assertEqual(by['b']['p_perm'], 1.0)
        # without d: 2 of 3 parcels are garages, so the score is log(2) x (1 - 2/3)
        self.assertAlmostEqual(by['d']['score'], math.log(2) / 3, places=3)
        self.assertEqual(by['a']['decades_on_record'], {'automotive': 1})
        self.assertEqual(list(a['dropped_together']), ['all_with_automotive_history'])   # no street number matches
        self.assertEqual(B.without(toy(**self.GARAGE), ['a', 'x'])['parcels'], ['b', 'c', 'd'])

    def test_bootstrap_interval_by_hand(self):
        # two parcels, one row each; the history model is better by the same amount on both
        g = B.gain_interval([0.5, 0.5], [0.8, 0.2], [1.0, 0.0], per=1, n_boot=200, seed=1)
        gain = math.log(0.8 / 0.5)
        self.assertAlmostEqual(g['gain'], gain, places=4)
        self.assertEqual(g['gain_ci95'], [round(gain, 4), round(gain, 4)])   # every resample gives the same mean
        self.assertEqual((g['n_boot'], g['gain_share_of_resamples_above_zero']), (200, 1.0))
        # the same predictions from both models: no gain, and an interval of zero width at zero
        z = B.gain_interval([0.3, 0.6, 0.2, 0.9], [0.3, 0.6, 0.2, 0.9], [0.0, 1.0, 0.0, 1.0], per=2, n_boot=200, seed=1)
        self.assertEqual((z['gain'], z['gain_ci95']), (0.0, [0.0, 0.0]))
        # one parcel better, one worse: the interval runs from the worse parcel to the better one
        m = B.gain_interval([0.5, 0.5], [0.8, 0.8], [1.0, 0.0], per=1, n_boot=400, seed=1)
        self.assertAlmostEqual(m['gain_ci95'][0], math.log(0.2 / 0.5), places=3)
        self.assertAlmostEqual(m['gain_ci95'][1], math.log(0.8 / 0.5), places=3)

    def test_transfer_gain_and_interval(self):
        frs, ob = B.frontage(sponsor_only=True), B.other_blocks()
        t = B.transfer(frs, ob, 1960, n_boot=500)
        self.assertEqual(t, B.transfer(frs, ob, 1960, n_boot=500))
        self.assertEqual(t['n_boot'], 500)
        lo, hi = t['gain_ci95']
        self.assertLessEqual(lo, t['gain'])                           # the interval holds the point estimate
        self.assertLessEqual(t['gain'], hi)
        self.assertAlmostEqual(t['gain'], t['logloss_base'] - t['logloss_history'], delta=0.00016)   # each is rounded
        if t['gain'] != 0:
            self.assertEqual(t['better'], t['gain'] > 0)
        self.assertAlmostEqual(t['auc_gain'], t['auc_history'] - t['auc_base'], delta=0.0011)
        for key in ('cut', 'logloss_base', 'logloss_history', 'auc_base', 'auc_history', 'beta_train', 'better'):
            self.assertIn(key, t)                                     # the fields the explorer page reads

    def test_selection_groups(self):
        fr = B.frontage()
        self.assertEqual(len(fr['empty']) + len(fr['parcels']) + len(fr['left_out']), 69)
        self.assertFalse(set(fr['empty']) & set(fr['parcels']))
        self.assertEqual(fr['n_unoccupied'], len(fr['empty']) + len(fr['left_out']))
        occupied_rows = set()
        for t in B.rd('team', 'tenants', 'current_tenants_2026-10.csv'):
            if t['status'] == 'occupied':
                occupied_rows.add(t['property_id'])
        self.assertFalse(set(fr['empty']) & occupied_rows)            # no empty parcel has an occupied row
        a = B.selection_empty_vs_occupied(fr, 1960, n=200)
        self.assertEqual(a, B.selection_empty_vs_occupied(fr, 1960, n=200))
        self.assertEqual((a['n_empty'], a['n_occupied'], a['n_left_out']),
                         (len(fr['empty']), len(fr['parcels']), len(fr['left_out'])))
        self.assertEqual(len(a['measures']), 3)
        self.assertEqual([c['category'] for c in a['category_mix']['categories']], B.CATS)
        share = a['measures'][0]
        self.assertAlmostEqual(share['empty'], share['empty_count'] / a['n_empty'], places=3)
        self.assertAlmostEqual(share['occupied'], share['occupied_count'] / a['n_occupied'], places=3)
        for row in a['measures'] + a['category_mix']['categories']:
            self.assertAlmostEqual(row['difference'], row['empty'] - row['occupied'], delta=0.0011)
            self.assertTrue(0 < row['p_perm_two_sided'] <= 1)
            self.assertGreaterEqual(row['detectable_difference_80pct_power'], 0)
        self.assertEqual(sum(s['empty'] for s in a['by_block_side']), a['n_empty'])
        self.assertEqual(sum(s['occupied'] for s in a['by_block_side']), a['n_occupied'])

    def test_selection_by_hand(self):
        side = {p: '1' for p in 'abcdefgh'}
        base = dict(empty=list('abcd'), parcels=list('efgh'), left_out=[], side=side)
        # the same past in both groups: no difference, and every shuffle ties
        same = dict(base, records=[(p, 'retail goods', 1925) for p in 'abcdefgh'])
        a = B.selection_empty_vs_occupied(same, 1960, n=200)
        for row in a['measures']:
            self.assertEqual((row['difference'], row['p_perm_two_sided']), (0.0, 1.0))
        self.assertEqual(a['category_mix']['p_perm'], 1.0)
        # only the occupied parcels have a past, two decades each. 2 of the 70 ways to label 4 of 8 are this far apart
        apart = dict(base, records=[(p, 'retail goods', y) for p in 'efgh' for y in (1925, 1935, 1975)])
        b = B.selection_empty_vs_occupied(apart, 1960, n=2000)
        share, decs, cats = b['measures']
        self.assertEqual((share['empty'], share['occupied'], share['difference']), (0.0, 1.0, -1.0))
        self.assertEqual((decs['empty'], decs['occupied']), (0.0, 2.0))
        self.assertEqual((cats['empty'], cats['occupied']), (0.0, 1.0))
        self.assertTrue(0.01 < share['p_perm_two_sided'] < 0.06, share)
        retail = b['category_mix']['categories'][B.CATS.index('retail goods')]
        self.assertEqual((retail['empty_count'], retail['occupied_count']), (0, 4))

    def test_rows_named_in_a8_are_left_out_only_when_asked(self):
        full, less = B.other_blocks(), B.other_blocks(skip_ids=B.A8_ROWS)
        self.assertEqual(full['parcels'], less['parcels'])
        self.assertEqual(full['now'], less['now'])
        gone = len(full['records']) - len(less['records'])
        self.assertTrue(0 < gone <= len(B.A8_ROWS), gone)             # each id is one history row at most
        self.assertTrue(all(r in full['records'] for r in less['records']))
        ids = {r['id']: r for r in B.rd('property_incidents.csv') if r['id'] in B.A8_ROWS}
        self.assertEqual(sorted(ids), sorted(B.A8_ROWS))
        addresses = {full['address'][r['property_id']].split(' ')[0] for r in ids.values()}
        self.assertEqual(addresses, {'3419', '3427'})                 # the two parcels the review named

    def test_results_file_has_the_review_additions(self):
        with open(os.path.join(HERE, 'out', 'backtest_v2.json'), encoding='utf-8') as fh:
            r = json.load(fh)
        main = {a['cut']: a for a in r['other_blocks']}
        for sample in ('other_blocks', 'other_blocks_before_leak_fix', 'frontage', 'frontage_sponsor_only'):
            for a, b in zip(r['per_category'][sample], r[sample]):
                self.assertEqual((a['cut'], a['parcels'], a['score'], a['p_perm']),
                                 (b['cut'], b['parcels'], b['score'], b['p_perm']))
                self.assertEqual(sum(c['use_today'] for c in a['categories']), b['present'])
        for a in r['leave_one_parcel_out']:
            self.assertEqual(a['n_perm'], r['permutations'])
            self.assertEqual(a['p_all_parcels'], main[a['cut']]['p_perm'])
            self.assertEqual(len(a['dropped_one_at_a_time']), main[a['cut']]['parcels'])
            self.assertIn('review_three_parcels', a['dropped_together'])
            self.assertIn('multi_tenant_centre', a['dropped_together'])
        for a in r['other_blocks_more_shuffles']:
            self.assertAlmostEqual(a['p_perm'], main[a['cut']]['p_perm'], delta=0.01)
        a8 = r['other_blocks_without_rows_named_in_a8']
        self.assertEqual(a8['rows_left_out'], list(B.A8_ROWS))
        self.assertEqual([(a['cut'], a['parcels']) for a in a8['results']], [(c, main[c]['parcels']) for c in B.CUTS])
        for key in ('per_category', 'leave_one_parcel_out', 'transfer_gain', 'selection_empty_vs_occupied', 'status'):
            self.assertIn(key, r['added_after_review'])
        for key in ('transfer_frontage_sponsor_to_other', 'transfer_frontage_all_to_other'):
            for t in r[key]:
                self.assertEqual(t['n_boot'], B.N_BOOT)
                self.assertTrue(t['gain_ci95'][0] <= t['gain'] <= t['gain_ci95'][1])
        for a in r['selection_empty_vs_occupied']:
            self.assertEqual(a['n_occupied'], r['frontage'][0]['parcels'])
            self.assertEqual(a['n_empty'] + a['n_occupied'] + a['n_left_out'], 69)
        self.assertEqual(r['decision']['rule'],
                         'other blocks, 1960: permutation p < 0.05 and lower held-out log loss with history (transfer test)')
        self.assertEqual(r['decision']['p_perm'], main[1960]['p_perm'])

    def test_readme_and_plan_quote_the_current_run(self):
        with open(os.path.join(HERE, 'out', 'backtest_v2.json'), encoding='utf-8') as fh:
            r = json.load(fh)
        with open(os.path.join(HERE, 'README.md'), encoding='utf-8') as fh:
            readme = fh.read()
        with open(os.path.join(HERE, 'PLAN_backtest_v2.md'), encoding='utf-8') as fh:
            plan = fh.read()
        o, f, t = r['other_blocks'][0], r['frontage'][0], r['transfer_frontage_sponsor_to_other'][0]
        loo = r['leave_one_parcel_out'][0]
        for text in (readme, plan):
            self.assertIn(f"{o['p_perm']:.4f}", text)
            self.assertIn(f"{f['parcels']} occupied", text)
            self.assertIn('9 November 2026', text)
            self.assertNotIn('awaits', text.lower())
        self.assertNotIn('sign-off', readme.lower())
        self.assertIn('does not pass' if not r['decision']['passes'] else 'passes', readme)
        # the log loss the decision rule uses, its gain and the interval
        self.assertIn(f"{t['logloss_base']:.4f} to {t['logloss_history']:.4f}", readme)
        self.assertIn(f"{t['gain']:.4f}", readme)
        self.assertIn(f"{t['gain_ci95'][0]:.4f} to +{t['gain_ci95'][1]:.4f}", readme)
        self.assertIn(f"{loo['p_min']:.3f} to {loo['p_max']:.3f}", readme)
        self.assertIn(f"{loo['n_below_0_05']} of {loo['parcels']}", readme)


class TestDiagnostics(unittest.TestCase):
    """diagnostics.py explains the result; it must agree with backtest.py and must not be able to change the decision."""

    @classmethod
    def setUpClass(cls):
        import diagnostics as D
        cls.D = D
        cls.ob = B.other_blocks()

    def test_same_score_as_the_test(self):
        import random
        X, Y, groups = self.D.arrays(self.ob, 1960)
        t = self.D.test(X, Y, self.D.draw_perms(groups, len(X), 3000, random.Random(1)))
        ref = B.analyse(self.ob, 1960, perms=200)
        self.assertAlmostEqual(t['score'], ref['score'], places=2)
        self.assertLess(abs(t['p'] - 0.0546), 0.015)            # same test, different shuffles
        self.assertGreater(t['p'], 0.03)

    def test_leak_fix_removed_pairs_that_held_the_outcome(self):
        lk = self.D.leak(self.ob, B.other_blocks(keep_nr_summary=True))
        self.assertGreater(lk['pairs_changed'], 0)
        self.assertGreater(lk['of_which_use_today'], lk['pairs_changed'] / 2)   # most of them stated the use there today
        self.assertTrue(all(r['decades_after_fix'] < r['decades_before_fix'] for r in lk['pairs']))

    def test_power_is_near_the_level_when_there_is_no_effect_and_rises_with_it(self):
        pw = self.D.power(self.ob, [0.0, 2.0], n_sim=150, n_perm=300)['by_effect']
        self.assertLess(pw[0]['power'], 0.13)
        self.assertGreater(pw[1]['power'], 0.8)

    def test_one_row_moves_p_both_ways(self):
        one = self.D.one_row(self.ob, n_perm=800)
        self.assertEqual(one['one_hit_removed']['n'] + one['one_hit_added']['n'],
                         sum(1 for row in self.D.arrays(self.ob, 1960)[0] for x in row if x))
        self.assertGreater(one['one_hit_removed']['p_min'], one['p_as_coded'] - 0.01)
        self.assertLess(one['one_hit_added']['p_min'], one['p_as_coded'])

    def test_output_is_written_and_says_what_it_is(self):
        with open(os.path.join(HERE, 'out', 'diagnostics.json'), encoding='utf-8') as fh:
            d = json.load(fh)
        self.assertIn('do not change the decision', d['about'])
        self.assertEqual({e['sample'] for e in d['evidence']},
                         {'other blocks (the test)', 'other blocks, before the leak fix', 'frontage, all sources', 'frontage, sponsor records only'})
        with open(os.path.join(HERE, 'out', 'backtest_v2.json'), encoding='utf-8') as fh:
            self.assertFalse(json.load(fh)['decision']['passes'])


if __name__ == '__main__':
    unittest.main()
