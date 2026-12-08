"""Independent active-port case generation for the pinned bow-tie strip.

Run with Python 3.9+. Uses only the previously independent literal cap/transfer
engine. The four roles on the left have labels 0..3; those on the right 4..7.
Labels from 8 on name selected distinct retired (negative) cells in order.
"""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

import check_strip as cap


def sign_bit(i):
    return int(i in (1, 2, 5, 6))


def siblings(i, j):
    return {i, j} in ({0, 1}, {4, 5})


def options(i, labels):
    # An ordinary spare and an actual opposite-sign sibling both omit its
    # explicit guard under the H09 sibling lemma. Handle them in one class.
    return (None,) + tuple(j for j in labels
                           if sign_bit(i) != sign_bit(j) and not siblings(i, j))


def representative_sides(k):
    """Marked cells survive; each unmarked gap independently has length 0..7."""
    for gaps in product(range(8), repeat=k + 1):
        marked = tuple(sum(gaps[:j + 1]) + j for j in range(k))
        yield sum(gaps) + k, marked


def requests(nl, nr):
    marked = set(range(8, 8 + nl + nr))
    labels = tuple(range(8 + nl + nr))
    private = [(i, z) for i in labels for z in options(i, labels)
               if marked <= {i, z}]
    twins = []
    for i, j in combinations(labels, 2):
        if sign_bit(i) != sign_bit(j):
            continue
        for z, y in product(options(i, labels), options(j, labels)):
            if z is not None and z == y:
                continue  # would form the square i–m–j–z
            if marked <= {i, j, z, y}:
                twins.append((i, j, z, y))
    return private, twins


def main():
    total = Counter()
    exceptions = Counter()
    for nl, nr in ((0, 0), (1, 0), (0, 1), (2, 0), (0, 2), (1, 1)):
        private, twins = requests(nl, nr)
        for (left_len, left_marks), (right_len, right_marks) in product(
                representative_sides(nl), representative_sides(nr)):
            index = [(s, k) for s in (0, 1) for k in range(4)]
            index.extend((0, 4 + k) for k in left_marks)
            index.extend((1, 4 + k) for k in right_marks)

            @lru_cache(None)
            def query(changed, guarded, excess):
                ends = [list(cap.NATIVE), list(cap.NATIVE)]
                retired = [[1] * left_len, [1] * right_len]
                for i in changed | guarded:
                    s, k = index[i]
                    code = 2 * (sign_bit(i) ^ (i in changed)) + (i not in guarded)
                    if k < 4:
                        ends[s][k] = code
                    else:
                        retired[s][k - 4] = code
                return cap.attainable(ends, retired, excess)

            def test(flips, guards, excess=0):
                return query(frozenset(flips), frozenset(g for g in guards if g is not None), excess)

            for i, z in private:
                total["private"] += 1
                if not test((i,), (i, z)):
                    exceptions[i, z] += 1
            for i, j, z, y in twins:
                total["twin profiles"] += 1
                first = test((i,), (i, j, z))
                second = test((j,), (i, j, y))
                if first and second:
                    total["both single choices work"] += 1
                elif first or second:
                    total["one single choice works"] += 1
                else:
                    total["third choices needed"] += 1
                    excess = 2 if sign_bit(i) else -2
                    if not test((i, j), (i, j, z, y), excess):
                        raise AssertionError(("twin", left_len, right_len, index, i, j, z, y))
            if not (nl or nr) and left_len + right_len:
                for b, d in ((1, 3), (5, 7)):
                    for w in (None,) + tuple(i for i in (1, 2, 5, 6) if i != b):
                        total["positive sign change"] += 1
                        if not test((b, d), (d, w), -2):
                            raise AssertionError(("opposite", left_len, right_len, b, d, w))
            query.cache_clear()
    print(dict(total))
    print("Rejected ordered private (source, spare) pairs:", sorted(exceptions.items()))
    assert total["private"] == 11520 and total["positive sign change"] == 504
    assert exceptions == {(0, 2): 64, (1, 3): 64, (4, 6): 64, (5, 7): 64}
    assert (total["twin profiles"], total["both single choices work"],
            total["one single choice works"], total["third choices needed"]) == (
                551808, 517504, 31232, 3072)
    assert total["twin profiles"] == sum(total[k] for k in (
        "both single choices work", "one single choice works", "third choices needed"))


if __name__ == "__main__":
    main()
