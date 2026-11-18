#!/usr/bin/env python3
"""Back-test v2: does a building's documented past add information about its use today?

    python3 team/validation/backtest.py        # writes team/validation/out/backtest_v2.json

The plan, written before the test was run on the other Greenmount blocks, is PLAN_backtest_v2.md.
Standard library only.

One row per parcel and use category. Outcome: the parcel has that use today. Base model: one
intercept per category ("guess the common uses"). History model: the base model plus
beta x log(1 + decades on record before the cut-off). Three data sets:

  frontage           the 69 frontage parcels, every source the extractor joins (exploratory: the
                     model was chosen on these parcels)
  frontage_sponsor   the same parcels, sponsor records only (the kind of evidence the other blocks have)
  other_blocks       Greenmount parcels outside the frontage: history from the sponsor's curated
                     records, use today coded blind from the sponsor's 2026 storefront summaries

Added after the sponsor's review of 17 November 2026 (the decision rule and the first results are unchanged):
per_category(), leave_one_parcel_out(), the bootstrap interval in transfer() and selection_empty_vs_occupied().
They were written after the results were seen, so they describe the result and are not tests agreed in advance.
"""
import collections
import csv
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get('REPO') or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'team', 'extractor'))
from rules import classify  # noqa: E402

csv.field_size_limit(10 ** 9)
CATS = ['food & drink', 'retail goods', 'personal services', 'automotive', 'entertainment & assembly',
        'institutional & religious', 'office', 'production & light industry']
FRONTAGE_SIDES = {'65', '67', '68', '69', '70', '71', '72'}
GENERIC = 'store building (generic)'
CUTS = (1960, 1940)
N_PERM = 10000
N_BOOT = 10000
SEED = 20261026
# parcels the sponsor's review of 17 Nov 2026 asked to see dropped (street numbers on Greenmount Ave)
REVIEW_DROPS = (('review_three_parcels', ('3419', '2739', '3427')), ('multi_tenant_centre', ('2801',)))
# the two history rows the review's finding A8 named (property_incidents.id, at 3419 and 3427): each is dated before
# the garage came and is coded automotive from a sentence about what came later. Left out in one sensitivity run.
# This is not the fix for A8. The fix is to code every row from the use stated at its date (extractor work).
A8_ROWS = ('41452', '41462')
# the uses that fit an ordinary shop front, taken together in per_category(); the grouping is the team's
STOREFRONT = ('food & drink', 'retail goods', 'personal services')
# the week-1 class A rule: records that state a use (team/week1/focus_area.py)
A_SOURCES = {'polk', 'census_directory'}
A_CATEGORIES = {'directory', 'advertisement', 'commerce', 'commercial', 'construction', 'institution'}


