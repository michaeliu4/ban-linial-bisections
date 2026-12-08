"""Independent sparse bow-tie interfaces, using check_strip.py.

The archived JavaScript is neither imported nor executed.  Cases are generated
directly from marked-cell gap vectors and the six mathematical move types.
Only after all decisions, compare counts with the archived JSON record.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
import check_strip as independent

MODES = ("one", "zero", "pair", "d2", "two", "tripath")


def sign(index):
    return 1 if index < 8 and index % 4 in (1, 2) else -1


def owner(index):
    # Only (a,b) at an end share a body owner.  Every retired d is unique.
    return index - index % 4 if index < 8 and index % 4 < 2 else index


def reps(mark_count):
    """Every unmarked gap is 0..7; marked cell positions increase from seed."""
    for gaps in product(range(8), repeat=mark_count + 1):
        positions = []
        length = 0
        for i, gap in enumerate(gaps):
            length += gap
            if i < mark_count:
                positions.append(length)
                length += 1
        yield tuple(positions), length


@lru_cache(None)
def patterns(mark_count):
    """Templates use 0..7 terminal slots followed by selected negative marks.

    Each operation is (slot, flip, proper-seam guard).  Alternatives are an OR;
    clauses are an AND.  Thus one has two required charges, d2/tripath choices.
    """
    ids = tuple(range(8 + mark_count))
    marks = set(range(8, 8 + mark_count))
    result = []

    def add(mode, selected, clauses):
        if marks <= set(selected):
            result.append((mode, clauses))

    for i in ids:
        s = sign(i)
        if mark_count <= 1:
            operation = ((i, 1, 1),)
            add("one", (i,), (((operation, 2*s),), ((operation, 0),)))
            add("zero", (i,), (((((i, 0, 1),), 2*s),),))
        others = [j for j in ids if j != i and sign(j) == s]
        for count in range(3):
            for receivers in combinations(others, count):
                operation = ((i, 1, 0),) + tuple((j, 0, 1) for j in receivers)
                add("two", (i,) + receivers, (((operation, -2*s),),))

    for i, j in combinations(ids, 2):
        s = sign(i)
        if mark_count <= 2 and owner(i) != owner(j):
            operation = ((i, 1, 1), (j, 1, 1))
            add("pair", (i, j), (((operation, 2*s if s == sign(j) else 0),),))
        if mark_count <= 2 and s == sign(j):
            alternatives = tuple((((a, 1, 1), (b, 0, 1)), 2*s)
                                 for a, b in ((i, j), (j, i)))
            add("d2", (i, j), (alternatives,))

    for selected in combinations(ids, 3):
        if len({sign(i) for i in selected}) != 1:
            continue
        s = sign(selected[0])
        alternatives = tuple((tuple((i, int(i != guard), 1) for i in selected), 2*s)
                             for guard in selected)
        add("tripath", selected, (alternatives,))
    return tuple(result)


def cap(lengths, locations, operations, excess):
    assert excess % 2 == 0
    ends = [list(independent.NATIVE), list(independent.NATIVE)]
    insides = [[1] * length for length in lengths]
    for index, flip, guard in operations:
        side, position = locations[index]
        original = 1 if position >= 4 else independent.NATIVE[position]
        # Codes are 2*sign_bit + permitted outside equality count.
        code = 2 * ((original // 2) ^ flip) + (1 - guard)
        if position < 4:
            ends[side][position] = code
        else:
            insides[side][position - 4] = code
    return independent.attainable(ends, insides, excess)


def check():
    totals = Counter({mode: 0 for mode in MODES})
    failures = Counter({mode: 0 for mode in MODES})
    first_failures = {mode: [] for mode in MODES}
    calls = Counter({mode: 0 for mode in MODES})
    templates = {m: patterns(m) for m in range(4)}
    reps_by_marks = {m: tuple(reps(m)) for m in range(4)}
    start = time.monotonic()
    for mark_count in range(4):
        for left_count in range(mark_count + 1):
            right_count = mark_count - left_count
            for (lm, left), (rm, right) in product(
                    reps_by_marks[left_count], reps_by_marks[right_count]):
                locations = (tuple((s, k) for s in (0, 1) for k in range(4))
                             + tuple((0, k+4) for k in lm)
                             + tuple((1, k+4) for k in rm))
                lengths = (left, right)
                for mode, clauses in templates[mark_count]:
                    totals[mode] += 1
                    accepted = True
                    for alternatives in clauses:
                        found = False
                        for operation, excess in alternatives:
                            calls[mode] += 1
                            if cap(lengths, locations, operation, excess):
                                found = True
                                break
                        if not found:
                            accepted = False
                            break
                    if not accepted:
                        failures[mode] += 1
                        if len(first_failures[mode]) < 10:
                            first_failures[mode].append((lengths, locations, clauses))
        print(json.dumps({"marked_slots_finished": mark_count,
                          "profiles_so_far": dict(totals),
                          "seconds": round(time.monotonic()-start, 2)}), flush=True)

    results = {mode: {"profiles": totals[mode], "failed": failures[mode],
                      "cap_calls": calls[mode], "examples": first_failures[mode]}
               for mode in MODES}
    # An after-the-fact comparison only: no archive result decides a cap case.
    recorded = json.loads((HERE.parent / "data/bowtie-reference.json").read_text())["sparse"]
    for mode in MODES:
        assert totals[mode] == recorded[mode]["tot"], (mode, totals[mode], recorded[mode])
        assert failures[mode] == recorded[mode]["nfail"] == 0, results[mode]
    return {"sparse": results, "archive_count_comparison": "all six agree",
            "seconds": round(time.monotonic()-start, 2),
            "side_spectra_cache": independent.side_spectra.cache_info()._asdict(),
            "run_cache": independent.run.cache_info()._asdict()}


if __name__ == "__main__":
    output = check()
    print(json.dumps(output, indent=2), flush=True)
