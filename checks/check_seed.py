"""Compare the unsplit physical seed against the two-end guard computation for all inputs."""
from itertools import product
from pathlib import Path
import sys
import check_strip as transfer

sites = "C A B D p q P Q t s".split()
edges = [tuple(e) for e in ["CA", "CB", "CD", "Ap", "Bq", "DP", "DQ", "pP", "qQ", "pt", "qs"]]
physical_owners = ["A", "B", "P", "Q", "t", "t", "s", "s"]
left_slots = (4,5,2,0)
right_slots = (7,6,1,3)
words = list(product(range(4), repeat=4))


def literal_table():
    answers = [0] * (4**8)
    for bits in product((0,1), repeat=10):
        colours = dict(zip(sites,bits))
        used = dict.fromkeys(sites,0)
        for u,v in edges:
            if colours[u] == colours[v]:
                used[u]+=1
                used[v]+=1
        if max(used.values()) > 1:
            continue
        def emit(i, code):
            if i==8:
                answers[code] |= 1<<sum(bits)
                return
            owner = physical_owners[i]
            for port in range(4):
                equal = colours[owner] == port//2
                if equal and (port%2==0 or used[owner]):
                    continue
                used[owner]+=equal
                emit(i+1, code | port<<(2*i))
                used[owner]-=equal
        emit(0,0)
    return answers


def main():
    expected = literal_table()
    charge_sets = {}
    for i, (_,_,q) in enumerate(transfer.SEED):
        charge_sets[q+5]=charge_sets.get(q+5,0) | (1<<i)
    left = {w:sum(1<<i for i in transfer.accept_signature(0,w)) for w in words}
    right= {w:sum(1<<i for i in transfer.accept_signature(1,w)) for w in words}
    for code, target in enumerate(expected):
        ports = [(code>>(2*i))&3 for i in range(8)]
        mask = left[tuple(ports[i] for i in left_slots)] & right[tuple(ports[i] for i in right_slots)]
        actual = sum(1<<n for n,seeds in charge_sets.items() if mask & seeds)
        assert target == actual, (ports, target, actual)
    print(f"Matched every charge for {len(expected):,} joint signed boundary words; "
          f"{sum(bool(v) for v in expected):,} have a feasible seed.")


if __name__ == "__main__":
    main()
