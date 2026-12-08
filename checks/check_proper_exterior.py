"""Check all labelled centre/arm types allowed when the exterior is proper."""
from collections import Counter
from itertools import combinations, product


def matchings(arms, count, first=0):
    if count == 0:
        yield ()
        return
    if len(arms) - first < 2 * count:
        return
    for j in range(first + 1, len(arms)):
        if arms[first].isdisjoint(arms[j]):
            rest = [i for i in range(first + 1, len(arms)) if i != j]
            for pairs in matchings([arms[i] for i in rest], count - 1):
                yield ((first, j),) + tuple((rest[a], rest[b]) for a, b in pairs)
    yield from matchings(arms, count, first + 1)


def valid_caps(x, attachments, pairs):
    y = len(attachments)
    body = [(c, x+a) for a, owners in enumerate(attachments) for c in owners]
    body += [(x+a, x+b) for a,b in pairs]
    mates = {i for pair in pairs for i in pair}
    pins = [(x+a,1) for a,owners in enumerate(attachments) if len(owners)==1]
    pins += [(x+a,-1) for a in range(y) if a not in mates]
    # All remaining physical ports here are distinct. Theta has its own path proof.
    exterior_charge = y-x-2
    for w in product((-1,1),repeat=x+y):
        if sum(w) != -exterior_charge:
            continue
        degrees = [0]*(x+y)
        for a,b in body:
            if w[a]==w[b]:
                degrees[a]+=1
                degrees[b]+=1
        for a,s in pins:
            degrees[a] += (w[a]==s)
        if max(degrees)<=1:
            yield w


def main():
    totals = Counter()
    for x in (2,3,4):
        pairs = list(combinations(range(x),2))
        for o in range(len(pairs)+1):
            y = 3*x-o
            if not 0<=y-3<=y//2:
                continue
            for shared in combinations(pairs,o):
                arms = [set(e) for e in shared]
                for c in range(x):
                    arms.extend([{c}]*(3-sum(c in e for e in shared)))
                for M in matchings(arms,y-3):
                    t = (x,o,y,len(M))
                    totals[t]+=1
                    if x==4:
                        assert all(len(e)==2 for e in arms) and len(M)==3
                    elif x==2 and o==0:
                        # A theta with three matched cross pairs.
                        assert len(M)==3 and all(len(e)==1 for e in arms)
                    else:
                        assert next(valid_caps(x,arms,M),None) is not None, (x,arms,M)
    print(dict(sorted(totals.items())))
    assert set(totals)=={(2,0,6,3),(2,1,5,2),(3,3,6,3),(4,6,6,3)}


if __name__=="__main__":
    main()