def rd(*parts):
    with open(os.path.join(REPO, *parts), encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


def is_admin(source):
    return source.startswith('baltimore:') or source in ('sdat_assessments', 'sdat:owner')


# ------------------------------------------------------------------ data
def frontage(sponsor_only=False):
    """Parcels, use today and decades on record for the 69 frontage parcels."""
    fa = {r['property_id']: r for r in rd('team', 'week1', 'out', 'focus_area_properties.csv')}
    gaps = rd('team', 'evidence', 'blocklot_gaps.csv')
    merged = {g['property_id']: g['current_property_id'] for g in gaps if g['current_property_id']}
    props = {k: v for k, v in fa.items() if v['block_side_id'] in FRONTAGE_SIDES and k not in merged}
    now = collections.defaultdict(set)
    status = collections.defaultdict(list)
    for t in rd('team', 'tenants', 'current_tenants_2026-10.csv'):
        pid = merged.get(t['property_id'], t['property_id'])
        if pid in props:
            status[pid].append((t['status'], t['business_type'] or ''))
        if pid in props and t['status'] == 'occupied':
            now[pid] |= {c for c in (t['business_type'] or '').split(' ; ') if c in CATS}
    ev = rd('team', 'extractor', 'out', 'evidence.csv')
    rows = []
    for e in ev:
        pid = merged.get(e['property_id'], e['property_id'])
        if pid not in props or not e['year'].isdigit() or not e['decade']:
            continue
        if e['source'].startswith('sponsor') and nr_summary_row(e['text']):
            continue   # NR summary rows dated to the build year (see build_explorer.py)
        if sponsor_only and not e['source'].startswith('sponsor'):
            continue
        if e['use_category'] in CATS and e['use_subcategory'] != GENERIC:
            rows.append((pid, e['use_category'], int(e['year'])))
    parcels = sorted(p for p in props if now.get(p))
    group = {p: props[p]['block_side_id'] for p in parcels}
    # an empty storefront: no tenant row says occupied, and a row says vacant or for lease (a vacant house is not one)
    empty = sorted(p for p in props if not now.get(p) and not any(s == 'occupied' for s, _ in status[p])
                   and any(s in ('vacant', 'for lease') and b != 'residential' for s, b in status[p]))
    left_out = sorted(p for p in props if not now.get(p) and p not in set(empty))
    return dict(parcels=parcels, now={p: now[p] for p in parcels}, records=rows, group=group,
                n_unoccupied=len(props) - len(parcels), empty=empty, left_out=left_out,
                side={p: props[p]['block_side_id'] for p in props}, address={p: props[p]['address'] for p in props})


def nr_summary_row(text):
    """A National Register summary row: dated to the build year, but it states the use as of 2013. Counting it as
    pre-cut-off history lets the outcome leak into the predictor, so both samples leave these rows out."""
    return ('B-5229' in text and text.startswith('Built ca')) or 'Use as of 2013' in text


def other_blocks(include_low=True, keep_nr_summary=False, skip_ids=()):
    """Greenmount parcels outside the frontage, coded blind (outcomes_other_greenmount_2026-10.csv).

    skip_ids leaves out history rows by property_incidents.id; it is used for one sensitivity run only (A8_ROWS)."""
    oc = [r for r in rd('team', 'validation', 'outcomes_other_greenmount_2026-10.csv') if r['included'] == 'yes']
    if not include_low:
        oc = [r for r in oc if r['coding_confidence'] != 'low']
    parcels = sorted(r['property_id'] for r in oc)
    now = {r['property_id']: {c for c in r['use_today'].split(' ; ') if c in CATS} for r in oc}
    group = {r['property_id']: r['block_side'] for r in oc}
    subjects = {s['id']: s for s in rd('subjects.csv')}
    biz = collections.defaultdict(list)
    for link in rd('incident_subjects.csv'):
        s = subjects.get(link['subject_id'])
        if link['relationship'] == 'operated_at' and s and s['subject_type'] == 'business':
            biz[link['property_incident_id']].append(s['name'])
    keep = set(parcels)
    rows = []
    for r in rd('property_incidents.csv'):
        if r['property_id'] not in keep or is_admin(r['source']):
            continue
        if r['id'] in skip_ids:
            continue
        if not keep_nr_summary and nr_summary_row(r['summary']):
            continue   # the leak found in the sponsor's review of 17 Nov 2026: frontage() left these out, this did not
        b = biz.get(r['id'], [])
        if not (b or r['source'] in A_SOURCES or r['category'] in A_CATEGORIES):
            continue
        y = r['occurred_at'][:4]
        if not y.isdigit():
            continue
        c, s, _ = classify(f"{r['summary']} {' '.join(b)}")
        if s == GENERIC and b:
            s = 'named store'
        if c in CATS and s != GENERIC:
            rows.append((r['property_id'], c, int(y)))
    return dict(parcels=parcels, now=now, records=rows, group=group, address={r['property_id']: r['address'] for r in oc})


def decades(records, cut):
    d = collections.defaultdict(lambda: collections.defaultdict(set))
    for pid, c, y in records:
        if y <= cut:
            d[pid][c].add(y // 10 * 10)
    return d


def design(data, cut, depth=False):
    """Rows of (parcel, category index, x, depth, y)."""
    dec = decades(data['records'], cut)
    out = []
    for p in data['parcels']:
        total = len(set().union(*dec[p].values())) if dec.get(p) else 0
        for j, c in enumerate(CATS):
            out.append((p, j, math.log1p(len(dec.get(p, {}).get(c, ()))), math.log1p(total),
                        1.0 if c in data['now'][p] else 0.0))
    return out


# ------------------------------------------------------------------ statistics
def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        if abs(M[i][i]) < 1e-12:
            raise ValueError('singular')
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                for k in range(i, n + 1):
                    M[r][k] -= f * M[i][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def sigmoid(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def fit_logit(X, y, ridge=1e-4, iters=50):
    """Maximum likelihood by Newton's method, with a tiny ridge so a category with no cases stays finite."""
    k = len(X[0])
    beta = [0.0] * k
    for _ in range(iters):
        g = [-ridge * b for b in beta]
        H = [[(ridge if i == j else 0.0) for j in range(k)] for i in range(k)]
        for xi, yi in zip(X, y):
            p = sigmoid(sum(a * b for a, b in zip(xi, beta)))
            w = p * (1 - p)
            for i in range(k):
                if xi[i]:
                    g[i] += (yi - p) * xi[i]
                    for j in range(k):
                        if xi[j]:
                            H[i][j] += w * xi[i] * xi[j]
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-9:
            break
    ll = 0.0
    for xi, yi in zip(X, y):
        p = min(max(sigmoid(sum(a * b for a, b in zip(xi, beta))), 1e-12), 1 - 1e-12)
        ll += yi * math.log(p) + (1 - yi) * math.log(1 - p)
    return beta, ll


def matrix(rows, history=True, depth=False):
    X = []
    for _, j, x, d, _y in rows:
        v = [0.0] * len(CATS)
        v[j] = 1.0
        if depth:
            v.append(d)
        if history:
            v.append(x)
        X.append(v)
    return X, [r[4] for r in rows]


def predict(beta, X):
    return [sigmoid(sum(a * b for a, b in zip(xi, beta))) for xi in X]


def logloss(p, y):
    return -sum(yi * math.log(max(pi, 1e-12)) + (1 - yi) * math.log(max(1 - pi, 1e-12)) for pi, yi in zip(p, y)) / len(y)


def auc(score, y):
    pos = [s for s, t in zip(score, y) if t == 1]
    neg = [s for s, t in zip(score, y) if t == 0]
    if not pos or not neg:
        return None
    wins = sum((a > b) + 0.5 * (a == b) for a in pos for b in neg)
    return wins / (len(pos) * len(neg))


def chi2_sf1(x):
    return math.erfc(math.sqrt(max(x, 0) / 2))


def score_stat(rows, xs):
    """S = sum of x times (y minus the category's share of y): the score for beta under the base model."""
    share = collections.defaultdict(lambda: [0.0, 0])
    for _, j, _x, _d, yv in rows:
        share[j][0] += yv
        share[j][1] += 1
    return sum(x * (r[4] - share[r[1]][0] / share[r[1]][1]) for r, x in zip(rows, xs))


def permutation_p(rows, data, n=N_PERM, seed=SEED):
    """One-sided p for beta > 0: shuffle whole parcel histories among parcels on the same block side."""
    rng = random.Random(seed)
    parcels = data['parcels']
    k = len(CATS)
    hist = {p: [rows[i * k + j][2] for j in range(k)] for i, p in enumerate(parcels)}
    obs = score_stat(rows, [r[2] for r in rows])
    groups = collections.defaultdict(list)
    for p in parcels:
        groups[data['group'][p]].append(p)
    ge = 0
    for _ in range(n):
        perm = {}
        for ps in groups.values():
            sh = ps[:]
            rng.shuffle(sh)
            perm.update(zip(ps, sh))
        xs = [v for p in parcels for v in hist[perm[p]]]
        if score_stat(rows, xs) >= obs - 1e-12:
            ge += 1
    return (ge + 1) / (n + 1), obs


def by_history(rows):
    """Observed against expected (from each category's share) by decades on record: the plain-words table."""
    share = collections.defaultdict(lambda: [0.0, 0])
    for _, j, _x, _d, yv in rows:
        share[j][0] += yv
        share[j][1] += 1
    out = []
    for label, lo, hi in (('none on record', 0, 0), ('1 decade', 1, 1), ('2 or more decades', 2, 99)):
        sel = [r for r in rows if lo <= round(math.expm1(r[2])) <= hi]
        exp = sum(share[r[1]][0] / share[r[1]][1] for r in sel)
        out.append(dict(group=label, pairs=len(sel), present=int(sum(r[4] for r in sel)), expected=round(exp, 1)))
    return out


def analyse(data, cut, perms=N_PERM):
    rows = design(data, cut)
    X1, y = matrix(rows)
    X0, _ = matrix(rows, history=False)
    b1, l1 = fit_logit(X1, y)
    b0, l0 = fit_logit(X0, y)
    Xd, _ = matrix(rows, depth=True)
    Xd0, _ = matrix(rows, history=False, depth=True)
    bd, ld = fit_logit(Xd, y)
    _, ld0 = fit_logit(Xd0, y)
    p_perm, s = permutation_p(rows, data, perms)
    lr = 2 * (l1 - l0)
    lrd = 2 * (ld - ld0)
    with_hist = sum(1 for p in data['parcels'] if any(r[2] > 0 for r in rows if r[0] == p))
    return dict(cut=cut, parcels=len(data['parcels']), parcels_with_history=with_hist, rows=len(rows),
                present=int(sum(y)), beta=round(b1[-1], 3),
                odds_3_decades=round(math.exp(b1[-1] * math.log(4)), 2),
                lr=round(lr, 2), p_lr=round(chi2_sf1(lr) / 2 if b1[-1] > 0 else 1 - chi2_sf1(lr) / 2, 4),
                p_perm=round(p_perm, 4), score=round(s, 3),
                auc_base=round(auc(predict(b0, X0), y), 3), auc_history=round(auc(predict(b1, X1), y), 3),
                beta_with_depth_control=round(bd[-1], 3),
                p_lr_with_depth_control=round(chi2_sf1(lrd) / 2 if bd[-1] > 0 else 1 - chi2_sf1(lrd) / 2, 4),
                by_history=by_history(rows))


def row_loss(p, y):
    return -(y * math.log(max(p, 1e-12)) + (1 - y) * math.log(max(1 - p, 1e-12)))


def gain_interval(p0, p1, y, per=len(CATS), n_boot=N_BOOT, seed=SEED):
    """Mean log-loss gain per row (base minus history) and a 95% interval from a parcel-level bootstrap (review A5).

    Rows come in blocks of `per` for each parcel, as design() writes them. Whole parcels are resampled with
    replacement, not rows, because a parcel's eight rows are not independent. The fitted coefficients stay fixed,
    so the interval covers the choice of test parcels only, not the uncertainty in the frontage fit."""
    d = [sum(row_loss(a, t) - row_loss(b, t) for a, b, t in zip(p0[i:i + per], p1[i:i + per], y[i:i + per]))
         for i in range(0, len(y), per)]
    m = len(d)
    rng = random.Random(seed)
    sims = sorted(sum(rng.choices(d, k=m)) / (m * per) for _ in range(n_boot))
    lo, hi = sims[int(0.025 * n_boot)], sims[max(int(0.975 * n_boot) - 1, 0)]
    return dict(gain=round(sum(d) / len(y), 4), gain_ci95=[round(lo, 4), round(hi, 4)], n_boot=n_boot,
                gain_share_of_resamples_above_zero=round(sum(1 for v in sims if v > 0) / n_boot, 3))


def transfer(train, test, cut, n_boot=N_BOOT, seed=SEED):
    """Fit on one set of parcels, score another without refitting."""
    r_tr, r_te = design(train, cut), design(test, cut)
    X1, y1 = matrix(r_tr)
    X0, _ = matrix(r_tr, history=False)
    b1, _ = fit_logit(X1, y1)
    b0, _ = fit_logit(X0, y1)
    T1, yt = matrix(r_te)
    T0, _ = matrix(r_te, history=False)
    p1, p0 = predict(b1, T1), predict(b0, T0)
    out = dict(cut=cut, logloss_base=round(logloss(p0, yt), 4), logloss_history=round(logloss(p1, yt), 4),
               auc_base=round(auc(p0, yt), 3), auc_history=round(auc(p1, yt), 3),
               beta_train=round(b1[-1], 3), better=logloss(p1, yt) < logloss(p0, yt))
    out.update(gain_interval(p0, p1, yt, n_boot=n_boot, seed=seed))
    out['auc_gain'] = round(auc(p1, yt) - auc(p0, yt), 3)
    return out


def leave_one_side_out(data, cut):
    sides = sorted(set(data['group'].values()))
    ll0 = ll1 = 0.0
    n = 0
    s0, s1, ys = [], [], []
    for s in sides:
        tr = dict(data, parcels=[p for p in data['parcels'] if data['group'][p] != s])
        te = dict(data, parcels=[p for p in data['parcels'] if data['group'][p] == s])
        if not te['parcels']:
            continue
        r_tr, r_te = design(tr, cut), design(te, cut)
        X1, y1 = matrix(r_tr)
        X0, _ = matrix(r_tr, history=False)
        b1, _ = fit_logit(X1, y1)
        b0, _ = fit_logit(X0, y1)
        T1, yt = matrix(r_te)
        T0, _ = matrix(r_te, history=False)
        p1, p0 = predict(b1, T1), predict(b0, T0)
        ll1 += logloss(p1, yt) * len(yt)
        ll0 += logloss(p0, yt) * len(yt)
        n += len(yt)
        s0 += p0
        s1 += p1
        ys += yt
    return dict(cut=cut, sides=len(sides), logloss_base=round(ll0 / n, 4), logloss_history=round(ll1 / n, 4),
                auc_base=round(auc(s0, ys), 3), auc_history=round(auc(s1, ys), 3), better=ll1 < ll0)


def similarity(data_ids):
    """How the other blocks compare with the frontage on what the record says about the buildings."""
    props = {r['id']: r for r in rd('properties.csv')}
    def stats(ids):
        ps = [props[i] for i in ids if i in props]
        yb = sorted(int(p['year_built']) for p in ps if (p['year_built'] or '0').isdigit() and int(p['year_built']) > 1800)
        c1 = sum(1 for p in ps if p['zoning_code'] == 'C-1')
        return dict(parcels=len(ps), c1_share=round(c1 / len(ps), 2) if ps else None,
                    median_year_built=yb[len(yb) // 2] if yb else None)
    return {k: stats(v) for k, v in data_ids.items()}


# ------------------------------------------------------------------ added after the sponsor's review (17 Nov 2026)
def perm_scores(rows, data, n=N_PERM, seed=SEED):
    """The score by use category, as observed and under n shuffles.

    The shuffles are the ones permutation_p() makes: whole parcel histories move among parcels on the same block
    side, from the same seed and in the same order of random draws, so the totals give the same p. A parcel's
    residual (y minus the category's share of y) does not change when histories move, so only the cells that hold
    a history are added up. That is what makes one run for every dropped parcel affordable."""
    rng = random.Random(seed)
    parcels = data['parcels']
    k = len(CATS)
    share = [[0.0, 0] for _ in range(k)]
    for _, j, _x, _d, yv in rows:
        share[j][0] += yv
        share[j][1] += 1
    resid = {p: [rows[i * k + j][4] - share[j][0] / share[j][1] for j in range(k)] for i, p in enumerate(parcels)}
    cells = [(p, j, rows[i * k + j][2]) for i, p in enumerate(parcels) for j in range(k) if rows[i * k + j][2]]
    obs = [0.0] * k
    for p, j, x in cells:
        obs[j] += x * resid[p][j]
    groups = collections.defaultdict(list)
    for p in parcels:
        groups[data['group'][p]].append(p)
    sims = []
    for _ in range(n):
        to = {}
        for ps in groups.values():
            sh = ps[:]
            rng.shuffle(sh)
            to.update(zip(sh, ps))   # the history of parcel sh[i] goes to parcel ps[i]
        s = [0.0] * k
        for q, j, x in cells:
            s[j] += x * resid[to[q]][j]
        sims.append(s)
    return obs, sims


def p_upper(obs, sims):
    """One-sided permutation p: the share of shuffles that score at least as high as the real histories."""
    return (sum(1 for v in sims if v >= obs - 1e-12) + 1) / (len(sims) + 1)


def per_category(data, cut, n=N_PERM, seed=SEED):
    """Where the score comes from (review A3): each use category's part of S, and a plain hit-rate table.

    S is a sum over rows, one row per parcel and use category. A category's contribution is the sum over that
    category's rows of log(1 + decades on record) x (y minus the category's share of y). The contributions add up
    to S. p_perm_category tests one category's contribution alone; p_perm_without leaves that category's rows out
    of S. Both use the shuffles of the main test. They are eight looks at one sample, with no correction."""
    rows = design(data, cut)
    obs, sims = perm_scores(rows, data, n, seed)
    total, tot_sims = sum(obs), [sum(s) for s in sims]
    npar = len(data['parcels'])

    def table(js):
        """Hit rates and the score for a set of categories (one category, or a few taken together)."""
        mine = [r for r in rows if r[1] in js]
        hist = [r for r in mine if r[2] > 0]
        today, hit = int(sum(r[4] for r in mine)), int(sum(r[4] for r in hist))
        rest = len(mine) - len(hist)
        share = {j: sum(r[4] for r in mine if r[1] == j) / npar for j in js}
        part, part_sims = sum(obs[j] for j in js), [sum(s[j] for j in js) for s in sims]
        moves = any(abs(v - part) > 1e-12 for v in part_sims)   # if no shuffle changes it there is nothing to test
        return dict(
            score_contribution=round(part, 3),
            with_history=len(hist), with_history_use_today=hit, hit_rate=round(hit / len(hist), 3) if hist else None,
            expected_from_base_rate=round(sum(share[r[1]] for r in hist), 2),
            use_today=today, base_rate=round(today / len(mine), 3),
            without_history=rest, without_history_use_today=today - hit,
            rate_without_history=round((today - hit) / rest, 3) if rest else None,
            p_perm_category=round(p_upper(part, part_sims), 4) if moves else None,
            score_without=round(total - part, 3),
            p_perm_without=round(p_upper(total - part, [t - v for t, v in zip(tot_sims, part_sims)]), 4))

    return dict(cut=cut, parcels=npar, score=round(total, 3), p_perm=round(p_upper(total, tot_sims), 4), n_perm=n,
                categories=[dict(category=c, **table([j])) for j, c in enumerate(CATS)],
                general_storefront=dict(categories=list(STOREFRONT), **table([CATS.index(c) for c in STOREFRONT])))


def without(data, drop):
    drop = set(drop)
    return dict(data, parcels=[p for p in data['parcels'] if p not in drop])


def leave_one_parcel_out(data, cut, n=N_PERM, seed=SEED, drops=REVIEW_DROPS):
    """How much the result leans on single parcels (review A4): drop each parcel in turn and run the main test again.

    Every run is the whole test on the parcels that are left: the category shares are worked out again and the
    histories are shuffled within block sides n times, from the same seed. `drops` names sets of parcels to drop
    together, by street number on Greenmount Ave; the parcels with automotive use on record are added as one more set."""
    dec = decades(data['records'], cut)

    def run(drop):
        sub = without(data, drop)
        obs, sims = perm_scores(design(sub, cut), sub, n, seed)
        return p_upper(sum(obs), [sum(s) for s in sims]), sum(obs), len(sub['parcels'])

    p_all, _, _ = run([])
    each = []
    for p in data['parcels']:
        pp, s, _ = run([p])
        each.append(dict(property_id=p, address=data['address'][p], block_side=data['group'][p],
                         use_today=sorted(data['now'][p]),
                         decades_on_record={c: len(dec[p][c]) for c in CATS if dec.get(p, {}).get(c)},
                         p_perm=round(pp, 4), below_0_05=pp < 0.05, score=round(s, 3)))
    each.sort(key=lambda d: (-d['p_perm'], d['address']))
    together = {}
    sets = [(key, [p for p in data['parcels'] if any(data['address'][p].startswith(x + ' Greenmount') for x in nums)])
            for key, nums in drops]
    sets.append(('all_with_automotive_history', [p for p in data['parcels'] if dec.get(p, {}).get('automotive')]))
    for key, ids in sets:
        if ids:
            pp, s, left = run(ids)
            together[key] = dict(dropped=[data['address'][p] for p in ids], property_ids=ids, parcels_left=left,
                                 p_perm=round(pp, 4), below_0_05=pp < 0.05, score=round(s, 3))
    ps = [d['p_perm'] for d in each]
    below = sum(1 for d in each if d['below_0_05'])
    se = math.sqrt(0.05 * 0.95 / n)
    return dict(cut=cut, parcels=len(each), n_perm=n, seed=seed, p_all_parcels=round(p_all, 4),
                p_min=min(ps), p_max=max(ps), n_below_0_05=below, n_at_or_above_0_05=len(each) - below,
                mc_standard_error_at_0_05=round(se, 4),
                n_within_2_se_of_0_05=sum(1 for v in ps if abs(v - 0.05) <= 2 * se),
                dropped_together=together, dropped_one_at_a_time=each)


def more_shuffles(data, cut, n=100000, seed=SEED):
    """The main test again with ten times the shuffles, to show how far the p can move with the seed (review A4)."""
    obs, sims = perm_scores(design(data, cut), data, n, seed)
    p = p_upper(sum(obs), [sum(s) for s in sims])
    return dict(cut=cut, n_perm=n, seed=seed, p_perm=round(p, 4), mc_standard_error=round(math.sqrt(p * (1 - p) / n), 4))


def selection_empty_vs_occupied(fr, cut, n=N_PERM, seed=SEED):
    """Do the empty frontage storefronts have the same kind of past as the occupied ones (review A9)?

    The back-test can only use parcels that have a use today; the explorer's suggestions are for parcels that are
    empty. This sets side by side what is on record up to the cut-off for the two groups. Two-sided permutation
    test: the labels "empty" and "occupied" are shuffled across the parcels n times. With about 24 against 38
    parcels it can only find large differences; detectable_difference_80pct_power says roughly how large."""
    dec = decades(fr['records'], cut)

    def feats(p):
        d = {c: v for c, v in dec.get(p, {}).items() if v}
        return [1.0 if d else 0.0, float(len(set().union(*d.values()))) if d else 0.0, float(len(d))] + \
               [1.0 if c in d else 0.0 for c in CATS]

    X = [feats(p) for p in fr['empty'] + fr['parcels']]
    ne, no, m = len(fr['empty']), len(fr['parcels']), 3 + len(CATS)
    tot = [sum(x[f] for x in X) for f in range(m)]

    def sums(idx):
        a = [0.0] * m
        for i in idx:
            for f, v in enumerate(X[i]):
                a[f] += v
        return a

    def diff(a):
        return [a[f] / ne - (tot[f] - a[f]) / no for f in range(m)]

    def mix(d):
        return sum(v * v for v in d[3:])

    a_obs = sums(range(ne))
    obs = diff(a_obs)
    rng = random.Random(seed)
    idx = list(range(ne + no))
    ge, ge_mix = [0] * m, 0
    for _ in range(n):
        rng.shuffle(idx)
        d = diff(sums(idx[:ne]))
        for f in range(m):
            if abs(d[f]) >= abs(obs[f]) - 1e-12:
                ge[f] += 1
        if mix(d) >= mix(obs) - 1e-12:
            ge_mix += 1
    m_e, m_o = [a_obs[f] / ne for f in range(m)], [(tot[f] - a_obs[f]) / no for f in range(m)]
    sd = [math.sqrt((sum((x[f] - m_e[f]) ** 2 for x in X[:ne]) + sum((x[f] - m_o[f]) ** 2 for x in X[ne:]))
                    / (ne + no - 2)) for f in range(m)]
    reach = 2.8 * math.sqrt(1 / ne + 1 / no)   # two-sided 5% test, 80% power, normal approximation

    def row(f, **first):
        return dict(first, empty=round(m_e[f], 3), occupied=round(m_o[f], 3), difference=round(obs[f], 3),
                    p_perm_two_sided=round((ge[f] + 1) / (n + 1), 4),
                    detectable_difference_80pct_power=round(reach * sd[f], 3))

    sides = sorted(set(fr['side'][p] for p in fr['empty'] + fr['parcels']))
    return dict(
        cut=cut, n_empty=ne, n_occupied=no, n_left_out=len(fr['left_out']), n_perm=n, seed=seed,
        measures=[row(0, measure='share with any proven use on record', empty_count=int(a_obs[0]),
                      occupied_count=int(tot[0] - a_obs[0])),
                  row(1, measure='mean decades with a proven use'),
                  row(2, measure='mean number of use categories on record')],
        category_mix=dict(
            statistic='sum over the use categories of the squared difference in shares', value=round(mix(obs), 4),
            p_perm=round((ge_mix + 1) / (n + 1), 4),
            categories=[row(3 + j, category=c, empty_count=int(a_obs[3 + j]), occupied_count=int(tot[3 + j] - a_obs[3 + j]))
                        for j, c in enumerate(CATS)]),
        by_block_side=[dict(block_side_id=s, empty=sum(1 for p in fr['empty'] if fr['side'][p] == s),
                            occupied=sum(1 for p in fr['parcels'] if fr['side'][p] == s)) for s in sides])


REVIEW_NOTES = dict(
    review='sponsor\'s review of 17 November 2026',
    status='Added after the results were seen. These describe the result. They are not part of the decision rule '
           'and were not agreed in advance.',
    per_category='A3. score_contribution: the sum over one use category\'s rows of log(1 + decades on record before '
                 'the cut-off) x (use today, 1 or 0, minus the category\'s share of parcels with that use today). The '
                 'eight contributions add up to the test statistic (score). with_history: parcels with that use on '
                 'record up to the cut-off. hit_rate: the share of those with the use today. base_rate: the share of '
                 'all parcels in the sample with the use today. expected_from_base_rate: with_history x base_rate, '
                 'the hits to expect if history told nothing. p_perm_category: one-sided permutation p for one '
                 'category\'s contribution (null where no shuffle changes it). p_perm_without: the main test with '
                 'that category\'s rows left out. Eight looks at one sample, not corrected. general_storefront takes '
                 'food & drink, retail goods and personal services together; its counts are pairs of a parcel and a use.',
    leave_one_parcel_out='A4. The main test run again with one parcel dropped, for every parcel; n_perm shuffles each, '
                         'same seed. p_all_parcels is the main test from the same code. Near 0.05 a p from n_perm '
                         'shuffles has a Monte Carlo standard error of mc_standard_error_at_0_05, so the count below '
                         '0.05 can move by a few parcels with another seed (n_within_2_se_of_0_05 counts the parcels '
                         'that close to the line). dropped_together: the parcels the review named, by street number. '
                         'other_blocks_more_shuffles: the main test with 100,000 shuffles, to show the p does not '
                         'depend on the seed. The decision still uses the 10,000-shuffle p, as planned.',
    transfer_gain='A5. gain: log loss of the base model minus log loss of the history model on the other blocks, per row '
                  '(nats; positive means history helps). gain_ci95: percentile interval from n_boot resamples of whole '
                  'parcels with replacement, same seed as the main test. The coefficients are fitted once on the '
                  'frontage and held fixed, so the interval does not include the uncertainty of that fit. '
                  'gain_share_of_resamples_above_zero: the share of resamples in which history helps.',
    other_blocks_without_rows_named_in_a8='A8. The main test on the other blocks with two history rows left out '
                                          '(rows_left_out, property_incidents.id). The review named them: each is dated '
                                          'before a garage came and is coded automotive from a sentence about the later '
                                          'use. A rough sensitivity run. It is not the fix: the fix is to code every row '
                                          'from the use stated at its date, and then to run the test again.',
    selection_empty_vs_occupied='A9. Frontage parcels, all sources. empty: no tenant row says occupied and one says '
                                'vacant or for lease (houses left out). occupied: the back-test sample. A proven use is a '
                                'record that states a use in one of the eight categories (not a generic store label). '
                                'p_perm_two_sided: labels shuffled across the parcels. A description, not a test agreed in '
                                'advance; with groups this small only large differences can be found '
                                '(detectable_difference_80pct_power, a normal approximation).')


def main():
    fr, frs, ob = frontage(), frontage(sponsor_only=True), other_blocks()
    ob_hi = other_blocks(include_low=False)
    ob_leak = other_blocks(keep_nr_summary=True)   # as first run and reported (p = 0.023), kept for the record
    res = dict(
        written_by='team/validation/backtest.py', plan='team/validation/PLAN_backtest_v2.md',
        categories=CATS, permutations=N_PERM, seed=SEED,
        frontage=[analyse(fr, c) for c in CUTS],
        frontage_sponsor_only=[analyse(frs, c) for c in CUTS],
        other_blocks=[analyse(ob, c) for c in CUTS],
        other_blocks_without_low_confidence=[analyse(ob_hi, c) for c in CUTS],
        other_blocks_before_leak_fix=[analyse(ob_leak, c) for c in CUTS],
        transfer_frontage_sponsor_to_other=[transfer(frs, ob, c) for c in CUTS],
        transfer_frontage_all_to_other=[transfer(fr, ob, c) for c in CUTS],
        frontage_leave_one_side_out=[leave_one_side_out(fr, c) for c in CUTS],
        similarity=similarity({'frontage': fr['parcels'], 'other_blocks': ob['parcels']}),
    )
    o, t = res['other_blocks'][0], res['transfer_frontage_sponsor_to_other'][0]
    res['decision'] = dict(
        rule='other blocks, 1960: permutation p < 0.05 and lower held-out log loss with history (transfer test)',
        p_perm=o['p_perm'], transfer_better=t['better'],
        passes=bool(o['p_perm'] < 0.05 and t['better']))
    # added after the sponsor's review of 17 Nov 2026; nothing above this line is changed by it
    res['added_after_review'] = REVIEW_NOTES
    res['per_category'] = dict(
        other_blocks=[per_category(ob, c) for c in CUTS],
        other_blocks_before_leak_fix=[per_category(ob_leak, c) for c in CUTS],
        frontage=[per_category(fr, c) for c in CUTS],
        frontage_sponsor_only=[per_category(frs, c) for c in CUTS])
    res['leave_one_parcel_out'] = [leave_one_parcel_out(ob, c) for c in CUTS]
    res['other_blocks_more_shuffles'] = [more_shuffles(ob, c) for c in CUTS]
    ob_a8 = other_blocks(skip_ids=A8_ROWS)
    res['other_blocks_without_rows_named_in_a8'] = dict(
        rows_left_out=list(A8_ROWS), results=[analyse(ob_a8, c) for c in CUTS])
    res['selection_empty_vs_occupied'] = [selection_empty_vs_occupied(fr, c) for c in CUTS]
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'backtest_v2.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(res, fh, indent=1)
    for k in ('frontage', 'frontage_sponsor_only', 'other_blocks', 'other_blocks_without_low_confidence'):
        for a in res[k]:
            print(f"{k:38s} cut {a['cut']}: parcels {a['parcels']} (with history {a['parcels_with_history']}), "
                  f"beta {a['beta']}, p_perm {a['p_perm']}, p_lr {a['p_lr']}, AUC {a['auc_base']} -> {a['auc_history']}, "
                  f"depth-controlled p {a['p_lr_with_depth_control']}")
    for k in ('transfer_frontage_sponsor_to_other', 'transfer_frontage_all_to_other', 'frontage_leave_one_side_out'):
        for a in res[k]:
            print(f"{k:38s} cut {a['cut']}: log loss {a['logloss_base']} -> {a['logloss_history']}, "
                  f"AUC {a['auc_base']} -> {a['auc_history']}, better {a['better']}")
    print('decision:', res['decision'])
    print('-- added after the review of 17 Nov 2026 (descriptions, not part of the rule)')
    for a in res['transfer_frontage_sponsor_to_other']:
        print(f"transfer gain (sponsor records)        cut {a['cut']}: {a['gain']} nats per row, 95% interval "
              f"{a['gain_ci95'][0]} to {a['gain_ci95'][1]} ({a['n_boot']} parcel resamples)")
    for a in res['per_category']['other_blocks']:
        parts = ', '.join(f"{c['category']} {c['score_contribution']} ({c['with_history_use_today']}/{c['with_history']}"
                          f" vs base {c['base_rate']})" for c in a['categories'])
        print(f"per category, other blocks             cut {a['cut']}: score {a['score']} = {parts}")
    for a in res['leave_one_parcel_out']:
        print(f"leave one parcel out, other blocks     cut {a['cut']}: p from {a['p_min']} to {a['p_max']}, "
              f"{a['n_below_0_05']} of {a['parcels']} below 0.05; dropped together: "
              + ', '.join(f"{k} p {v['p_perm']}" for k, v in a['dropped_together'].items()))
    for a in res['other_blocks_more_shuffles']:
        print(f"main test with {a['n_perm']} shuffles         cut {a['cut']}: p {a['p_perm']} "
              f"(Monte Carlo standard error {a['mc_standard_error']})")
    for a in res['other_blocks_without_rows_named_in_a8']['results']:
        print(f"other blocks, two A8 rows left out     cut {a['cut']}: p_perm {a['p_perm']}, score {a['score']}")
    for a in res['selection_empty_vs_occupied']:
        print(f"empty against occupied, frontage       cut {a['cut']}: {a['n_empty']} empty, {a['n_occupied']} occupied; "
              + '; '.join(f"{r['measure']} {r['empty']} vs {r['occupied']} (p {r['p_perm_two_sided']})" for r in a['measures'])
              + f"; category mix p {a['category_mix']['p_perm']}")


if __name__ == '__main__':
    main()
