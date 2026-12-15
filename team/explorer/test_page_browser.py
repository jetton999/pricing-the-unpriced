"""What a reader sees on the built page:  python3 -m unittest team/explorer/test_page_browser.py

Opens team/explorer/index.html in a headless browser and reads the rendered page. Needs Playwright for Python
(pip install playwright, then playwright install chromium); without it every test here is skipped, and
test_page_rules.py still checks the page's data. Nothing is fetched from the network.

What it guards (the sponsor's review of 17 November 2026):
  - a building in use, or a house, shows no dollar figure and no recommendation anywhere;
  - every empty storefront shows candidates with their evidence, and a rent for the space with the low case first;
  - the plan has one sheet per empty storefront, never one for a building in use, and never more than three of a kind
    on a block side unless the street already has them;
  - the saved numbers the documents quote (out/page_numbers.json) are what the page gives today;
  - no broken number when a reader marks every storefront empty or in use, and nothing past the edge of a phone screen.
  - the test of the candidates on the Evidence tab says what was saved, in the words its plan fixed, names no candidate
    for a building in use, and does not move with what a reader marks.
"""
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    from playwright.sync_api import sync_playwright
    HAVE = True
except ImportError:          # pragma: no cover
    HAVE = False

DOLLARS = re.compile(r'\$\s?\d')


