"""Why back-test v2 misses p < 0.05 at the 1960 cut-off: diagnostics, not a new test.

Run from anywhere (standard library only, about a minute):   python3 team/validation/diagnostics.py
Output: team/validation/out/diagnostics.json, quoted in README.md under "Why the test did not pass".

Nothing here changes the decision in out/backtest_v2.json. The rule agreed on 9 November 2026 is the test in
backtest.py at the 1960 cut-off, and it does not pass. These runs were made after the result was known, to explain it:

1. evidence   how many building-use pairs carry a record in each sample, and how far the score is from the bar
2. leak       which pairs the leak fix changed, and how many of them had the use today
3. cut-offs   what the 1941-1960 records add (the test passes at 1940 and not at 1960)
4. power      if history had an effect of a given size, how often would this test find it?
5. miscoding  how much power is lost when a share of history rows carry the wrong use
6. one row    how far one coding decision moves p, in either direction

Power is simulated: the eight uses keep their observed frequencies, each parcel keeps its record, and use today
is drawn with log-odds raised by beta x log(1 + decades on record). It is a guide to the size of effect this
sample could detect, not a property of the street.
"""
import collections
import json
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import backtest as B  # noqa: E402

K = len(B.CATS)
SEED = 20261118
ALPHA = 0.05


def arrays(data, cut):
    """X[parcel][use] = log(1 + decades on record), Y[parcel][use] = 1 if the use is there today, block-side groups."""
    rows = B.design(data, cut)
    n = len(data['parcels'])
    X = [[rows[i * K + j][2] for j in range(K)] for i in range(n)]
    Y = [[rows[i * K + j][4] for j in range(K)] for i in range(n)]
    g = collections.defaultdict(list)
    for i, p in enumerate(data['parcels']):
        g[data['group'][p]].append(i)
    return X, Y, list(g.values())


def draw_perms(groups, n_par, n, rng):
    """perm[p] = the parcel whose history parcel p receives; histories move only within a block side."""
    out = []
    for _ in range(n):
        perm = list(range(n_par))
        for g in groups:
            sh = g[:]
            rng.shuffle(sh)
            for a, b in zip(g, sh):
                perm[a] = b
        out.append(perm)
    return out


def test(X, Y, perms):
    """The score of backtest.score_stat and its permutation distribution, written so that many runs are cheap."""
    n = len(X)
    share = [sum(Y[i][j] for i in range(n)) / n for j in range(K)]
    R = [[Y[i][j] - share[j] for j in range(K)] for i in range(n)]
    nz = {a: [(j, x) for j, x in enumerate(X[a]) if x] for a in range(n)}
    M = {a: [sum(x * R[b][j] for j, x in v) for b in range(n)] for a, v in nz.items() if v}
    obs = sum(M[a][a] for a in M)
    sims = [sum(M[q][p] for p, q in enumerate(perm) if q in M) for perm in perms]
    ge = sum(s >= obs - 1e-12 for s in sims)
    sd = statistics.pstdev(sims)
    return dict(score=obs, p=(ge + 1) / (len(sims) + 1), null_sd=sd, z=obs / sd if sd else 0.0,
                bar=sorted(sims)[int(math.ceil((1 - ALPHA) * len(sims))) - 1])


def evidence(samples, n_perm=10000):
    out = []
    for name, data in samples:
        for cut in B.CUTS:
            X, Y, groups = arrays(data, cut)
            t = test(X, Y, draw_perms(groups, len(X), n_perm, random.Random(SEED)))
            n = len(X)
            share = [sum(Y[i][j] for i in range(n)) / n for j in range(K)]
            has = [(i, j) for i in range(n) for j in range(K) if X[i][j]]
            out.append(dict(sample=name, cut=cut, parcels=n, parcels_with_history=sum(any(r) for r in X),
                            pairs_with_a_record=len(has), hits=int(sum(Y[i][j] for i, j in has)),
                            expected_hits=round(sum(share[j] for _, j in has), 1), uses_today=int(sum(map(sum, Y))),
                            score=round(t['score'], 2), null_sd=round(t['null_sd'], 2), z=round(t['z'], 2),
                            score_needed_for_p_0_05=round(t['bar'], 2), p_perm=round(t['p'], 4), n_perm=n_perm))
    return out


