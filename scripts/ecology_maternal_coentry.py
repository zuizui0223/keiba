"""Aggregate maternal co-entry under frozen female rank20 margins."""
from collections import Counter, defaultdict
from itertools import combinations
from math import ceil, comb, prod
from pathlib import Path
import json
import sys
import numpy as np


def count_stats(e, dam, sire, cells, draws=9999):
    members = defaultdict(list)
    block = {}
    margins = []
    for k, ix in enumerate(cells):
        block.update((i, k) for i in ix)
        margins.append((len(ix), int(e[ix].sum())))
    assert sorted(block) == list(range(len(e))) and sum(map(len, cells)) == len(e)
    for i, d in enumerate(dam):
        members[d].append(i)

    def joint(indices, success=True):
        terms = []
        for k, r in Counter(block[i] for i in indices).items():
            n, m = margins[k]
            terms.append(comb(m if success else n-m, r) / comb(n, r))
        return prod(terms)

    pairs = [p for ids in members.values() for p in combinations(ids, 2)]
    a, b = np.array(pairs, dtype=int).reshape(-1, 2).T
    diff = sire[a] != sire[b]
    q = np.array([joint(p) for p in pairs])
    expected = [q.sum(), q[diff].sum(),
                sum(1-joint(ids, False) for ids in members.values())]
    _, labels = np.unique(dam, return_inverse=True)

    def stats(z):
        both = z[a] * z[b]
        return [int(both.sum()), int(both[diff].sum()),
                int(np.count_nonzero(np.bincount(labels, weights=z)))]

    observed = stats(e)
    assert observed[0] == int(e.sum())-observed[2]+sum(
        comb(int(e[ids].sum())-1, 2) for ids in members.values() if e[ids].sum())
    rng = np.random.default_rng(182018)
    sims = []
    for _ in range(draws):
        z = e.copy()
        for ix, (n, m) in zip(cells, margins):
            if 0 < m < n:
                z[ix] = rng.permutation(e[ix])
        sims.append(stats(z))
    result = dict(candidates=len(e), positives=int(e.sum()), dams=len(members),
                  pairs=len(pairs), different_sire_pairs=int(diff.sum()), draws=draws)
    for j, name in enumerate(('both', 'different_sire_both', 'represented_dams')):
        x = np.asarray(sims)[:, j]
        result[name] = dict(observed=observed[j], expected=float(expected[j]),
                            central95=np.quantile(x, [.025, .975]).tolist(),
                            tail=(1+int(np.sum(x <= observed[j] if j == 2 else x >= observed[j])))/(draws+1))
    return result


def test():
    e = np.array([1, 1, 0, 1, 0, 0])
    d = np.array([0, 0, 0, 1, 1, 2])
    s = np.array([1, 1, 2, 3, 4, 5])
    c = [np.arange(3), np.arange(3, 6)]
    r = count_stats(e, d, s, c, 10)
    assert r['both']['observed'] == 1 and r['different_sire_both']['observed'] == 0
    assert abs(r['different_sire_both']['expected']-2/3) < 1e-10
    assert r['represented_dams']['expected'] == 2
    c = [np.array([0, 1, 3]), np.array([2, 4, 5])]
    r = count_stats(e, d, s, c, 10)
    assert r['both']['expected'] == 1 and r['represented_dams']['expected'] == 2


def exhaustive():
    from itertools import product
    rng=np.random.default_rng(77)
    for k in range(30):
        d=rng.integers(0,5,9)
        s=rng.integers(0,3,9)
        c=[np.arange(4),np.arange(4,9)]
        e=rng.integers(0,2,9)
        out=count_stats(e,d,s,c,2)
        rows=[]
        for x,y in product(*(combinations(i,int(e[i].sum())) for i in c)):
            z=x+y
            pairs=[(i,j) for i,j in combinations(z,2) if d[i]==d[j]]
            rows.append([len(pairs),sum(s[i]!=s[j] for i,j in pairs),len(set(d[list(z)]))])
        assert np.allclose(np.mean(rows,axis=0),[out[n]['expected'] for n in ('both','different_sire_both','represented_dams')])
    print('30 exhaustive checks passed')


def run(path):
    import ecology_family_opportunity_comparison as old
    old.horse_panel(path)
    data = old.horse.load(path)
    cap = {}
    old.horse.representation(data, candidate_hook=lambda c: cap.update(c=c))
    c = cap['c']
    prof, _ = old.profiles(data, c)
    a = c.loc[c.sex.eq('female')].copy()
    a['W'] = a.W.gt(0).astype(int)
    a, e, _, _, cells = old.design(a)
    dam, sire = (a.horse.map(prof[k]).to_numpy() for k in ('dam', 'sire'))
    part = old.prior.split(a, cells, 'perf', lambda n: ceil(n/20))
    result = count_stats(e, dam, sire, part)
    assert [result[k] for k in ('candidates','positives','dams','pairs')] == [4981,1863,4089,973]
    print(json.dumps(result, allow_nan=False))


if __name__ == '__main__':
    test()
    exhaustive()
    if len(sys.argv) > 1:
        run(Path(sys.argv[1]))
