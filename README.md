# Exact bisections of bridgeless cubic graphs: code and data

This archive contains the executable finite checks and exact data accompanying
*Exact bisections of bridgeless cubic graphs*. It contains 25 verifier programs,
14 expected JSON outputs, four data files, and one reproduction entrypoint.
It can be unpacked as a standalone repository: no external repository, account,
network service, graph download or solver is needed.

## Run

Prerequisites: Python 3.9 or newer and Node.js on `PATH`. Only their standard
libraries and built-in modules are used. The tested versions are Python 3.14.2
and Node.js v25.2.1; other versions have not been separately certified.

From the extracted directory, run:

```sh
python3 run.py
```

The default run takes about one minute on the tested machine. It verifies input
hashes, runs all 25 jobs, compares all 14 JavaScript outputs with their complete
expected JSON objects, regenerates all 6480 R1 witnesses and compares them
byte-for-byte with the supplied data. It exits unsuccessfully on any failure.
Logs, regenerated witnesses and a machine-readable summary are written into
`results/`. To select another location or check file integrity alone:

```sh
python3 run.py --output new-results
python3 run.py --integrity-only
```

Keep assertions enabled: do not pass `-O` or set `PYTHONOPTIMIZE`. The runner
rejects these modes. No package-installation step is needed.

## Data and checks

| Data or finite predicate | Coverage |
|---|---|
| `data/r1-witnesses.json` | All 2160 labelled Petersen restorations for each of K0, K1 and K2; 6480 checked witnesses in total |
| R1 deletion/wiring domain | All 105 unordered pairs of edges: 30 incident pairs with 12 endpoint orders and 75 disjoint pairs with 24 orders, for each body |
| `data/marked-square-witnesses.json` | 120 eligible R2 boundary words and 120 older orbit-representative K1/K2 restoration witnesses; these are distinct domains |
| Petersen triangle expansions | All 1023 nonempty vertex subsets |
| Ten-vertex two-active tree | 166 charge/guard requests |
| Exact strip transfer | 256 signatures; every one of the 7012 length-seven weighted triples survives at length eight |
| Joint seed | All 65536 signed boundary words, including 18104 infeasible words |
| Midpoint/first-return guards | 34304 and 10720 profiles |
| Passive port adjacency | 529536 profiles |
| Sparse strip interfaces | 825728 profiles across six move types |
| Twin active midpoint | 551808 profiles; all 3072 cases requiring the third move admit it |
| Private midpoint / sign change | 11520 private profiles with 256 specified growth cases; 504 sign-change profiles |
| Twelve-vertex body | 24 singleton, 60 pair and 40 triple requests, plus 162 cross-row cycle templates |
| `data/neutral-switch-26.json` | One labelled 26-vertex control graph and its signings |

The R1 checker uses whole-graph balance; it does not impose separate balance on
the exterior and inserted body. It enumerates all labelled cases directly,
then independently checks each witness on the full restored graph. The supplied
witness schema gives the vertex orders, deleted-edge indices, endpoint orders
and positive-vertex bit masks. Repeated outside contacts share a single matching
allowance. The full R1 domain includes disjoint-edge K0 restorations as well as
the incident-edge cases covered by the older square-base calculations.

`data/bowtie-reference.json` supplies exact count comparisons after the independent
sparse calculation has made its cap decisions. `expected/` contains complete
prior JSON outputs for comparison after each JavaScript calculation has run.
These reference outputs do not replace execution of the enumerations.

## Positive and negative controls

The R1 job accepts the cube's parity bisection and rejects all 252 balanced words
on Petersen. It rejects an unbalanced cube word, a balanced word with an
excessive monochromatic degree, removal of all disjoint K0 cases, a duplicate
certificate row and a one-bit witness corruption. The package runner also
rejects changed or missing inventoried inputs and unsupported assertion-disabled
Python execution. These controls supplement the exhaustive checks.

## Files and provenance

- `checks/`: 14 JavaScript and 11 Python programs. The Python strip calculation
  constructs literal three-vertex cells independently of the JavaScript transfer.
- `data/`: the required mathematical inputs and the 6480 regenerated R1 witnesses.
- `expected/`: exact JSON outputs for all 14 JavaScript jobs.
- `jobs.json`: the complete ordered replay specification.
- `MANIFEST.json`: relative filenames, byte counts and SHA-256 digests checked by
  the runner. `SHA256SUMS` covers the complete distribution.
- `PROVENANCE.json`: original and distributed content hashes with the limited
  packaging adaptations recorded. Filenames/import paths were simplified; the
  algorithms and mathematical graph/signing data were retained. Nonmathematical
  metadata was removed from the neutral-switch control.
- `validation.json`: the observed clean-extraction run, including versions,
  per-job results, comparisons and timings. Its log filenames refer to files
  regenerated in `results/`; bulky duplicate logs are not distributed.

This compact archive contains executable mathematics and its required data.
The detailed proof manuscript and its documentary supplement are separate.
Historical draft notes and reviews are not required to run these programs and
are not included. No publication, hosting or repository access is part of the run.

## Mathematical scope

Successful execution checks the stated finite predicates, using exact integer
arithmetic, subject to the implementations and runtimes. The mathematical proof
must separately show that its physical cases reach these interfaces and that
the weighted strip inclusion covers arbitrary lengths. Passing these programs
is not a graph census proof or a proof-assistant formalization.

## Separate rooted-colouring extension (v1.1.0)

The [order-44 extension](extensions/order44-rooted/README.md) supplies and
independently verifies 2,046 original rooted majority colourings, covering
every edge of the 31 published order-44 snarks of oddness four and cyclic
connectivity exactly four. Its original graph input, primary-paper labelled
adjacency lists, solved masks, original search program and provenance are
bundled separately. Run:

```sh
python3 extensions/order44-rooted/verify.py
```

This uses Python's standard library only. See the extension README for exact
scope, source citations, labels and optional live-source/solver replay. The
core `python3 run.py` command and its 25 jobs remain unchanged; the v1.0.0 tag
and release assets retain their original bytes.

## Local words and raw birth checks (v1.2.0)

The [manuscript-local addition](extensions/manuscript-local/README.md) supplies
independent executable checks of the finite raw words and cap calculations
in §§3.2, 4.2 and 4.3, and all 14 raw birth configurations in §5.4. Run:

```sh
python3 extensions/manuscript-local/run.py
```

It uses Python's standard library only and includes falsifying controls.
The accompanying README gives exact coverage and distinguishes the tested
finite models from structural proof obligations. All previous core checks
and all 2,046 order-44 rooted witnesses are retained.
