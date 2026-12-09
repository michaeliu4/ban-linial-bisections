#!/usr/bin/env python3
"""Independent stdlib checks of local finite calculations in §§3.2, 4.2, 4.3.

No imports from the existing certificate engine. Signs are +/-1. A patch
lists every edge touching a flipped vertex; omitted exterior edges have
constant cost. For admissible switches, all named recipients are distinct
and initially free except the explicitly released old mate. Unlisted
neighbours can be completed by fixed proper edges. This is a check of those
literal patches, NOT enumeration of all contact identifications or a proof
that every physical configuration reduces to one of them.

Coverage: both printed §3.2 raw words and the SSS excursion; five §4.2
repair patches (including the released-mate variant); §4.3's ten-vertex
cap with explicit sibling guards and all printed counts/minima; all six
rerooted exteriors, their native phases and 16 claw assignments; and the
two finite neutral transports and four bounded exterior switches in §4.3.
The latter are composed with an actual ten-vertex cap. Sign complements
are checked.

Excluded: global hypotheses, least-mixed existence, structural absence of
extra edges, all contact identifications, good-centre maximality arguments,
all-distance geodesic and saturation-transport arguments, and the reduction
of arbitrary exterior recolourings to the cap requests. No theorem claim.
"""
from collections import Counter
from itertools import combinations, product
import json


def need(value, message):
    if not value:
        raise AssertionError(message)


def edges(text):
    return [tuple(e.split('-')) for e in text.split()]


def signs(plus, minus):
    return dict([(v, 1) for v in plus.split()] + [(v, -1) for v in minus.split()])


def cost(s, ee):
    return sum(s[u] == s[v] for u, v in ee)


def loads(s, ee):
    d = Counter()
    for u, v in ee:
        if s[u] == s[v]:
            d[u] += 1
            d[v] += 1
    return d


def admissible(s, ee):
    return max(loads(s, ee).values(), default=0) <= 1


def flipped(s, word):
    out = dict(s)
    for v in word:
        out[v] *= -1
    return out


def fixed(s, ee, owner, sequence):
    for i, sign in enumerate(sequence):
        name = f'{owner}_fixed_{i}'
        s[name] = sign
        ee.append((owner, name))


def raw_case(s, ee, word, expected):
    for factor in (1, -1):
        initial = {v: factor * z for v, z in s.items()}
        now = dict(initial)
        c0 = cost(now, ee)
        trajectory = [0]
        for v in word:
            now[v] *= -1
            trajectory.append(cost(now, ee) - c0)
        need(trajectory == expected, ('raw trajectory', trajectory, expected))
        need(admissible(initial, ee) and admissible(now, ee), 'raw endpoints')
        need({v for v in now if now[v] != initial[v]} == set('CABD'), 'star endpoints')
        need(sum(now.values()) - sum(initial.values()) == -2 * sum(initial[v] for v in 'CABD'), 'raw charge change')
    return trajectory


def raw_checks():
    ee = edges('C-A C-B C-D A-p p-t t-v')
    s = signs('A B D p v', 'C t')
    for v, seq in {'A':[-1], 'B':[1,-1], 'D':[1,-1], 'p':[-1], 't':[-1], 'v':[-1,1]}.items():
        fixed(s, ee, v, seq)
    a = raw_case(s, ee, 'p t B v C D A p t v'.split(), [0,1,0,1,0,1,0,1,0,1,0])
    # The order is substantive: omitting the second p flip fails endpoint parity.
    need(set(v for v,n in Counter('p t B v C D A t v'.split()).items() if n%2) != set('CABD'), 'raw falsifier')
    ee = edges('C-A C-B C-D A-p B-q p-q p-t q-w')
    s = signs('C p w', 'A B D q t')
    for v, seq in {'A':[-1], 'B':[1], 'D':[1,-1], 't':[-1,1], 'w':[1,-1]}.items():
        fixed(s, ee, v, seq)
    b = raw_case(s, ee, 'q w A p C D B t q w p t'.split(), [0,1,0,1,0,1,0,1,0,1,0,1,0])
    ee = edges('C-A C-B C-D t-v v-r')
    s = signs('A B D t r', 'C v')
    for arm in 'ABD':
        fixed(s, ee, arm, [1,-1])
    for v, seq in {'t':[1,-1], 'v':[-1], 'r':[1,-1]}.items():
        fixed(s, ee, v, seq)
    c = raw_case(s, ee, 't v r A B C D r v t'.split(), [0,1,0,-1,0,1,0,-1,0,1,0])
    # Old end match invalidates the distinct-old-mate excursion hypothesis.
    mate_edges = edges('t-v v-r t-r t-x v-y r-z')
    old = signs('t r', 'v x z y')
    need(cost(flipped(old, ['t','v','r']), mate_edges) - cost(old,mate_edges) == 1, 'SSS end-mate control')
    return {'pin_SS':a, 'adjacent_active':b, 'SSS':c}


