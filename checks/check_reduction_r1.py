#!/usr/bin/env python3
"""Literal R1 enumeration: 2160 Petersen restorations for each of K0, K1, K2.

No archived witnesses, symmetry reduction, or external modules are used.
The search separates internal incidence tests, then tests all four seams.
A separate whole-graph verifier validates every emitted witness and coverage.
Only total balance is required: the two pieces may have opposite nonzero charge.
"""
import argparse
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
import sys

LABELS = tuple(combinations(range(5), 2))
PETERSEN = tuple((u, v) for u, v in combinations(range(10), 2)
                 if set(LABELS[u]).isdisjoint(LABELS[v]))
# Each order and terminal list is the order specified in R1 of the manuscript.
BODIES = {
    "K0": {"vertices": ("p0", "p1", "p2", "p3"),
           "edges": ((0, 1), (1, 2), (2, 3), (3, 0)), "terminals": (0, 1, 2, 3)},
    "K1": {"vertices": ("x", "y", "z", "b", "d", "e"),
           "edges": ((0, 1), (1, 2), (2, 0), (1, 3), (3, 4), (4, 5), (5, 2)),
           "terminals": (0, 3, 4, 5)},
    "K2": {"vertices": ("x", "y", "z", "u", "v", "w", "b", "d"),
           "edges": ((0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3),
                     (1, 6), (2, 7), (4, 6), (5, 7)), "terminals": (0, 6, 3, 7)},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def piece_words(n, edges):
    """All internally legal words, with charge unrestricted and literal loads."""
    for mask in range(1 << n):
        bits = tuple((mask >> v) & 1 for v in range(n))
        used = [0] * n
        for u, v in edges:
            if bits[u] == bits[v]:
                used[u] += 1
                used[v] += 1
        if max(used) <= 1:
            yield mask, bits, tuple(used), sum(bits)


def restored_edges(kind, deleted, ports):
    body = BODIES[kind]
    return (tuple(e for i, e in enumerate(PETERSEN) if i not in deleted)
            + tuple((10 + u, 10 + v) for u, v in body["edges"])
            + tuple((outside, 10 + inside)
                    for outside, inside in zip(ports, body["terminals"])))


def exact_word(n, edges, mask):
    """Independent literal full-graph acceptance; no search loads are reused."""
    if type(mask) is not int or not 0 <= mask < (1 << n):
        return False
    signs = tuple(1 if mask & (1 << v) else -1 for v in range(n))
    if sum(signs) != 0:
        return False
    for v in range(n):
        neighbours = [b if a == v else a for a, b in edges if v in (a, b)]
        if sum(signs[u] == signs[v] for u in neighbours) > 1:
            return False
    return True


def witness(kind, exterior_words, ports, body_words):
    body = BODIES[kind]
    target = (10 + len(body["vertices"])) // 2
    for outer_mask, outside, exterior_used, count in exterior_words:
        for inner_mask, inside, internal_used, _ in body_words.get(target - count, ()):
            # Repeated endpoint incidences share the same entry in this array.
            outside_used = list(exterior_used)
            inside_used = list(internal_used)
            for a, p in zip(ports, body["terminals"]):
                if outside[a] == inside[p]:
                    outside_used[a] += 1
                    inside_used[p] += 1
                    if outside_used[a] > 1 or inside_used[p] > 1:
                        break
            else:
                return outer_mask | (inner_mask << 10)
    raise ValueError("R1 has no witness: " + repr((kind, ports)))


def domain():
    for deleted in combinations(range(len(PETERSEN)), 2):
        ends = PETERSEN[deleted[0]] + PETERSEN[deleted[1]]
        ports = tuple(sorted(set(permutations(ends))))
        incident = len(set(ends)) == 3
        require(len(ports) == (12 if incident else 24), "wrong wiring count")
        yield deleted, ports, incident


def verify_records(records):
    expected = {(kind, deleted, ports)
                for deleted, orders, _ in domain() for ports in orders for kind in BODIES}
    seen = set()
    counts = {kind: Counter() for kind in BODIES}
    for row in records:
        kind, deleted, ports, mask = row
        key = kind, tuple(deleted), tuple(ports)
        require(key in expected and key not in seen, "unexpected or repeated restoration")
        seen.add(key)
        n = 10 + len(BODIES[kind]["vertices"])
        edges = restored_edges(kind, deleted, ports)
        require(all(a != b for a, b in edges), "loop in restoration")
        require(len({tuple(sorted(e)) for e in edges}) == len(edges), "duplicate edge")
        degrees = Counter(v for e in edges for v in e)
        require(all(degrees[v] == 3 for v in range(n)), "noncubic restoration")
        require(exact_word(n, edges, mask), "invalid restoration witness")
        counts[kind]["incident" if len(set(ports)) == 3 else "disjoint"] += 1
        counts[kind]["total"] += 1
    require(seen == expected, "incomplete labelled restoration coverage")
    for kind in BODIES:
        require(counts[kind] == {"incident": 360, "disjoint": 1800, "total": 2160},
                "incorrect per-body total")
    return counts


def rejected(function, description):
    try:
        function()
    except ValueError:
        return description
    raise ValueError("negative control was accepted: " + description)


def controls(records):
    # Known positive: the cube with its parity bipartition is a 2-bisection.
    cube_edges = tuple((a, b) for a in range(8) for b in range(a + 1, 8)
                       if bin(a ^ b).count("1") == 1)
    cube_mask = sum((1 << a) for a in range(8) if bin(a).count("1") % 2)
    require(exact_word(8, cube_edges, cube_mask), "positive cube control failed")
    # Known negative: all 252 balanced signings of Petersen fail.
    balanced = [sum(1 << v for v in positives) for positives in combinations(range(10), 5)]
    require(len(balanced) == 252 and not any(exact_word(10, PETERSEN, m) for m in balanced),
            "Petersen negative control failed")
    # Balance and local-degree tests each have a direct negative control.
    require(not exact_word(8, cube_edges, cube_mask ^ 1), "imbalance not rejected")
    require(not exact_word(8, cube_edges, 0b00001111), "balanced degree overload not rejected")
    # Coverage must reject the precise omission detected by the referee.
    omitted = [r for r in records if not (r[0] == "K0" and len(set(r[2])) == 4)]
    missing = rejected(lambda: verify_records(omitted), "all disjoint K0 cases removed")
    duplicated = rejected(lambda: verify_records(records + records[:1]), "duplicate witness row")
    altered = [list(r) for r in records]
    altered[0][3] ^= 1
    invalid = rejected(lambda: verify_records(altered), "one-bit witness corruption")
    return {"cube_positive": True, "Petersen_balanced_words_rejected": len(balanced),
            "imbalance_rejected": True, "balanced_overload_rejected": True,
            "rejected_certificate_mutations": [missing, duplicated, invalid]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--certificate", type=Path, help="write all 6480 literal witnesses as JSON")
    args = parser.parse_args()
    require(len(LABELS) == 10 and len(PETERSEN) == 15, "wrong Petersen graph")
    candidates = {}
    for kind, body in BODIES.items():
        groups = {}
        for row in piece_words(len(body["vertices"]), body["edges"]):
            groups.setdefault(row[3], []).append(row)
        candidates[kind] = groups
    records = []
    pairs = Counter()
    for deleted, orders, incident in domain():
        pairs["incident" if incident else "disjoint"] += 1
        outside = tuple(piece_words(10, tuple(e for i, e in enumerate(PETERSEN) if i not in deleted)))
        for kind in BODIES:
            for ports in orders:
                records.append([kind, deleted, ports, witness(kind, outside, ports, candidates[kind])])
    require(pairs == {"incident": 30, "disjoint": 75}, "incorrect edge-pair coverage")
    counts = verify_records(records)
    result = {"edge_pairs": dict(pairs), "per_body": {k: dict(v) for k, v in counts.items()},
              "total_restorations": len(records), "symmetry_reduction": False,
              "balance_requirement": "whole restored graph only", "controls": controls(records)}
    if args.certificate:
        args.certificate.parent.mkdir(parents=True, exist_ok=True)
        document = {"schema": "R1-labelled-restorations-v1", "Petersen_labels": LABELS,
                    "Petersen_edges": PETERSEN, "bodies": BODIES,
                    "row_fields": ["body", "deleted_edge_indices", "ordered_outside_vertices", "positive_mask"],
                    "mask_convention": "bit i is vertex i of Petersen for i<10; bit 10+j is body vertex j",
                    "summary": result, "witnesses": records}
        args.certificate.write_text(json.dumps(document, separators=(",", ":")) + "\n")
        # Check the serialized artifact again, not only the in-memory rows.
        verify_records(json.loads(args.certificate.read_text())["witnesses"])
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
