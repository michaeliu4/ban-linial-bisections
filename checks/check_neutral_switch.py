"""Check the labelled 26-vertex neutral-switch control. Requires only Python 3."""
from collections import deque
from pathlib import Path
import json


def alternate_distance(graph, start, end):
    """Shortest path between the ends of an edge without using that edge."""
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        vertex, depth = queue.popleft()
        for other in graph[vertex] - seen:
            if vertex == start and other == end:
                continue
            if other == end:
                return depth + 1
            seen.add(other)
            queue.append((other, depth + 1))
    raise AssertionError(f"Bridge at {start}, {end}")


def like_degrees(graph, positives):
    return {v: sum((v in positives) == (w in positives) for w in neighbours)
            for v, neighbours in graph.items()}


def check_state(graph, positives, expected_charge, expected_cost, expected_centres):
    deg = like_degrees(graph, positives)
    assert max(deg.values()) <= 1
    assert 2 * len(positives) - len(graph) == expected_charge
    assert sum(deg.values()) == 2 * expected_cost
    centres = {
        v for v in positives if deg[v] == 0 and
        all(deg[u] == 1 and all(deg[w] == 0 for w in graph[u] & positives)
            for u in graph[v])
    }
    assert centres == expected_centres
    print(f"charge {expected_charge}, cost {expected_cost}, good centres {sorted(centres)}")


def main():
    control = json.loads((Path(__file__).resolve().parent.parent / "data/neutral-switch-26.json").read_text())
    graph = {v: set() for v in control["vertices"]}
    for a, b in control["edges"]:
        assert a != b and b not in graph[a]
        graph[a].add(b)
        graph[b].add(a)
    assert len(graph) == 26 and all(len(neighbours) == 3 for neighbours in graph.values())
    reachable = {next(iter(graph))}
    while True:
        expanded = reachable.union(*(graph[v] for v in reachable))
        if expanded == reachable:
            break
        reachable = expanded
    assert reachable == set(graph)
    assert min(alternate_distance(graph, a, b) + 1 for a, b in control["edges"]) == 5

    p = set("C D r t a j l m n tau X Y".split())
    check_state(graph, p, -2, 7, {"C", "D"})
    p ^= {"q", "t", "r", "B"}
    check_state(graph, p, -2, 7, {"D", "tau"})

    star = graph["D"] | {"D"}
    assert star == {"D", "L", "M", "N"}
    exterior = {v: neighbours - star for v, neighbours in graph.items() if v not in star}
    boundary = set.union(*(graph[v] - star for v in star))
    assert 2 * len(p & exterior.keys()) == len(exterior)
    deg = like_degrees(exterior, p)
    assert exterior["J"] == {"C", "j"} and "j" not in boundary
    assert (deg["J"], deg["C"], deg["j"]) == (0, 1, 0)

    p ^= {"J", "C", "D", "M", "N"}
    check_state(graph, p, 0, 8, {"q"})
    assert p == set("B J M N q a j l m n tau X Y".split())


if __name__ == "__main__":
    main()
