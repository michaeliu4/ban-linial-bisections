# Rooted colourings of the 31 published order-44 oddness-four snarks

This separate finite extension supplies **2,046 original solved colourings**:
one for each of the 66 edges of each of 31 graphs. It accompanies the rooted
extension of *Exact bisections of bridgeless cubic graphs*. The v1.0.0 core
25-job package and the present extension have separate reproduction commands.
No manuscript, private conversation or account information is included.

## One-command offline verification

From the repository or complete release-archive root:

```sh
python3 extensions/order44-rooted/verify.py
```

Python 3.9 or newer is sufficient; only the standard library is used. The
bundled input, primary-paper adjacency lists and solved masks are sufficient:
no download, solver, compiler, nauty installation or account is required.
The same command works with assertions disabled because validation uses
explicit checks. Any failure exits unsuccessfully. For a standalone copy of
this directory, run `python3 verify.py` instead.

The verifier checks hashes; exact order and complete coverage of all 31 input
records and all 66 edge indices per record; cubicity, connectedness,
bridgelessness and girth five; the labelled match with Appendix 2; and every
original mask on the physical graph obtained by subdividing the indicated
edge. It checks 23 positive and 22 negative vertices, positive root 44, the
subdivision degree sequence and monochromatic degree at most one at every
vertex. It independently searches for a perfect matching in the 44-vertex
graph obtained by deleting that root. Four corrupted-colouring controls are
rejected, including a balanced colouring with excessive monochromatic degree.

To also download the two public inputs again, and compile the original C++17
solver to regenerate and compare every original mask, run:

```sh
python3 extensions/order44-rooted/verify.py --check-sources --regenerate
```

This optional command additionally requires network access and `c++` on PATH.
It checks live data against the bundled graph6 bytes and the primary paper's
labelled adjacency lists. The original solver is byte-for-byte preserved;
its complete witness stream must match the saved original stream. Search
statistics in `witnesses.json` describe the original run, not a timing promise.

## Graph source and exact scope

Jan Goedgebeur, Edita Máčajová and Martin Škoviera, *The smallest nontrivial
snarks of oddness 4*, Discrete Applied Mathematics **277** (2020), 139–162,
[doi:10.1016/j.dam.2019.09.020](https://doi.org/10.1016/j.dam.2019.09.020).
The [author preprint](https://arxiv.org/abs/1901.10911), Theorem 6, supplies the
classification and completeness statement; [Appendix 2](https://arxiv.org/html/1901.10911v1)
supplies all 31 labelled adjacency lists. `paper-adjacency.json` contains only
those mathematical lists extracted on 2026-12-08. Every list agrees with the
corresponding graph6 input without relabelling or reordering.

The graph6 input is the original [House of Graphs file](https://houseofgraphs.org/data/snarks/oddness4/snarks_44.04.oddness4.cyc4.g6),
linked from its [snark directory](https://houseofgraphs.org/meta-directory/snarks#oddness_4):
`snarks_44.04.oddness4.cyc4.g6`, 4,960 bytes, SHA-256
`d701f0cffce5aaba17315d2d9d3851bb747c4e1ece3e2cf188522237b388a0ef`.
The `.04` in the filename is retained; the graphs have girth five.

The finite domain is the published 31 nonisomorphic snarks of **order 44,
oddness exactly four, and cyclic connectivity exactly four**. They are
cyclically four-edge-connected. This package does not claim a census of graphs
with cyclic connectivity at least four. Classification, oddness and exact
cyclic connectivity, as well as nonisomorphism and completeness, are taken
from the cited paper; this verifier does not reprove those claims. The
original recorded check also used nauty 2.9.3 to confirm 31 isomorphism classes;
that optional historical check is not required by this release's verifier.

## Rooted-data provenance and labels

The colouring masks are our original solved witnesses from the 2026-12-08
rooted search, **not data supplied by the graph-list authors**. `witnesses.json`
retains all original masks and the original solver-source, input and witness-
stream hashes. Only a machine-specific installation path was removed from the
original results JSON. `PROVENANCE.json` records that transformation and the
original results hash. The C++ search program is bundled unchanged.

Labels are relative to the exact distributed input. `file_record` is 1-based
in graph6 file order; vertices are 0..43. Edge indices 0..65 list present edges
in graph6 order: upper endpoint j increases first, then lower endpoint i.
For each edge, remove it and join both endpoints to new vertex 44. Entry e of
`positive_masks_by_edge` is an integer whose set bits give the positive
vertices for edge index e; unset bits among 0..44 are negative. Bit 44 is set.
No quotient by automorphisms or sampling is used.

These checks verify a finite family of rooted majority colourings. They do
not prove the unrestricted rooted theorem or the Ban–Linial conjecture.

## Citation

*Exact bisections of bridgeless cubic graphs: code and data*, release v1.1.0,
order-44 rooted-colouring extension (2026).
<https://github.com/michaeliu4/ban-linial-bisections/releases/tag/v1.1.0>.
Cite the Goedgebeur–Máčajová–Škoviera paper above for the graph class and its
completeness, and this release for the rooted colourings and verifier.
