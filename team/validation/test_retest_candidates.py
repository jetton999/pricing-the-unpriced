"""The test of the candidates themselves, checked from outside the page (standard library only):

    python3 -m unittest team/validation/test_retest_candidates.py

The page computes the test (the score lives in its script) and page_numbers.py saves what it reports. These tests
rebuild, with separate code, everything that can be rebuilt without the score: which storefronts are tested, the
history cut at 1960 and 1940, the whole "common on the street" row, every total from the storefront-by-storefront
table, and every difference with its interval. The plan is team/validation/PLAN_retest_candidates.md.
"""
import collections
import csv
import json
import math
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
csv.field_size_limit(sys.maxsize)
GENERIC = 'store building (generic)'
MASK = 0xFFFFFFFF


def page_data():
    with open(os.path.join(REPO, 'team', 'explorer', 'index.html'), encoding='utf-8') as fh:
        m = re.search(r'<script id="data" type="application/json">(.*?)</script>', fh.read(), re.S)
    return json.loads(m.group(1).replace('<\\/', '</'))


def saved():
    with open(os.path.join(REPO, 'team', 'explorer', 'out', 'page_numbers.json'), encoding='utf-8') as fh:
        return json.load(fh)['retest']


def rng(seed):
    """The page's seeded generator (rngOf in template.html), so that the same block sides are drawn here."""
    a = seed & MASK

    def imul(x, y):
        return (x * y) & MASK

    def draw():
        nonlocal a
        a = (a + 0x6D2B79F5) & MASK
        t = imul(a ^ (a >> 15), a | 1)
        t = (t ^ ((t + imul(t ^ (t >> 7), t | 61)) & MASK)) & MASK
        return ((t ^ (t >> 14)) & MASK) / 4294967296
    return draw


