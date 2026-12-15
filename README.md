[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) [![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/cosmiklispos-design/vertex-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) [![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/cosmiklispos-design/vertex-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover: Fast Exact Graph Kernel

Exact minimum vertex cover sizes for a batch of undirected graphs
(up to 64 graphs, up to 40 vertices each), in pure Python 3.13
standard library. Least CPU time wins.

`main.py` reads the batch from the single `/input/<id>.in` file and
writes one answer per line to `/output/<id>.out`. With no `/input`
file present it falls back to standard input/output, so the public
sample can be checked locally:

```sh
python3 -P -s main.py < sample.txt
```

## How it works

A minimum vertex cover is the complement of a maximum independent
set, so the solver computes the exact independence number of each
graph and answers `active vertices - alpha`. Everything is bitmask
arithmetic on Python integers (one bit per vertex):

- **Component split** — disconnected components are solved apart and
  their answers added; isolated vertices never enter a cover.
- **Kernel reductions** — a vertex of degree 0 or 1, or degree 2
  whose neighbours are adjacent, belongs to some maximum independent
  set: it is taken and its closed neighbourhood dropped. Repeated
  edges collapse naturally in the adjacency bitmasks.
- **Greedy lower bound** — a few static-order greedy independent
  sets (by degree, reversed, and three deterministic pseudo-random
  orders) seed the incumbent.
- **Clique-cover upper bound** — a greedy partition into cliques
  bounds any independent set by the number of cliques; when it meets
  the greedy bound the graph is solved with no branching, and inside
  the search it prunes branches that cannot beat the incumbent.
- **Branching** — otherwise branch on a maximum-degree vertex:
  leave it out, or take it (excluding all its neighbours). A
  dominance memo (`mask -> best count reached`) cuts repeated
  subproblems.

The search is exact for every graph in the brief's range, including
dense, bipartite, planted-cover, regular, and symmetric graphs.

## License

MIT — see [LICENSE](LICENSE).
