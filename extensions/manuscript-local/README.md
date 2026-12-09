# Manuscript local words and raw birth configurations

This v1.2.0 addition makes the local finite computations in §§3.2, 4.2, 4.3
and 5.4 of *Exact bisections of bridgeless cubic graphs* executable separately
from the existing 25-job core and the 2,046 rooted-colouring witnesses.
The manuscript source hashes are recorded in `PROVENANCE.json` to fix the
statements used. No manuscript or private account record is distributed.

From the complete release-archive or repository root, run:

```sh
python3 extensions/manuscript-local/run.py
```

Python 3.9 or newer and its standard library suffice. This checks input hashes,
runs both new programs, and compares their complete recomputed JSON outputs
against `check_words-expected.json` and `check_births-expected.json`. No original
research repository, external download, account, compiler or solver is needed.
From a standalone copy of this directory, use `python3 run.py`.

## Raw births: §5.4

`check_births.py` independently constructs the ten-vertex seed from the exact
11 internal edges and native signs in §5.1. Its terminal order is `(a,b,c,d)`
on the left then right, with signs `(-,+,+,-)` at each end. A left cell adds
`V,J,M` of signs `(-,+,+)` and edges `XV,YJ,VJ,VM`; the old `d` retires and
old `b` becomes the new `c`. It performs zero, one or two such left steps.

For each tested port it replaces that boundary incidence by moving vertices
`p,u,v` of signs `(s,-s,s)` and edges `owner(p)-p`, `p-u`, `u-v`.
Fixed incidences at `p,u,v,v` have signs `-s,-s,s,-s`. All other boundary
incidences keep their native signs. Every moving vertex has total degree
three, counting fixed incidences separately once per physical edge.

A complete breadth-first search in the raw Boolean cube retains only states
of cost at most native cost plus one. It seeks exactly reversal of the
original four vertices `z0,z1,z2,z3`. Intermediate states need not be
admissible. Every returned word is independently replayed by a direct count
of all internal and fixed-incidence equalities; both endpoints are checked
for admissibility and equal cost.

| Birth family | Cases | Moving vertices | Shortest flip-word lengths |
|---|---:|---:|---|
| Seed left `(a,b,c,d)` then right `(a,b,c,d)` | 8 | 13 | 10, 14, 16, 10; 14, 10, 10, 16 |
| First left birth `(d′,a′,b′)` | 3 | 16 | 18, 14, 10 |
| Second left birth `(d′,a′,b′)` | 3 | 19 | 24, 18, 10 |

Each JSON row includes its moving-vertex order, flip indices, complete relative
cost trace and number of discovered states. Numeric flip indices refer to
that row's `moving_vertex_order`. All 14 maximum relative costs are one.

For a falsifying control, each search is repeated with ceiling equal to the
native cost, without the additional one. All 14 searches correctly fail:
the admissible initial state is then isolated. The finite birth program does
not check the structural argument for later right/left births or inheritance
after growth and exterior rephasing. Those remain mathematical obligations.

## Raw words, local switches and ten-site caps: §§3.2, 4.2, 4.3

`check_words.py` uses literal signed adjacency lists and direct equality
counts, without importing the existing certificate engine. It checks both
sign orientations of the following bounded models:

- §3.2: the two printed raw words and the three-saturated-vertex excursion,
  with exact cost traces, endpoint parity, charge and admissibility.
- §4.2: five representative repairs: the three-arm folded case, the two
  nonmated arms, the shared-arm five-vertex case, and the three-vertex
  transport with either a free recipient or a released old mate.
- §4.3: the two neutral transports (free recipient or released old mate),
  and four bounded exterior switches: two midpoints, `p,v1,h`, `p,u,h,t`,
  and the three-contact star. Each of the latter four is composed with an
  actual balancing ten-site cap and all seam equalities are checked jointly.

It exhaustively enumerates the ten-site cap requests. The six request groups
have sizes **12, 12, 12, 60, 30, 40** (166 total) and minimum numbers of
solutions **2, 2, 1, 2, 1, 1**. Sibling guards are imposed explicitly. It also
checks all six rerooted exteriors and their 96 claw assignments: exterior
charge zero and local cost four; native sink charges ±2 and local cost seven;
and cost-nine mixed states reaching both native sinks in two descending flips.

Five falsifying controls check an omitted raw flip, the forbidden old
end-match in the three-saturated-vertex excursion, a collided recipient,
guarding every mixed seam, and an unsupported cap charge.

`checks/two-active-tree.js` already checked existence for the 166 cap requests
in v1.1.0. This addition independently checks their stated minima, explicit
sibling guards and the rerooting arithmetic. `checks/check_terminal_caps.py`
concerns a different twelve-vertex triangle cap.

The repair and exterior-switch fixtures use distinct named recipients and
representative permitted contact placements; they do **not** enumerate all
possible physical identifications. The cap enumeration separately covers
all stated permitted request placements. Structural claims excluding extra
edges, establishing free recipients or good-centre maximality, proving
arbitrary-path/geodesic assertions, and reducing a physical graph to these
literal patches remain mathematical obligations. Fixed incidences contribute
once per edge; omitted exterior edges have constant cost.

## Relation to earlier releases

The v1.1.0 `checks/` directory contained no raw-birth BFS for these 13-, 16-
and 19-vertex cubes. The 25 existing core programs, their data and expected
outputs, and the complete order-44 extension are retained without changes.
Their commands remain:

```sh
python3 run.py
python3 extensions/order44-rooted/verify.py
```

Only the main README's checksum and overall distribution checksums are
refreshed to describe this addition. The v1.0.0 and v1.1.0 releases retain
their original tags and downloadable assets.

Successful execution verifies the stated finite local predicates. It does
not verify the global geometric hypotheses, the reduction to these local
models, arbitrary-depth birth inheritance, or the manuscript theorem.

Citation: *Exact bisections of bridgeless cubic graphs: code and data*,
release v1.2.0, local-word and raw-birth verification addition (2026),
<https://github.com/michaeliu4/ban-linial-bisections/releases/tag/v1.2.0>.