class TestRetest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = page_data()
        cls.P = cls.D['props']
        cls.T = saved()
        cls.rows = {r['id']: r for r in cls.T['rows']}
        cls.per = cls.T['per_storefront']
        cls.by_id = {p['id']: p for p in cls.P}

    def in_use_once(self):
        """Storefronts in use on the tenant list, one business in two street numbers counted once."""
        out = []
        for p in self.P:
            if p['availability'] != 'occupied' or not p['now']:
                continue
            partner = self.by_id.get(p['same_as']) if p['same_as'] else None
            if partner is not None and partner['occ']:
                continue
            out.append(p)
        return out

    def test_every_storefront_in_use_is_tested_once(self):
        want = self.in_use_once()
        self.assertEqual(len(want), 38)           # 37 until 3005 Greenmount joined the study area on 15 December 2026
        self.assertEqual(sorted(x['address'] for x in self.per), sorted(p['address'] for p in want))
        self.assertEqual(self.T['storefronts'], 38)
        self.assertNotIn('3133', [x['address'] for x in self.per])            # the same store as 3127
        for x in self.per:
            p = next(q for q in want if q['address'] == x['address'])
            self.assertEqual(x['today'], p['now'], x['address'])
            self.assertEqual(x['side'], p['side'], x['address'])
        sides = collections.Counter(p['side'] for p in want)
        self.assertEqual(self.T['block_sides'], len(sides))
        self.assertEqual(self.T['block_sides'], 7)
        self.assertEqual(sorted(self.T['storefronts_per_block_side']), sorted(sides.values()))
        # no empty storefront and no house is in the test
        for x in self.per:
            self.assertEqual(next(p for p in self.P if p['address'] == x['address'])['availability'], 'occupied')

    def test_history_is_cut_at_the_year(self):
        """h60 and h40 are rebuilt here from the evidence file: nothing after the cut-off, no 2026 tenant check, and no
        summary row of the National Register entry (they file a 2013 use under the build year)."""
        with open(os.path.join(REPO, 'team', 'explorer', 'build_explorer.py'), encoding='utf-8') as fh:
            kind = eval(re.search(r'^FAMILY = (\{.*?\})$', fh.read(), re.S | re.M).group(1), {'__builtins__': {}})
        with open(os.path.join(REPO, 'team', 'extractor', 'out', 'evidence.csv'), encoding='utf-8-sig', newline='') as fh:
            ev = list(csv.DictReader(fh))
        summary = lambda e: (e['source'].startswith('sponsor') and e['text'].startswith('Built ca') and 'B-5229' in e['text']) or 'Use as of 2013' in e['text']
        for cut, key in ((1960, 'h60'), (1940, 'h40')):
            g = collections.defaultdict(lambda: collections.defaultdict(list))
            for e in ev:
                if e['source'] == 'current_2026' or e['kind'] == 'current' or summary(e):
                    continue
                if e['use_category'] and e['year'] and e['use_subcategory'] != GENERIC and e['use_category'] != 'vacant' and int(e['year']) <= cut:
                    g[e['property_id']][e['use_category']].append(e)
            n = 0
            for p in self.P:
                want = {c: [len({int(r['decade']) for r in rs}), len(rs), len({kind[r['source']] for r in rs}),
                            min(int(r['year']) for r in rs), max(int(r['year']) for r in rs)] for c, rs in g[p['id']].items()}
                self.assertEqual({c: v[:5] for c, v in p[key].items()}, want, (cut, p['address']))
                for v in p[key].values():
                    self.assertLessEqual(v[4], cut, (cut, p['address']))
                    n += 1
            self.assertGreater(n, 200)
        # the cut removes something: the test would be empty otherwise
        self.assertLess(sum(len(p['h60']) for p in self.P), sum(len(p['h']) for p in self.P))

    def test_the_common_on_the_street_row_is_rebuilt_with_the_block_side_left_out(self):
        tested = self.in_use_once()
        for x in self.per:
            cnt = collections.Counter(c for p in tested if p['side'] != x['side'] for c in p['now'])
            kinds = sorted(cnt, key=lambda c: (-cnt[c], c))
            # nothing from the storefront's own block side is in the count
            self.assertEqual(sum(cnt.values()), sum(len(p['now']) for p in tested if p['side'] != x['side']))
            pos = [kinds.index(c) + 1 for c in x['today'] if c in kinds]
            self.assertEqual(x['position']['street'], min(pos) if pos else 0, x['address'])
            self.assertEqual(x['shown']['street'], int(any(c in kinds[:3] for c in x['today'])), x['address'])

    def test_every_total_follows_from_the_storefront_table(self):
        for rid, r in self.rows.items():
            self.assertEqual(r['shown'], sum(x['shown'][rid] for x in self.per), rid)
            self.assertEqual(r['top'], sum(x['position'][rid] == 1 for x in self.per), rid)
            rank = sum(1 / x['position'][rid] if x['position'][rid] else 0 for x in self.per) / len(self.per)
            self.assertAlmostEqual(r['rank'], rank, places=4, msg=rid)
            for x in self.per:                                   # a use that is the top kind is among the three shown
                if x['position'][rid] == 1:
                    self.assertEqual(x['shown'][rid], 1, (rid, x['address']))
        self.assertEqual(list(self.rows), ['score', 'nohist', 'street', 'nov9', 'h40', 'all'])       # the six rows of the plan
        for k in self.T['by_kind_of_use_today']:
            xs = [x for x in self.per if k['kind'] in x['today']]
            self.assertEqual(k['n'], len(xs))
            for rid in ('score', 'nohist', 'street'):
                self.assertEqual(k['shown'][rid], sum(x['shown'][rid] for x in xs), (k['kind'], rid))

    def test_differences_and_intervals_are_rebuilt(self):
        """Each difference, its range with one block side left out, the storefronts where only one row hits, and the
        interval from resampling whole block sides with the page's own seed."""
        order = ['65', '67', '68', '69', '70', '71', '72']
        sides = [s for s in order if any(x['side'] == s for x in self.per)]
        by_side = [[x for x in self.per if x['side'] == s] for s in sides]
        draw = rng(self.T['seed'])
        picks = [[int(math.floor(draw() * len(sides))) for _ in sides] for _ in range(self.T['draws'])]
        value = {'shown': lambda x, r: x['shown'][r], 'top': lambda x, r: int(x['position'][r] == 1),
                 'rank': lambda x, r: (1 / x['position'][r]) if x['position'][r] else 0.0}
        for base, key in (('nohist', 'score_against_no_history'), ('street', 'score_against_common_on_the_street')):
            for m, f in value.items():
                d = lambda xs: sum(f(x, 'score') - f(x, base) for x in xs) / max(1, len(xs))
                got = self.T[key][m]
                self.assertAlmostEqual(got['difference'], d(self.per), places=4, msg=(base, m))
                loo = [d([x for x in self.per if x['side'] != s]) for s in sides]
                # the page saves four decimals, so a value that falls on a half step (-0.03125) may sit 0.00005 away
                self.assertAlmostEqual(got['with_one_block_side_left_out'][0], min(loo), delta=5.1e-5, msg=(base, m))
                self.assertAlmostEqual(got['with_one_block_side_left_out'][1], max(loo), delta=5.1e-5, msg=(base, m))
                self.assertEqual(got['only_the_first_hits'], sum(f(x, 'score') > f(x, base) for x in self.per), (base, m))
                self.assertEqual(got['only_the_second_hits'], sum(f(x, 'score') < f(x, base) for x in self.per), (base, m))
                boot = sorted(d([x for i in pk for x in by_side[i]]) for pk in picks)
                n = self.T['draws']
                self.assertAlmostEqual(got['interval_95'][0], boot[int(math.floor(0.025 * n))], places=4, msg=(base, m))
                self.assertAlmostEqual(got['interval_95'][1], boot[int(math.ceil(0.975 * n)) - 1], places=4, msg=(base, m))
                self.assertLessEqual(got['interval_95'][0], got['interval_95'][1])

    def test_the_verdict_is_the_one_the_plan_fixed(self):
        lo, hi = self.T['score_against_no_history']['shown']['interval_95']
        self.assertEqual(self.T['verdict'], 'above' if lo > 0 else 'below' if hi < 0 else 'includes zero')
        with open(os.path.join(HERE, 'PLAN_retest_candidates.md'), encoding='utf-8') as fh:
            plan = fh.read()
        for phrase in ('Shown, row 1 minus row 2', 'resampling the seven block sides with replacement 10,000 times',
                       'The interval includes zero', 'before any code for this test existed'):
            self.assertIn(phrase, plan)
        self.assertEqual(self.T['draws'], 10000)

    def test_no_other_use_is_listed_for_a_building_in_use(self):
        """The table gives the position of the use that is there and nothing else: no candidate is named for a
        building in use (review finding C5)."""
        for x in self.per:
            self.assertEqual(sorted(x), ['address', 'position', 'shown', 'side', 'today'])
            for v in list(x['position'].values()) + list(x['shown'].values()):
                self.assertIsInstance(v, int)


if __name__ == '__main__':
    unittest.main()
