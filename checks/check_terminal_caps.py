"""Exhaustive local checks. Cap signs are -1 and +1; the exterior pins are distinct."""
from collections import Counter
from itertools import combinations, product

def signings(n, edges):
    for bits in product((-1, 1), repeat=n):
        degrees = [0] * n
        for u, v in edges:
            if bits[u] == bits[v]:
                degrees[u] += 1
                degrees[v] += 1
        if max(degrees) <= 1:
            yield bits, degrees

points = list(combinations(range(5), 2))
edges = [(i,j) for i,j in combinations(range(10),2) if set(points[i]).isdisjoint(points[j])]
print("Petersen, ordered valid colourings by positive-class size:",
      sorted(Counter(bits.count(1) for bits,_ in signings(10,edges)).items()))

# Triangle and spokes, with two leaves adjacent to each outer junction.
edges = [(0,1),(1,2),(2,0)]
for i in range(3):
    edges += [(i,3+i),(3+i,6+2*i),(3+i,7+2*i)]
owners = [6+i//2 for i in range(12)]
native = [(-1,1)[i%2] for i in range(12)]
body = list(signings(12,edges))
def responses(flips=(), guards=()):
    pins = [(-v if j in flips else v) for j,v in enumerate(native)]
    out = Counter()
    for bits,internal in body:
        degree = internal.copy()
        for j,(owner,colour) in enumerate(zip(owners,pins)):
            if bits[owner] == colour:
                degree[owner] += 1
                if degree[owner] > 1 or j in guards: break
        else: out[sum(bits)] += 1
    return out

native_counts = responses()
print("Native cap charges:", sorted(native_counts.items()))
assert native_counts == {-4:3,-2:3,2:3,4:3}
for i in range(12):
    r=responses((i,),{i,i^1})
    assert r[0] and r[2*native[i]]
pairs=triples=0
for i,j in combinations(range(12),2):
    if owners[i]!=owners[j]:
        assert responses((i,j),{i,j,i^1,j^1})[native[i]+native[j]]
        pairs+=1
for tri in combinations(range(12),3):
    if len({native[i] for i in tri})==1:
        assert any(responses(pair,set(tri)|{j^1 for j in pair})[2*native[tri[0]]]
                   for pair in combinations(tri,2))
        triples+=1
print("Passed 24 one-pin charge tests,",pairs,"distinct-row pairs and",triples,"same-sign triples.")
assert (pairs,triples)==(60,40)