def leak(fixed, leaky, cut=1960):
    X1, Y, _ = arrays(fixed, cut)
    X0, _, _ = arrays(leaky, cut)
    n = len(X1)
    share = [sum(Y[i][j] for i in range(n)) / n for j in range(K)]
    rows = []
    for i in range(n):
        for j in range(K):
            if abs(X0[i][j] - X1[i][j]) > 1e-9:
                rows.append(dict(address=fixed['address'][fixed['parcels'][i]], use=B.CATS[j],
                                 decades_before_fix=round(math.expm1(X0[i][j])), decades_after_fix=round(math.expm1(X1[i][j])),
                                 use_today=bool(Y[i][j]), score_lost=round((X0[i][j] - X1[i][j]) * (Y[i][j] - share[j]), 2)))
    return dict(cut=cut, pairs_changed=len(rows), of_which_use_today=sum(r['use_today'] for r in rows),
                score_lost=round(sum(r['score_lost'] for r in rows), 2), pairs=rows)


def cut_offs(data):
    X6, Y, _ = arrays(data, 1960)
    X4, _, _ = arrays(data, 1940)
    n = len(X6)
    share = [sum(Y[i][j] for i in range(n)) / n for j in range(K)]
    new = [(i, j) for i in range(n) for j in range(K) if X6[i][j] and not X4[i][j]]
    deeper = [(i, j) for i in range(n) for j in range(K) if X4[i][j] and X6[i][j] > X4[i][j] + 1e-9]
    gain = sum((X6[i][j] - X4[i][j]) * (Y[i][j] - share[j]) for i in range(n) for j in range(K))
    return dict(records_1941_to_1960=sum(1 for _, _, y in data['records'] if 1940 < y <= 1960),
                new_pairs=len(new), new_pairs_with_use_today=int(sum(Y[i][j] for i, j in new)),
                pairs_made_deeper=len(deeper), deeper_pairs_with_use_today=int(sum(Y[i][j] for i, j in deeper)),
                score_added=round(gain, 2), new_pairs_by_use=dict(collections.Counter(B.CATS[j] for _, j in new)))


def base_logits(data, cut=1960):
    rows = B.design(data, cut)
    b0, _ = B.fit_logit(*B.matrix(rows, history=False))
    b1, _ = B.fit_logit(*B.matrix(rows))
    return b0[:K], b1[-1]


def simulate_y(X, alpha, beta, rng):
    return [[1.0 if rng.random() < B.sigmoid(alpha[j] + beta * x) else 0.0 for j, x in enumerate(row)] for row in X]


def power(data, betas, n_sim=500, n_perm=500, cut=1960, corrupt_rate=0.0):
    """Share of simulated outcomes in which the permutation test gives p < 0.05, for each true effect beta."""
    X, _, groups = arrays(data, cut)
    alpha, _ = base_logits(data, cut)
    rng = random.Random(SEED)
    perms = draw_perms(groups, len(X), n_perm, rng)
    out = []
    for beta in betas:
        wins, zs = 0, []
        for _ in range(n_sim):
            Y = simulate_y(X, alpha, beta, rng)
            t = test(corrupt(X, corrupt_rate, rng) if corrupt_rate else X, Y, perms)
            wins += t['p'] < ALPHA
            zs.append(t['z'])
        pw = wins / n_sim
        out.append(dict(beta=round(beta, 3), odds_for_3_decades=round(math.exp(beta * math.log(4)), 1), power=round(pw, 2),
                        mc_standard_error=round(math.sqrt(max(pw * (1 - pw), 1e-9) / n_sim), 3), mean_z=round(statistics.mean(zs), 2)))
    return dict(cut=cut, parcels=len(X), n_sim=n_sim, n_perm=n_perm, miscoded_share=corrupt_rate, by_effect=out)


def power_more_parcels(data, betas, times=(2, 3, 4), n_sim=300, n_perm=400, cut=1960):
    """Power if there were 2, 3 or 4 times as many parcels with records like these: the sample is copied, each copy
    with its own block sides. Simulated directly; a square-root rule from the mean z came out too hopeful."""
    X, _, groups = arrays(data, cut)
    alpha, _ = base_logits(data, cut)
    rng = random.Random(SEED + 1)
    out = []
    for t in times:
        Xt = [row for _ in range(t) for row in X]
        gt = [[i + c * len(X) for i in g] for c in range(t) for g in groups]
        perms = draw_perms(gt, len(Xt), n_perm, rng)
        for beta in betas:
            wins = sum(test(Xt, simulate_y(Xt, alpha, beta, rng), perms)['p'] < ALPHA for _ in range(n_sim))
            out.append(dict(parcels=len(Xt), times=t, beta=round(beta, 3), power=round(wins / n_sim, 2),
                            mc_standard_error=round(math.sqrt(max(wins / n_sim * (1 - wins / n_sim), 1e-9) / n_sim), 3)))
    return dict(cut=cut, n_sim=n_sim, n_perm=n_perm, rows=out)


