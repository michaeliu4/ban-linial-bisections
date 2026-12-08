"""Independent finite strip check. Run with Python 3.9 or later, without inputs."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
import json

# A terminal entry is 2 * external sign + maximum external seam equalities.
# Order (a,b,c,d) and body vertex labels follow the bow-tie definition.
NATIVE = (1, 3, 3, 1)
SEED_EDGES = ((0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6),
              (3, 7), (4, 6), (5, 7), (4, 8), (5, 9))
END_OWNERS = ((8, 8, 6, 1), (9, 9, 2, 7))
WORDS = tuple(product(range(4), repeat=4))
BITS = (0, 1)


@lru_cache(None)
def cell(outside, retired):
    """Check literal equality edges on the three new vertices, then expose residual budgets."""
    transitions = []
    for v, j, m in product(BITS, repeat=3):
        used = [0, 0, 0]
        for u, w in ((0, 1), (0, 2)):
            colors = (v, j, m)
            if colors[u] == colors[w]:
                used[u] += 1
                used[w] += 1
        for vertex, color, slot in ((2, m, 0), (2, m, 1), (1, j, 3)):
            if color == outside[slot] // 2:
                used[vertex] += 1
                if outside[slot] % 2 == 0:
                    break
        else:
            if max(used) <= 1:
                old = (2*v + 1-used[0], outside[2], 2*j + 1-used[1], retired)
                # Half of actual charge increment minus native increment (+1).
                transitions.append((old, v+j+m-2))
    return transitions


def check_inclusion():
    counts = [len(WORDS)]
    misses = [0]*8
    layers = [0]*8
    for root in WORDS:
        reachable = {(root, 0)}
        for k in range(8):
            longer = {(end, old_delta + new_delta) for start, old_delta in reachable
                      for end, new_delta in cell(start, 1)}
            layers[k] += len(longer)
            misses[k] += len(reachable - longer)
            reachable = longer
    counts.extend(layers)
    assert misses[-1] == 0 and misses[-2] > 0
    return dict(counts=counts, missing_next=misses)


def make_seed():
    result = []
    for word in product(BITS, repeat=10):
        used = [0]*10
        for u, v in SEED_EDGES:
            if word[u] == word[v]:
                used[u] += 1
                used[v] += 1
        if max(used) <= 1:
            result.append((word, tuple(used), sum(word)-5))
    return result


SEED = make_seed()


@lru_cache(None)
def accept_signature(side, signature):
    valid = []
    for n, (word, used, _) in enumerate(SEED):
        usage = list(used)
        for owner, code in zip(END_OWNERS[side], signature):
            if word[owner] == code // 2:
                usage[owner] += 1
                if usage[owner] > 1 or code % 2 == 0:
                    break
        else:
            valid.append(n)
    return valid


@lru_cache(None)
def run(end, interior):
    # Bit q represents exact half-excess q-2*length. Appending a cell maps
    # the former bit q to q+2+delta, always a nonnegative left shift.
    if not interior:
        return {end: 1}
    table = defaultdict(int)
    # A retired port is listed in chronological order from seed to tip.
    for outer, bits in run(end, interior[1:]).items():
        for inner, delta in cell(outer, interior[0]):
            table[inner] |= bits << (2+delta)
    return table


@lru_cache(None)
def side_spectra(side, end, inside):
    masks = [0]*len(SEED)
    for inner, bits in run(end, inside).items():
        for seed in accept_signature(side, inner):
            masks[seed] |= bits
    return tuple(masks)


def attainable(ends, insides, excess):
    left, right = [side_spectra(s, tuple(ends[s]), tuple(insides[s])) for s in (0, 1)]
    target = excess//2 + 2*sum(map(len, insides))
    for (_, _, contribution), lmask, rmask in zip(SEED, left, right):
        if not lmask or not rmask:
            continue
        value = target - contribution
        while lmask:
            low = lmask & -lmask
            needed = value - (low.bit_length()-1)
            if needed >= 0 and rmask & (1 << needed):
                return True
            lmask -= low
    return False


def reps():
    # Enumerate compressed gap vectors directly, with 0..7 unmarked cells in
    # each gap. Each interior mark belongs to its own three-vertex cell.
    for marks in range(3):
        for gaps in product(range(8), repeat=marks+1):
            slots = []
            for i, gap in enumerate(gaps):
                slots.extend([None]*gap)
                if i < marks:
                    slots.append(i)
            yield tuple(i for i, x in enumerate(slots) if x is not None), len(slots)


def queries():
    by_mark = defaultdict(list)
    for pos, length in reps():
        by_mark[len(pos)].append((pos, length))
    tested = Counter()
    for left_count, right_count in product(range(3), repeat=2):
        if left_count + right_count > 2:
            continue
        for (lm, l), (rm, r) in product(by_mark[left_count], by_mark[right_count]):
            terminals = [(s, k) for s in (0, 1) for k in range(4)]
            marks = [(0, i+4) for i in lm] + [(1, i+4) for i in rm]
            candidates = terminals + marks

            def native_code(slot):
                return NATIVE[slot[1]] if slot[1] < 4 else 1

            def demand(changes, excess):
                ends = [list(NATIVE), list(NATIVE)]
                insides = [[1]*l, [1]*r]
                for (s, k), code in changes:
                    if k < 4:
                        ends[s][k] = code
                    else:
                        insides[s][k-4] = code
                if not attainable(ends, insides, excess):
                    raise AssertionError((l, r, changes, excess))

            for i, j in product(candidates, repeat=2):
                if i == j or native_code(i) != native_code(j) or not all(m in (i, j) for m in marks):
                    continue
                val = native_code(i)//2
                demand([(i, 2*(1-val)), (j, 2*val)], 0)
                tested["mated_midpoint"] += 1

            if len(marks) > 1:
                continue
            for side, length in enumerate((l, r)):
                if length == 0:
                    continue
                d = (side, 3)
                for h in marks or [(1-side, 0), (1-side, 3)]:
                    for neighbour in [None] + [t for t in terminals if native_code(t) == 3]:
                        changes = [(d, 2), (h, 2)]
                        if neighbour is not None:
                            changes.append((neighbour, 2))
                        demand(changes, -2)
                        tested["first_return"] += 1
    assert tested == {"mated_midpoint": 34304, "first_return": 10720}
    return tested


if __name__ == "__main__":
    print(json.dumps({"unmarked_transfer": check_inclusion(),
                      "satisfied_guard_profiles": queries()}, indent=2))
