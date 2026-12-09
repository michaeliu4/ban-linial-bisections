#!/usr/bin/env python3
"""Independent literal raw-cube searches for the 14 births in manuscript §5.4.
Python 3.9+ standard library. Run from any directory; no original script needed.
"""
from collections import deque
import json


def require(ok, message):
    if not ok:
        raise ValueError(message)


def seed():
    edges = [(0,1),(0,2),(0,3),(1,4),(2,5),(3,6),(3,7),
             (4,6),(5,7),(4,8),(5,9)]
    signs = [0,1,1,1,1,0,0,1,0,1]
    # Terminal ordering (a,b,c,d) at each end; each pair is owner, sign.
    left = [(8,0),(8,1),(6,1),(1,0)]
    right = [(9,0),(9,1),(2,1),(7,0)]
    return edges, signs, left, right, []


def grow_left(edges, signs, left, retired):
    (x, a_sign), old_b, (y, c_sign), old_d = left
    require((a_sign, c_sign) == (0,1), 'Wrong consumed signs')
    v,j,m = range(len(signs), len(signs)+3)
    edges = edges + [(x,v),(y,j),(v,j),(v,m)]
    signs = signs + [0,1,1]
    # The old d retires; old b is the new c. New d,a,b are genuine births.
    return edges, signs, [(m,0),(m,1),old_b,(j,0)], retired+[old_d]


def configuration(edges, signs, ports, slot):
    fixed = list(ports)
    owner, s = fixed.pop(slot)
    p,u,v = range(len(signs), len(signs)+3)
    signs = signs + [s,1-s,s]
    edges = edges + [(owner,p),(p,u),(u,v)]
    fixed += [(p,1-s),(u,1-s),(v,s),(v,1-s)]
    n = len(signs)
    adj = [[] for _ in range(n)]
    boundary = [[] for _ in range(n)]
    require(len(set(tuple(sorted(e)) for e in edges)) == len(edges), 'Repeated internal edge')
    for a,b in edges:
        adj[a].append(b);adj[b].append(a)
    for a,s in fixed:
        boundary[a].append(s)
    require(all(len(adj[i])+len(boundary[i]) == 3 for i in range(n)), 'Noncubic incidence count')
    start = sum(s << i for i,s in enumerate(signs))
    return edges, fixed, adj, boundary, start


def cost(mask, edges, fixed):
    # Direct full-incidence count, used independently to replay BFS words.
    return sum(((mask>>a)&1) == ((mask>>b)&1) for a,b in edges) + sum(((mask>>a)&1) == s for a,s in fixed)


def admissible(mask, adj, boundary):
    return all(sum(((mask>>i)&1) == ((mask>>j)&1) for j in ns)
               + sum(((mask>>i)&1) == s for s in boundary[i]) <= 1
               for i,ns in enumerate(adj))


def search(adj, boundary, start, target, start_cost, slack):
    # Complete BFS in the induced sublevel of the finite Boolean cube.
    # Cost increments use the degree-three flip identity 3 - 2*equal_degree.
    queue = deque([start])
    previous = {start: None}
    costs = {start: start_cost}
    while queue:
        state = queue.popleft()
        if state == target:
            word = []
            while previous[state] is not None:
                before, vertex = previous[state]
                word.append(vertex);state = before
            return list(reversed(word)), len(previous)
        for vertex, neighbours in enumerate(adj):
            after = state ^ (1 << vertex)
            if after in previous:
                continue
            s = (state >> vertex) & 1
            equal = sum(s == ((state>>w)&1) for w in neighbours) + sum(s == t for t in boundary[vertex])
            new_cost = costs[state] + 3 - 2*equal
            if new_cost <= start_cost + slack:
                previous[after] = state, vertex
                costs[after] = new_cost
                queue.append(after)
    return None, len(previous)


def replay(edges, fixed, start, target, word, ceiling):
    state = start
    trace = [cost(state, edges, fixed)]
    for vertex in word:
        state ^= 1 << vertex
        trace.append(cost(state, edges, fixed))
    require(state == target, 'Wrong word endpoint')
    require(max(trace) <= ceiling, 'Word exceeds raw ceiling')
    return trace


def main():
    edges, signs, left, right, retired = seed()
    cases = []
    for depth in range(3):
        ports = left+right+retired
        slots = list(range(8)) if depth == 0 else [3,0,1]
        labels = ['left-a','left-b','left-c','left-d','right-a','right-b','right-c','right-d'] if depth == 0 else ['left-d-prime','left-a-prime','left-b-prime']
        for slot,label in zip(slots,labels):
            e,f,adj,boundary,start = configuration(edges, signs, ports, slot)
            target = start ^ 15  # Reverse exactly original z0,z1,z2,z3.
            initial = cost(start,e,f)
            require(admissible(start,adj,boundary) and admissible(target,adj,boundary), 'Endpoint not admissible')
            require(cost(target,e,f) == initial, 'Endpoint costs differ')
            word, discovered = search(adj,boundary,start,target,initial,1)
            require(word is not None, 'Missing birth certificate')
            trace = replay(e,f,start,target,word,initial+1)
            # Falsifying control: at the native cost (without +1), every start
            # is an isolated strict sink and the opposite endpoint is unreachable.
            false_word, false_states = search(adj,boundary,start,target,initial,0)
            require(false_word is None and false_states == 1, 'Tightened-ceiling control failed')
            cases.append({'left_depth':depth,'port':label,'moving_vertices':len(adj),
                          'moving_vertex_order':['z'+str(i) for i in range(10)] + [name+str(d+1) for d in range(depth) for name in ('V','J','M')] + ['p','u','v'],
                          'native_local_cost':initial,'flip_word':word,
                          'relative_cost_trace':[c-initial for c in trace],
                          'states_discovered':discovered,'tightened_ceiling_rejected':True})
        if depth < 2:
            edges,signs,left,retired = grow_left(edges,signs,left,retired)
    require(len(cases) == 14, 'Wrong birth coverage')
    require([sum(c['moving_vertices']==n for c in cases) for n in (13,16,19)] == [8,3,3], 'Wrong cube sizes')
    print(json.dumps({'passed':True,'birth_cases':14,'falsifying_controls':14,
                      'scope':'Eight seed ports and three new ports at each of the first two left births; no claim about later-birth induction.',
                      'cases':cases},indent=2))


if __name__ == '__main__':
    main()
