"""Check the direct negative-pin cap words on all compatible physical exterior identifications.

A topology gives body edges, native signs, the replacement word, and the
remaining outside incidences. P/N name physically free +/- vertices.
M/m name existing +/- matching mates. An e is negative and free only
after C and its three arms A,B,J have been removed.
"""


def check(
    label, order, old_positives, word, edges, extra, incidence_types, two_active=False
):
    new = {site: int(v) for site, v in zip(order, word)}
    old = {site: int(site in old_positives) for site in order}
    adjacency = {site: set() for site in order}
    for edge in (edges + " " + extra).split():
        u, v = edge
        assert u != v and v not in adjacency[u]
        adjacency[u].add(v)
        adjacency[v].add(u)
    slots = []
    for site, incidences in incidence_types.items():
        for sign in incidences:
            slots.append((site, int(sign in "PM"), sign))
    assert (
        len(new) == len(order)
        and len(word) == len(order)
        and all(
            len(adjacency[site]) + sum(a == site for a, b, c in slots) == 3
            for site in order
        )
    )
    assert sum(new.values()) == sum(old.values()) + 1
    for col in (old, new):
        for site in order:
            assert (
                sum(col[site] == col[v] for v in adjacency[site])
                + sum(col[site] == v for a, v, _ in slots if a == site)
                <= 1
            ), (label, site)
    # P,N physically free positive/negative; M,m positive/negative matching mate; e negative free in the single-claw exterior.
    classes = []
    count = 0

    def finish():
        nonlocal count
        for i, block in enumerate(classes):
            owners = [slots[t][0] for t in block]
            adjacency[100 + i] = set(owners)
            for site in owners:
                adjacency[site].add(100 + i)
        vertices = list(adjacency)
        cycles = {3: set(), 4: set(), 5: set()}

        def walk(path):
            tail = path[-1]
            if len(path) >= 3 and path[0] in adjacency[tail]:
                cycles[len(path)].add(frozenset(path))
            if len(path) < 5:
                for t in adjacency[tail]:
                    if t not in path:
                        walk(path + [t])

        for site in vertices:
            walk([site])
        # Reject a physical square or a triangle meeting a physical pentagon.
        ok = not cycles[4] and not any(a & b for a in cycles[3] for b in cycles[5])
        if ok:
            for i, block in enumerate(classes):
                v = slots[block[0]][1]
                owners = adjacency[100 + i]
                old_matches = [site for site in owners if old[site] == v]
                if len(old_matches) > 1:
                    ok = False
                if (
                    any(slots[slot_index][2] in "PN" for slot_index in block)
                    and old_matches
                ):
                    ok = False
                if any(slots[slot_index][2] == "e" for slot_index in block) and set(
                    old_matches
                ) - set("ABJ"):
                    ok = False
            if ok and two_active:
                # all K centres own shared A, so all proper positive tip contacts are outside K
                for i, block in enumerate(classes):
                    arms = [
                        slots[slot_index][0]
                        for slot_index in block
                        if slots[slot_index][2] == "P"
                        and slots[slot_index][0] in "BJLR"
                    ]
                    if len(arms) > 1 and (
                        len(arms) != 2 or arms[1] not in adjacency[arms[0]]
                    ):
                        ok = False
        if ok:
            count += 1
            for i, block in enumerate(classes):
                v = slots[block[0]][1]
                owners = adjacency[100 + i]
                old_matches = sum(old[site] == v for site in owners)
                new_matches = sum(new[site] == v for site in owners)
                # each type either specifies physical/E_C freeness or supplies a pre-existing mate in the body
                assert new_matches <= 1, (
                    label,
                    [slots[slot_index] for slot_index in block],
                    old_matches,
                    new_matches,
                )
        for i, block in enumerate(classes):
            for site in adjacency[100 + i]:
                adjacency[site].remove(100 + i)
            del adjacency[100 + i]

    def parts(slot_index):
        if slot_index == len(slots):
            finish()
            return
        site, sign, slot_types = slots[slot_index]
        for block in classes:
            if (
                len(block) < 3
                and slots[block[0]][1] == sign
                and all(slots[i][0] != site for i in block)
            ):
                block.append(slot_index)
                parts(slot_index + 1)
                block.pop()
        classes.append([slot_index])
        parts(slot_index + 1)
        classes.pop()

    parts(0)
    assert count > 0, label
    print(label, count, flush=True)


def run(
    label,
    order,
    positives,
    word,
    fixed_edges,
    optional_links,
    outside_incidence,
    two_active=False,
):
    for cross_edges in optional_links:
        slot_types = {site: list(v) for site, v in outside_incidence.items()}
        for edge in cross_edges.split():
            x, y = edge
            for site in [x, y]:
                slot_types[site].remove("m")
        check(
            label + " " + cross_edges,
            order,
            positives,
            word,
            fixed_edges,
            cross_edges,
            slot_types,
            two_active,
        )


star = "CA CB CJ"
both = star + " DA DL DR"
base = star + " Aq qr Br rs Js qt"
run(
    "8",
    "CABJqrst",
    "Crt",
    "10101010",
    base,
    [""],
    dict(A="P", B="m", J="P", s="P", t="eM"),
)
run(
    "9",
    "CABJqrstw",
    "Crtw",
    "101010110",
    base + " sw tw",
    [""],
    dict(A="P", B="m", J="P", t="e", w="e"),
)
base12 = base + " DA DL DR sw"
run(
    "12",
    "CDABJLRqrstw",
    "CDrtw",
    "001101100110",
    base12,
    [""],
    dict(B="m", J="P", L="Pm", R="Pm", t="eM", w="eM"),
)
run(
    "12",
    "CDABJLRqrstw",
    "CDrtw",
    "100001111001",
    base12,
    ["BL", "BR"],
    dict(B="m", J="P", L="Pm", R="Pm", t="eM", w="eM"),
)
tw = both + " Aq qt qu"
two_active_slots = dict(B="Pm", J="Pm", L="Pm", R="Pm", t="eM", u="eM")
run(
    "2 active, 1 link",
    "CDABJLRqtu",
    "CDtu",
    "0011101100",
    tw,
    ["BL"],
    two_active_slots,
    True,
)
run(
    "2 active, 2 links",
    "CDABJLRqtu",
    "CDtu",
    "0010110011",
    tw,
    ["BL JR"],
    two_active_slots,
    True,
)
one = star + " Aq qr Br qt"
one_active_slots = dict(B="m", J="Pm", L="Pm", M="Pm", r="N", t="NM")
run(
    "share A, no B link",
    "CDABJLMqrt",
    "CDrt",
    "1001011100",
    one + " DA DL DM",
    ["", "JL", "JM"],
    one_active_slots,
)
run(
    "share A, B link",
    "CDABJLMqrt",
    "CDrt",
    "1000011110",
    one + " DA DL DM",
    ["BL", "BL JM"],
    one_active_slots,
)
run(
    "share J, no B link",
    "CDABJLMqrt",
    "CDrt",
    "0001111100",
    one + " DJ DL DM",
    [""],
    dict(A="P", B="m", J="m", L="Pm", M="Pm", r="N", t="NM"),
)
run(
    "disjoint B link",
    "CDABJLMRqrt",
    "CDrt",
    "10010011100",
    one + " DL DM DR",
    ["BL", "BL JM", "BL JR"],
    dict(A="P", B="m", J="Pm", L="Pm", M="Pm", R="Pm", r="N", t="NM"),
)