def repair(s, ee, word, recipients, gain=2, delta=None):
    need(all(sum(v in e for e in ee) == 3 for v in word), 'all flipped incidences listed')
    for factor in (1, -1):
        old = {v:factor*z for v,z in s.items()}
        new = flipped(old, word)
        need(admissible(old, ee) and admissible(new, ee), ('repair loads', word, loads(new,ee)))
        need(sum(new.values()) - sum(old.values()) == factor*gain, 'repair charge')
        fresh = [e for e in ee if old[e[0]] != old[e[1]] and new[e[0]] == new[e[1]]]
        actual = {v for e in fresh for v in e if v not in word}
        need(actual == set(recipients), ('recipient set', actual, recipients))
        if delta is not None:
            need(cost(new, ee)-cost(old, ee) == delta, 'repair cost')


def repair_checks():
    # §4.2: p has three arm neighbours, of which a,b are old mates.
    s = signs('p C D E', 'a b d md')
    ee = edges('p-a p-b p-d a-b a-C b-D d-E d-md')
    repair(s, ee, ['p','a','d'], ['b','C','E'])
    # §4.2: two nonmated arms and a free third neighbour.
    s = signs('p C D', 'a b t ma mb')
    ee = edges('p-a p-b p-t a-C a-ma b-D b-mb')
    repair(s, ee, ['p','a','b'], ['t','C','D'])
    # Merge the two same-sign recipients: the new load is two.
    bad = [(u, 'C' if v == 'D' else v) for u,v in ee]
    need(not admissible(flipped(s,['p','a','b']),bad), 'recipient collision control')
    # §4.2: shared a0 matched to t, and a free u beyond r.
    s = signs('p C D r mr', 'a b a0 t u ma mb')
    ee = edges('p-a p-b p-t a-C a-ma b-D b-mb C-a0 D-a0 a0-t t-r r-mr r-u')
    repair(s, ee, ['p','a','b','t','r'], ['C','D','u'])
    # §4.2: t,r,u switch with free w, then w an old mate of r.
    s = signs('p r w mr', 't u a0 mu')
    ee = edges('p-t t-r t-a0 r-u r-mr u-w u-mu')
    repair(s, ee, ['t','r','u'], ['p','w'])
    s = signs('p r w', 't u a0 mu')
    ee = edges('p-t t-r t-a0 r-u r-w u-w u-mu')
    repair(s, ee, ['t','r','u'], ['p','w'])
    # §4.3: neutral t,v transport, r free or released/rematched old mate of t.
    s = signs('t r mt', 'v u mv')
    ee = edges('u-t t-v v-r t-mt v-mv')
    repair(s, ee, ['t','v'], ['u','r'], gain=0, delta=0)
    s = signs('t r', 'v u mv z')
    ee = edges('u-t t-v v-r t-r v-mv r-z')
    repair(s, ee, ['t','v'], ['u','r'], gain=0, delta=0)
    return {'section_4_2_patches':5, 'section_4_3_neutral_patches':2, 'signs_each':2}


TREE = [(0,1),(0,2),(0,3),(1,4),(1,5),(2,6),(2,7),(3,8),(3,9)]
CONTACTS = [(leaf,s) for leaf in range(4,10) for s in (-1,1)]
WORDS = list(product((-1,1),repeat=10))


