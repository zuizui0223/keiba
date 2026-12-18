"""Exact maternal founder concentration under repeated sibling co-selection.

Run with Python 3.10+ from any directory. No input data or external packages.
See docs/research/MATERNAL_FOUNDER_RECURRENCE_20261218.md.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import comb


def transitions(state, w):
    # Each entry is one mother with two distinct candidate daughters.
    # Equal founder labels never merge immediate mothers in the sampling law.
    counts = defaultdict(int)
    for chosen in combinations(range(8), 4):
        mothers = [i // 2 for i in chosen]
        pairs = 4 - len(set(mothers))
        target = tuple(sorted(state[i] for i in mothers))
        counts[target] += w ** pairs
    total = sum(counts.values())
    assert total == 16 + 48 * w + 6 * w**2
    return {s: F(n, total) for s, n in counts.items() if n}


def match(state):
    return F(sum(comb(2 * state.count(i), 2) for i in set(state)), 28)


def replay(label, weights):
    dist = {(0, 1, 2, 3): F(1)}
    expected = F(1, 7)
    for t in range(11):
        assert sum(dist.values()) == 1
        c = sum(prob * match(state) for state, prob in dist.items())
        assert c == expected
        if t in (0, 1, 2, 5, 10):
            fixed = sum(prob for s, prob in dist.items() if len(set(s)) == 1)
            retained = sum(prob * len(set(s)) for s, prob in dist.items())
            print(f"{label},{t},{float(c):.8f},"
                  f"{float(retained):.8f},{float(fixed):.8f}")
        if t == 10:
            break
        w = weights[t]
        p = F(48*w + 12*w*w, 6*(16 + 48*w + 6*w*w))
        expected += p * (1 - expected)
        nxt = defaultdict(F)
        for state, prob in dist.items():
            for target, q in transitions(state, w).items():
                nxt[target] += prob * q
        dist = nxt


if __name__ == "__main__":
    print("schedule,round,founder_match,mean_founders,fixation")
    for weight in (0, 1, 4):
        replay(str(weight), [weight] * 10)
    replay("pulse", [4] + [1] * 9)
