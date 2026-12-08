"""Reconstruct the passive strip port-edge table and check its whole components."""
import json
import sys
from collections import Counter
from itertools import permutations, product
from pathlib import Path

from check_strip import NATIVE, attainable, reps

POS = (1, 2, 5, 6)
NEG = (0, 3, 4, 7)
ABSENT = -1
INTERIOR = 8  # Used only after each concrete cap query has been evaluated.


def siblings(neg, pos):
    return (neg, pos) in ((0, 1), (4, 5))


def demand(left, right, i, j, h, k):
    ends = [list(NATIVE), list(NATIVE)]
    inside = [[1] * left, [1] * right]
    # Flip the endpoints, and require proper seams there and at their
    # unchanged cross-owner port neighbours. Each code here is a sign * 2.
    for port, code in ((i, 2), (j, 0), (h, 2), (k, 0)):
        if port == ABSENT:
            continue
        if port < 8:
            ends[port // 4][port % 4] = code
        elif port - 8 < left:
            inside[0][port - 8] = code
        else:
            inside[1][port - 8 - left] = code
    return attainable(ends, inside, 0)


def classify_edges():
    compressed = list(reps())
    failures = Counter()
    totals = Counter()
    for (lm, left), (rm, right) in product(compressed, repeat=2):
        mark_count = len(lm) + len(rm)
        if mark_count > 2:
            continue
        marked = tuple(8 + n for n in lm) + tuple(8 + left + n for n in rm)
        negative = NEG + marked
        for i in negative:
            for k in (ABSENT,) + negative:
                if i == k or any(p != i and p != k for p in marked):
                    continue
                for j in POS:
                    if siblings(i, j) or siblings(k, j):
                        continue
                    for h in (ABSENT,) + POS:
                        if h == j or siblings(i, h):
                            continue
                        totals[mark_count] += 1
                        if not demand(left, right, i, j, h, k):
                            failures[min(i, INTERIOR), j, h, min(k, INTERIOR)] += 1
    return totals, failures


def negative_sequences(length):
    # Every occurrence of INTERIOR stands for its own distinct negative port.
    # Only the four named negative terminals must be used at most once.
    for sequence in product(NEG + (INTERIOR,), repeat=length):
        named = [p for p in sequence if p != INTERIOR]
        if len(set(named)) == len(named):
            yield sequence


def components(length, cycle):
    # A path is identified with its reversal. A cycle is identified under the
    # dihedral action. The generator retains even impossible sibling-adjacent
    # words, which enlarges the set of possible physical components.
    for first_positive in (False, True):
        pos_indices = tuple(range(0 if first_positive else 1, length, 2))
        for positive in permutations(POS, len(pos_indices)):
            for negative in negative_sequences(length - len(pos_indices)):
                word = [None] * length
                word[pos_indices[0]::2] = positive
                word[1 - pos_indices[0]::2] = negative
                word = tuple(word)
                if word > word[::-1]:
                    continue
                if cycle and any(word > side[r:] + side[:r]
                                 for side in (word, word[::-1]) for r in range(length)):
                    continue
                yield word


def edge_profiles(word, cycle):
    for t in range(len(word) if cycle else len(word) - 1):
        s = (t + 1) % len(word)
        a, b = word[t], word[s]
        previous = word[t - 1] if t > 0 or cycle else ABSENT
        following = word[(s + 1) % len(word)] if s + 1 < len(word) or cycle else ABSENT
        if a in NEG or a == INTERIOR:
            yield (a, b, previous, following)
        else:
            yield (b, a, following, previous)


def run():
    totals, failures = classify_edges()
    counts = {}
    counterexamples = []
    for cycle, lengths in [(False, range(2, 10)), (True, (6, 8))]:
        for length in lengths:
            examined = 0
            for word in components(length, cycle):
                examined += 1
                if all(p in failures for p in edge_profiles(word, cycle)):
                    counterexamples.append(dict(word=word, cycle=cycle))
            counts[('cycle' if cycle else 'path') + str(length)] = examined
    report = dict(profiles_by_interior_marks=dict(totals),
                  total_queries=sum(totals.values()), failed_queries=sum(failures.values()),
                  anonymous_failed_types=len(failures),
                  failed_types_with_multiplicity=[[*p, n] for p, n in sorted(failures.items())],
                  components_before_filter=counts, all_bad_components=counterexamples)
    print(json.dumps(report, indent=2))
    if counterexamples:
        raise RuntimeError("an anonymous all-bad component survived")


if __name__ == '__main__':
    run()