def cap_words(flips, guards, charge):
    for w in WORDS:
        if sum(w) != charge:
            continue
        d = [0]*10
        for u,v in TREE:
            if w[u] == w[v]:
                d[u] += 1
                d[v] += 1
        valid = True
        for i,(owner,s) in enumerate(CONTACTS):
            if w[owner] == s*(-1 if i in flips else 1):
                d[owner] += 1
                if i in guards:
                    valid = False
        if valid and max(d) <= 1:
            yield w


def cap_checks():
    totals, minima = Counter(), {}
    def test(label, flip, charge, guard=None):
        flip = set(flip)
        guards = set(guard) if guard is not None else flip | {i^1 for i in flip}
        words = list(cap_words(flip, guards, charge))
        need(words, ('cap empty',label,flip,guards,charge))
        totals[label] += 1
        minima[label] = min(minima.get(label,1025),len(words))
    for i,(_,s) in enumerate(CONTACTS):
        test('1_zero',[i],0)
        test('1_two',[i],2*s)
        test('2_guard',[],2*s,[i])
    for i,j in combinations(range(12),2):
        li,s = CONTACTS[i]
        lj,t = CONTACTS[j]
        if li != lj:
            test('3_pair',[i,j],s+t)
        if s == t:
            test('4_same_pair',[i,j],4*s)
    for ijk in combinations(range(12),3):
        if len({CONTACTS[i][1] for i in ijk}) == 1:
            test('5_same_triple',ijk,4*CONTACTS[ijk[0]][1])
    labels = ['1_zero','1_two','2_guard','3_pair','4_same_pair','5_same_triple']
    need([totals[k] for k in labels] == [12,12,12,60,30,40], 'cap request counts')
    need([minima[k] for k in labels] == [2,2,1,2,1,1], ('cap minima',minima))
    need(not list(cap_words([],set(range(12)),0)), 'all mixed seams guarded control')
    need(not list(cap_words([0],{0,1},10)), 'unsupported charge control')
    return {'requests':dict(totals), 'minimum_solutions':minima}


def exterior_switch_checks():
    """Four bounded exterior patches, with distinct noncontact recipients.

    Each contact has exterior degree two; its third edge is the seam to
    the ten-vertex cap. Each other changed site has all three incidences
    listed. Named sites are distinct. Recipients have zero unlisted old
    equalities. Contact indices below select a representative leaf placement;
    cap_checks separately enumerates every permitted placement. We do not
    infer that an arbitrary graph satisfies these local hypotheses.
    """
    cases = [
        # Two nonmated saturated neighbours of u. p is the unchanged
        # contact predecessor in the d=2 case (the most guarded version).
        ('two_midpoints',
         signs('u f1 f2 z', 'p t1 t2 m1 m2'),
         edges('u-p u-t1 u-t2 p-z t1-f1 t1-m1 t2-f2 t2-m2'),
         ['u','t1','t2'], {'p':0}, {'p'}, {'p','f1','f2'}, 2),
        # d>=3 with an extra contact h at the first interior vertex.
        ('p_v1_h',
         signs('p h v2', 'v1 sp sh'),
         edges('p-v1 h-v1 v1-v2 p-sp h-sh'),
         ['p','v1','h'], {'p':1,'h':3}, set(), {'sp','sh','v2'}, -2),
        # d=2 version. t releases mt; all edges at u stay proper.
        ('p_u_h_t',
         signs('p h t mt', 'u sp sh f'),
         edges('p-u h-u u-t p-sp h-sh t-f t-mt'),
         ['p','u','h','t'], {'p':1,'h':3}, set(), {'sp','sh','f'}, -4),
        # Proper H, length-two path whose middle has a third contact.
        ('three_contact_star',
         signs('p h k', 'v sp sh sk'),
         edges('v-p v-h v-k p-sp h-sh k-sk'),
         ['p','h','k','v'], {'p':1,'h':3,'k':5}, set(), {'sp','sh','sk'}, -4),
    ]
    results = {}
    for name,s,ee,word,contact_ids,guard_contacts,recipients,gain in cases:
        for v in word:
            need(sum(v in e for e in ee) == (2 if v in contact_ids else 3),
                 ('complete exterior degree',name,v))
        for factor in (1,-1):
            old = {v:factor*z for v,z in s.items()}
            new = flipped(old,word)
            need(admissible(old,ee) and admissible(new,ee), ('exterior loads',name))
            actual_gain = sum(new.values())-sum(old.values())
            need(actual_gain == factor*gain, ('exterior charge',name))
            fresh = [e for e in ee if old[e[0]] != old[e[1]] and new[e[0]] == new[e[1]]]
            need({v for e in fresh for v in e if v not in word} == recipients,
                 ('exterior recipients',name))
            ids = {v:(i if factor==1 else i^1) for v,i in contact_ids.items()}
            need(all(old[v] == CONTACTS[i][1] for v,i in ids.items()), 'contact sign map')
            flip = {i for v,i in ids.items() if v in word}
            guards = flip | {i^1 for i in flip} | {ids[v] for v in guard_contacts}
            candidates = list(cap_words(flip,guards,-actual_gain))
            need(candidates, ('balancing cap',name))
            # Compose the first cap witness with the full exterior patch,
            # checking actual seam incidences, including at recipients.
            cap = candidates[0]
            combined = dict(new)
            combined.update({('tree',i):cap[i] for i in range(10)})
            joint = list(ee)+[(('tree',u),('tree',v)) for u,v in TREE]
            reverse_ids = {i:v for v,i in ids.items()}
            for i,(leaf,old_sign) in enumerate(CONTACTS):
                v = reverse_ids.get(i,('contact',i))
                if i not in reverse_ids:
                    combined[v] = old_sign
                joint.append((('tree',leaf),v))
            need(admissible(combined,joint), ('composed patch loads',name))
            need(actual_gain+sum(cap)==0, ('composed charge',name))
        results[name] = {'old_orientation_exterior_charge_change':gain,
                         'required_cap_charge':-gain, 'signs_checked':2}
    return results