@unittest.skipUnless(HAVE, 'Playwright for Python is not installed')
class TestPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()
        cls.page = cls.browser.new_context(viewport={'width': 1440, 'height': 900}).new_page()
        cls.page.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        cls.errors = []
        cls.page.on('pageerror', lambda e: cls.errors.append(str(e)))
        cls.page.goto('file://' + os.path.join(HERE, 'index.html'))
        cls.page.wait_for_function('typeof window.__ptu === "function"')
        with open(os.path.join(HERE, 'index.html'), encoding='utf-8') as fh:
            m = re.search(r'<script id="data" type="application/json">(.*?)</script>', fh.read(), re.S)
        cls.props = json.loads(m.group(1).replace('<\\/', '</'))['props']

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def tab(self, v):
        self.page.click(f'#tabs button[data-v="{v}"]')

    def pick(self, address):
        """Select a building the way a reader does: type its number in the Find box."""
        self.page.fill('#q', address)
        self.page.wait_for_function(f"document.querySelector('#panel .addr') && document.querySelector('#panel .addr').textContent.startsWith('{address} ')")
        self.page.fill('#q', '')

    def test_1_every_tab_opens_without_a_script_error(self):
        for v in 'bpmwcer':
            self.tab(v)
            self.page.wait_for_timeout(150)
        self.assertEqual(self.errors, [])

    def test_2_no_dollar_figure_and_no_recommendation_on_a_building_in_use_or_a_house(self):
        others = [p for p in self.props if p['availability'] != 'available now']
        self.assertEqual(len(others), 47)           # 39 in use, 7 houses and the lot at 3001
        for p in others:
            self.tab('b')
            self.pick(p['address'])
            panel = self.page.inner_text('#panel')
            self.assertIsNone(DOLLARS.search(panel), f"{p['address']}: {panel[:0]}a dollar figure in the panel")
            self.assertNotIn('Candidates for this empty storefront', panel, p['address'])
            self.assertNotRegex(panel, r'(?i)best fit|recommended use|if this space ever came free|rents from', p['address'])
            if p['availability'] in ('house', 'lot'):
                self.assertIn('no use is suggested here', panel, p['address'])
            else:
                self.assertIn('makes no recommendation for a building in use', panel, p['address'])
                # the scored candidates sit in a fold that is closed until the reader opens it, and say what they are not
                self.assertNotRegex(panel, r'\d+\s*/100', p['address'])
                self.assertFalse(self.page.eval_on_selector('#panel details.ifempty', 'e => e.open'), p['address'])
                self.assertIn('Not a suggestion to replace the business here', self.page.text_content('#panel details.ifempty'), p['address'])
            # the compare-uses fold, opened: no rent row for a building in use, and nothing at all for a house
            compare = self.page.evaluate("() => { const d = document.getElementById('cmph').closest('details'); d.open = true; return d.innerText; }")
            self.assertIsNone(DOLLARS.search(compare), f"{p['address']}: a dollar figure under Compare uses")
            self.assertNotIn('Listed rent for this use', compare, p['address'])
            if p['availability'] in ('house', 'lot'):
                self.assertIn('compares uses for storefronts only', compare, p['address'])
            else:
                self.assertIn('Not a suggestion to replace the business here', compare, p['address'])
            self.tab('m')
            box = self.page.inner_text('#earnbld')
            self.assertIsNone(DOLLARS.search(box), f"{p['address']}: a dollar figure on the Money page")
            # Comps, "Buildings like this one": the column for this building names no use and no conversion cost
            self.tab('c')
            here = self.page.evaluate("() => Array.from(document.querySelectorAll('#casebody td.here')).map(e => e.innerText).join(' | ')")
            self.assertTrue(here, p['address'])
            self.assertIsNone(DOLLARS.search(here), f"{p['address']}: a dollar figure for this building on the Comps page")
            self.assertNotRegex(here, r'(?i)top candidate|best fit|/100', p['address'])
            self.assertNotIn('What a project like this could cost', self.page.inner_text('#casebody'), p['address'])
            self.assertNotIn("at this building's size", self.page.inner_text('#casebody'), p['address'])

    def test_3_every_empty_storefront_shows_candidates_evidence_and_the_low_case_first(self):
        empty = [p for p in self.props if p['availability'] == 'available now']
        self.assertEqual(len(empty), 24)
        for p in empty:
            self.tab('b')
            self.pick(p['address'])
            panel = self.page.inner_text('#panel')
            self.assertIn('CANDIDATES FOR THIS EMPTY STOREFRONT', panel.upper(), p['address'])
            self.assertIn('Evidence here', panel, p['address'])
            self.assertRegex(panel, r'(over|under|the same as) a building with no record', p['address'])
            self.assertRegex(panel, r'from about \$[\d,.]+k?\s*low case', p['address'])
            self.assertIn('whatever the use', panel, p['address'])
            cards = self.page.locator('#panel .verdict .cand').count()
            self.assertTrue(1 <= cards <= 3, p['address'])

    def test_4_the_plan_has_one_sheet_per_empty_storefront_and_keeps_the_cap(self):
        self.tab('p')
        ids = self.page.eval_on_selector_all('#plan article.sheet', 'a => a.map(x => x.id.replace("sheet-", ""))')
        empty = sorted(p['id'] for p in self.props if p['availability'] == 'available now')
        self.assertEqual(sorted(ids), empty)
        n = self.page.evaluate('window.__ptu()')
        self.assertEqual(n['plan']['sheets'], 24)
        self.assertEqual(n['plan']['cap_broken'], [])
        self.assertEqual(sum(n['plan']['evidence'].values()), 24)
        self.assertLessEqual(n['plan']['space_rent_low'], n['plan']['space_rent_mid'])
        self.assertLessEqual(n['plan']['ground_floor_sq_ft'], n['plan']['whole_building_sq_ft'])
        # the Block plan shows the low case only, with where it comes from (sponsor, 7 December 2026); the three cases are on the Money page
        tile = self.page.inner_text('#plantiles')
        self.assertIn('in the low case, from asking rents (57 of 60)', tile)
        self.assertNotRegex(tile, r'in the middle|\bhigh,')
        self.assertIn('on the Money page', tile)
        self.assertNotRegex(self.page.inner_text('#planS'), r'\$[\d,.]+[kM]?\s*(?:mid|high)\b', 'a middle or high dollar figure on the Block plan')
        space = self.page.evaluate("document.getElementById('earnspace').textContent")
        self.assertRegex(space, r'24 empty storefronts together.*low case; .* in the middle and .* high')
        self.assertIn('From asking rents (57 of 60)', space)
        self.assertNotRegex(self.page.inner_text('#planS'), r'(?i)highest rent|could support|chance it can pay|chance a business')

    def test_5_the_map_colours_a_top_candidate_only_on_empty_storefronts(self):
        self.tab('b')
        self.page.click('#m-rec')
        tip = lambda a: (self.pick(a), self.page.hover(f'#map [data-id="{next(p["id"] for p in self.props if p["address"] == a)}"]'), self.page.inner_text('#tip'))[2]
        self.assertIn('Top candidate', tip('3023'))
        self.assertNotIn('Top candidate', tip('3128'))
        self.page.click('#m-now')

    def test_6_the_saved_numbers_are_what_the_page_gives(self):
        with open(os.path.join(HERE, 'out', 'page_numbers.json'), encoding='utf-8') as fh:
            saved = json.load(fh)
        self.assertEqual(self.page.evaluate('window.__ptu()'), saved)
        self.assertTrue(saved['comps_probe']['within_half_a_percent_of_the_engine'])
        self.assertEqual(saved['storefronts'], 63)
        self.assertEqual(saved['empty'], 24)

    def test_7_marking_a_storefront_empty_plans_it_and_shows_its_rent(self):
        """The reader's switch: 3128 is in use on the tenant list; counted as empty it gets a sheet, and clearing the mark removes it."""
        self.tab('b')
        self.pick('3128')
        self.page.click('#panel [data-vac="empty"]')
        self.assertIn('your mark', self.page.inner_text('#panel'))
        self.assertRegex(self.page.inner_text('#panel'), r'from about \$')
        self.assertEqual(self.page.evaluate('window.__ptu().plan.sheets'), 25)
        self.page.click('#panel [data-vac="reset"]')
        self.assertEqual(self.page.evaluate('window.__ptu().plan.sheets'), 24)
        self.assertIsNone(DOLLARS.search(self.page.inner_text('#panel')))

    def test_8_no_broken_number_when_a_reader_marks_every_storefront_empty_or_in_use(self):
        """With no storefront left in use, today's share of every use is 0 of 0. The page once showed "NaN" there."""
        shops = [p['id'] for p in self.props if p['availability'] not in ('house', 'lot')]
        for mark in ('empty', 'occupied'):
            page = self.browser.new_context(viewport={'width': 1440, 'height': 900}).new_page()
            page.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.add_init_script('localStorage.setItem("gm-empty-v1", %s)' % json.dumps(json.dumps({'set': 'team', 'marks': {i: mark for i in shops}})))
            page.goto('file://' + os.path.join(HERE, 'index.html'))
            page.wait_for_function('typeof window.__ptu === "function"')
            n = page.evaluate('window.__ptu()')
            self.assertEqual((n['empty'], n['plan']['sheets']), (63, 63) if mark == 'empty' else (0, 0))
            for v in 'bpmwcer':
                page.click(f'#tabs button[data-v="{v}"]')
                page.evaluate('document.querySelectorAll("details").forEach(d => { d.open = true; })')
                self.assertNotRegex(page.inner_text('body'), r'\b(NaN|undefined|Infinity)\b', (mark, v))
            self.assertEqual(errors, [], mark)
            page.context.close()

    def test_9_nothing_runs_past_the_edge_of_a_phone_screen(self):
        """At 360 px no tab is wider than the screen, and no text sticks out of it (the page clips what does)."""
        page = self.browser.new_context(viewport={'width': 360, 'height': 800}).new_page()
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        page.goto('file://' + os.path.join(HERE, 'index.html'))
        page.wait_for_function('typeof window.__ptu === "function"')
        for v in 'bpmwcer':
            page.click(f'#tabs button[data-v="{v}"]')
            page.wait_for_timeout(150)
            out = page.evaluate("""() => { const W = document.documentElement.clientWidth, out = [];
                document.querySelectorAll('body *').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || r.right <= W + 1) return;
                  for (let q = e.parentElement; q && q !== document.body; q = q.parentElement) if (/(auto|scroll)/.test(getComputedStyle(q).overflowX)) return;
                  out.push((e.id || e.className || e.tagName) + ': ' + (e.textContent || '').trim().slice(0, 50)); });
                return [document.documentElement.scrollWidth - W, out.slice(0, 3)]; }""")
            self.assertEqual(out, [0, []], v)
        page.context.close()

    def test_91_the_test_of_the_candidates_is_on_the_evidence_tab_as_saved(self):
        """The Evidence tab states the result of the test of the candidates with the saved numbers, in the words the
        plan fixed for that result, and its storefront table names no candidate for a building in use."""
        with open(os.path.join(HERE, 'out', 'page_numbers.json'), encoding='utf-8') as fh:
            T = json.load(fh)['retest']
        rows, n = {r['id']: r for r in T['rows']}, T['storefronts']
        self.tab('e')
        card = self.page.inner_text('#rtest')
        says = {'above': 'more often with history than without', 'includes zero': 'The test does not show that history improves the candidates',
                'below': 'history made the candidates worse'}[T['verdict']]
        self.assertIn(says, card)
        self.assertIn(f"{rows['score']['shown']} of {n}", card)
        self.assertIn(f"against {rows['nohist']['shown']} of {n} without", card)
        self.assertIn('PLAN_retest_candidates.md', card)
        got = self.page.evaluate("""() => [...document.querySelectorAll('#rtest table')].map(t => [...t.querySelectorAll('tbody tr')].map(tr => [...tr.children].map(c => c.textContent.trim())))""")
        self.assertEqual(len(got), 3)
        main, kinds, per = got
        self.assertEqual(len(main), 6)
        for cells, r in zip(main, T['rows']):                                   # the six rows of the plan, in its order
            self.assertTrue(cells[0].startswith(r['name']), cells[0])
            self.assertTrue(cells[1].startswith(f"{r['shown']} of {n} "), cells)
            self.assertTrue(cells[2].startswith(f"{r['top']} of {n} "), cells)
            self.assertEqual(cells[3], f"{r['rank']:.2f}")
        self.assertEqual([c[0] for c in kinds], [k['kind'] for k in T['by_kind_of_use_today']])
        # storefront by storefront: an address in use, the kinds of use that are there, positions and yes or no; nothing else
        in_use = {p['address'] for p in self.props if p['availability'] == 'occupied'}
        today = {x['address']: x for x in T['per_storefront']}
        self.assertEqual(len(per), n)
        for c in per:
            self.assertIn(c[0], in_use)
            x = today[c[0]]
            self.assertEqual(c[1], ' ; '.join(x['today']))
            self.assertEqual(c[2], str(x['position']['score'] or '—'))
            self.assertEqual(c[3], 'yes' if x['shown']['score'] else 'no')
            self.assertEqual(c[4], str(x['position']['nohist'] or '—'))
            self.assertEqual(c[5], 'yes' if x['shown']['nohist'] else 'no')
            self.assertEqual(c[6], str(x['position']['street'] or '—'))
            self.assertEqual(len(c), 7)
        self.assertIsNone(DOLLARS.search(card))
        # the known limits and the roadmap no longer say the test is still to come
        self.assertNotIn('has not been tested as a whole', self.page.inner_text('#limits'))
        self.tab('r')
        self.assertNotIn('Test the recommendation itself', self.page.inner_text('body'))
        miles = self.page.inner_text('#miles')
        self.assertIn('tested on block sides held out', miles)
        self.assertIn('3001 and 3005 Greenmount are in the study area', miles)
        self.tab('b')

    def test_92_the_test_of_the_candidates_does_not_move_with_what_a_reader_marks(self):
        """A reader who has marked every storefront empty, or every one in use, opens the page and sees the same test:
        it always starts from the tenant list and from the weights its plan fixed."""
        with open(os.path.join(HERE, 'out', 'page_numbers.json'), encoding='utf-8') as fh:
            saved = json.load(fh)['retest']
        shops = [p['id'] for p in self.props if p['availability'] not in ('house', 'lot')]
        for mark in ('empty', 'occupied'):
            page = self.browser.new_context(viewport={'width': 1440, 'height': 900}).new_page()
            page.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
            page.add_init_script('localStorage.setItem("gm-empty-v1", %s)' % json.dumps(json.dumps({'set': 'team', 'marks': {i: mark for i in shops}})))
            page.goto('file://' + os.path.join(HERE, 'index.html'))
            page.wait_for_function('typeof window.__ptu === "function"')
            n = page.evaluate('window.__ptu()')
            self.assertEqual(n['empty'], 63 if mark == 'empty' else 0)          # the marks did take
            self.assertEqual(n['retest'], saved, mark)
            page.context.close()


if __name__ == '__main__':
    unittest.main()