def corrupt(X, rate, rng):
    """Each decade of a use on record is moved to another use with probability `rate`: a miscoded history row."""
    out = []
    for row in X:
        d = [0] * K
        for j, x in enumerate(row):
            for _ in range(round(math.expm1(x))):
                jj = j
                if rng.random() < rate:
                    jj = rng.choice([c for c in range(K) if c != j])
                d[jj] += 1
        out.append([math.log1p(v) for v in d])
    return out


def one_row(data, cut=1960, n_perm=4000):
    """How far one coding decision moves p: one use today recoded as absent, or one use on record recoded as present."""
    X, Y, groups = arrays(data, cut)
    perms = draw_perms(groups, len(X), n_perm, random.Random(SEED))
    base = test(X, Y, perms)['p']
    drop, add = [], []
    for i in range(len(X)):
        for j in range(K):
            if not X[i][j]:
                continue
            Y2 = [r[:] for r in Y]
            Y2[i][j] = 0.0 if Y[i][j] else 1.0
            rec = dict(address=data['address'][data['parcels'][i]], use=B.CATS[j], p_perm=round(test(X, Y2, perms)['p'], 3))
            (drop if Y[i][j] else add).append(rec)
    drop.sort(key=lambda r: -r['p_perm'])
    ps = sorted(r['p_perm'] for r in add)
    return dict(cut=cut, n_perm=n_perm, p_as_coded=round(base, 4),
                one_hit_removed=dict(n=len(drop), p_min=drop[-1]['p_perm'], p_max=drop[0]['p_perm'], n_below_0_05=sum(r['p_perm'] < ALPHA for r in drop), each=drop),
                one_hit_added=dict(n=len(add), p_min=ps[0], p_max=ps[-1], n_below_0_05=sum(p < ALPHA for p in ps)))


def build(n_sim=500, n_perm=500):
    ob, obl = B.other_blocks(), B.other_blocks(keep_nr_summary=True)
    fr, frs = B.frontage(), B.frontage(sponsor_only=True)
    _, b_other = base_logits(ob)
    _, b_front = base_logits(fr)
    _, b_front_s = base_logits(frs)
    betas = [0.0, 0.25, 0.5, b_other, b_front, 1.0, 1.25, 1.5, 2.0]
    return dict(
        about='Diagnostics made after the result was known, to explain it. They do not change the decision in backtest_v2.json.',
        seed=SEED,
        evidence=evidence([('other blocks (the test)', ob), ('other blocks, before the leak fix', obl),
                           ('frontage, all sources', fr), ('frontage, sponsor records only', frs)]),
        leak=leak(ob, obl),
        cut_offs=cut_offs(ob),
        fitted_effects=dict(other_blocks=round(b_other, 3), frontage_all_sources=round(b_front, 3), frontage_sponsor_only=round(b_front_s, 3),
                            note='log-odds per unit of log(1 + decades on record), 1960 cut-off; the frontage figure comes from the sample the model was chosen on'),
        power=power(ob, betas, n_sim, n_perm),
        power_with_more_parcels=power_more_parcels(ob, [b_other, b_front]),
        power_with_miscoded_history=[power(ob, [b_front], n_sim, n_perm, corrupt_rate=r) for r in (0.23, 0.32)],
        one_row=one_row(ob))


def main():
    out = build()
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'diagnostics.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1)
        fh.write('\n')
    for e in out['evidence']:
        if e['cut'] == 1960:
            print(f"{e['sample']:34s} pairs with a record {e['pairs_with_a_record']:3d}, hits {e['hits']:2d} (expected {e['expected_hits']}), "
                  f"score {e['score']} against a bar of {e['score_needed_for_p_0_05']}, p {e['p_perm']}")
    print('leak fix:', out['leak']['pairs_changed'], 'pairs changed,', out['leak']['of_which_use_today'], 'had the use today')
    print('power:', [(r['beta'], r['power']) for r in out['power']['by_effect']])
    print('one hit removed: p', out['one_row']['one_hit_removed']['p_min'], 'to', out['one_row']['one_hit_removed']['p_max'],
          '; one hit added: p', out['one_row']['one_hit_added']['p_min'], 'to', out['one_row']['one_hit_added']['p_max'])


if __name__ == '__main__':
    sys.exit(main())