def reroot_checks():
    ee = list(TREE) + [(leaf,10+i) for i,(leaf,_) in enumerate(CONTACTS)]
    fixed_signs = {10+i:s for i,(_,s) in enumerate(CONTACTS)}
    count = 0
    for root in (1,2,3):
        removed = {root,0,2*root+2,2*root+3}
        arms = sorted(removed-{root})
        branches = sorted({1,2,3}-{root})
        for phase in (-1,1):
            exterior = dict(fixed_signs)
            for b,z in zip(branches,(phase,-phase)):
                exterior[b] = z
                exterior[2*b+2] = exterior[2*b+3] = -z
            eedges = [(u,v) for u,v in ee if u not in removed and v not in removed]
            need(sum(exterior[v] for v in range(10) if v not in removed)==0,'reroot charge')
            need(cost(exterior,eedges)==4 and admissible(exterior,eedges),'reroot exterior')
            ld = loads(exterior,eedges)
            for arm in arms:
                pins = [v if u==arm else u for u,v in ee if arm in (u,v) and (v if u==arm else u) not in removed]
                need(len(pins)==2 and sum(exterior[p] for p in pins)==0,'mixed row')
                need(all(ld[p]==0 for p in pins),'free reroot pins')
            for word in product((-1,1),repeat=4):
                now = dict(exterior)
                now.update(zip([root]+arms,word))
                k = sum(now[a]==now[root] for a in arms)
                need(cost(now,ee)==7+k,'claw cost')
                if k==0:
                    need(admissible(now,ee) and sum(now[v] for v in range(10))==-2*now[root],'native sink')
                if k==2:
                    need(cost(now,ee)==9,'mixed reconstruction cost')
                    reached=set()
                    for a,b in product(removed,repeat=2):
                        step=flipped(now,[a]); end=flipped(step,[b])
                        if cost(step,ee)<cost(now,ee) and cost(end,ee)<cost(step,ee) and admissible(end,ee):
                            reached.add(sum(end[v] for v in range(10)))
                    need(reached=={-2,2},'two opposite two-step sinks')
            count += 1
    return {'rerooted_exteriors':count,'claw_assignments':16*count}


def main():
    print(json.dumps({'passed':True, 'raw_words':raw_checks(), 'repairs':repair_checks(),
                      'ten_vertex_caps':cap_checks(), 'reroots':reroot_checks(),
                      'bounded_exterior_switches':exterior_switch_checks(),
                      'falsifying_controls':5,
                      'scope':'literal local patches only; see module docstring for exclusions'},indent=2))


if __name__ == '__main__':
    main()
