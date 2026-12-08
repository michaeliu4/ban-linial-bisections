"""Finite local checks for signrings.md; no graph-theorem claim."""
from itertools import combinations, product


def two_star_patterns():
    checked = 0
    for pos in combinations(["p2", "p3", "a", "b"], 2):
        for neg in combinations(["n1", "n3", "c", "d"], 2):
            signs = {"p1": 0, "p2": 1, "p3": 1,
                     "n1": 0, "n2": 1, "n3": 0}
            hit = set(pos + neg)
            caps = []
            for w in product(range(2), repeat=4):
                if sum(w) != 2:
                    continue
                degree = [0] * 4
                good = True
                for i in range(1, 4):
                    if w[0] == w[i]:
                        degree[0] += 1
                        degree[i] += 1
                    for pin in [f"p{i}", f"n{i}"]:
                        if signs[pin] == w[i]:
                            degree[i] += 1
                            good &= pin not in hit
                if good and max(degree) <= 1:
                    caps.append(w)
            assert bool(caps) == (not ("p3" in hit and "n3" in hit))
            checked += 1
    assert checked == 36
    return checked


def propagation():
    pairs = [(0, 1), (0, 2), (1, 2)]
    possibilities = []
    for mask in range(8):
        edges = {pairs[k] for k in range(3) if mask >> k & 1}
        degree = [sum(i in edge for edge in edges) for i in range(3)]
        activities = [d for d in product(range(3), repeat=3)
                      if all(d[i] >= degree[i] for i in range(3))]
        possibilities.append((edges, activities))
    initial = after_one_two = 0
    survivors = []
    for ep, pos_activities in possibilities:
        for en, neg_activities in possibilities:
            for dp in pos_activities:
                for dn in neg_activities:
                    if dp[0] != 2 or dn[1] != 2:
                        continue
                    initial += 1
                    if any(i != j and sorted((dp[i], dn[j])) == [1, 2]
                           for i in range(3) for j in range(3)):
                        continue
                    after_one_two += 1
                    all_blocked = True
                    for i in range(3):
                        for j in range(3):
                            if i == j or dp[i] != 2 or dn[j] != 2:
                                continue
                            k = 3 - i - j
                            if (tuple(sorted((i, k))) not in ep or
                                    tuple(sorted((j, k))) not in en):
                                all_blocked = False
                    if all_blocked:
                        survivors.append((ep, en, dp, dn))
    assert (initial, after_one_two, len(survivors)) == (1156, 189, 1)
    assert survivors == [(set(pairs), set(pairs), (2, 2, 2), (2, 2, 2))]
    return initial, after_one_two, len(survivors)


def sixteen_site_word():
    names = ["C", "A1", "A2", "A3", "p1", "p2", "p3",
             "n1", "n2", "n3", "u12", "u23", "u31",
             "v12", "v23", "v31"]
    signs = dict(zip(names, map(int, "1000101111110000")))
    edges = []
    for i in range(1, 4):
        edges += [("C", f"A{i}"), (f"A{i}", f"p{i}"),
                  (f"A{i}", f"n{i}")]
    for pin, mid in [("p", "u"), ("n", "v")]:
        for i, j in [(1, 2), (2, 3), (3, 1)]:
            edges += [(f"{pin}{i}", f"{mid}{i}{j}"),
                      (f"{mid}{i}{j}", f"{pin}{j}")]
    for mid, sign in [("u", 0), ("v", 1)]:
        for i, j in [(1, 2), (2, 3), (3, 1)]:
            name = f"{mid}{i}{j}"
            mate = f"mate({name})"
            signs[mate] = sign
            edges.append((name, mate))
    loads = {v: 0 for v in signs}
    equalities = []
    for a, b in edges:
        if signs[a] == signs[b]:
            equalities.append((a, b))
            loads[a] += 1
            loads[b] += 1
    assert len(edges) == 27
    assert sum(signs[v] for v in names) == 8
    assert max(loads.values()) == 1
    assert equalities == [("A2", "p2"), ("p1", "u12"),
                          ("u23", "p3"), ("u31", "mate(u31)")]
    return equalities


if __name__ == "__main__":
    print("two-star patterns:", two_star_patterns())
    print("propagation initial / after (1,2) / survivors:", propagation())
    print("16-site monochromatic edges:", sixteen_site_word())
    print("PASS: all stated finite local checks")
