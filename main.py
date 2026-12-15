import os
import sys

BITS = [1 << i for i in range(40)]
# Deterministic pseudo-random vertex orders for greedy restarts; the
# tests shuffle vertex numbers, so these behave like random orders.
PERMS = [
    sorted(range(40), key=lambda v, s=seed: (v * s) & 0xFFFFFFFF)
    for seed in (2654435761, 2246822519, 3266489917)
]


def clique_cover_bound(adj, mask, limit):
    """Greedy partition of mask into cliques; an independent set takes at
    most one vertex from each clique, so the number of cliques bounds it.
    Stops early once the count passes limit (bound cannot prune then)."""
    count = 0
    m = mask
    while m:
        count += 1
        if count > limit:
            return count
        # Grow one maximal clique inside m, then remove it.
        cand = m
        clique = 0
        while cand:
            lsb = cand & -cand
            v = lsb.bit_length() - 1
            clique |= lsb
            cand &= adj[v]
        m &= ~clique
    return count


def greedy_independent(adj, order, mask):
    """Size of the independent set built by scanning order and taking
    every vertex whose neighbours are all still free."""
    blocked = 0
    taken = 0
    for v in order:
        b = BITS[v]
        if mask & b and not blocked & b:
            taken += 1
            blocked |= adj[v] | b
    return taken


def component_alpha(adj, mask):
    """Exact size of a maximum independent set of the induced subgraph
    on mask (one connected component, no isolated vertices)."""
    # Lower bound: a few cheap greedy passes in different orders.
    verts = []
    m = mask
    while m:
        lsb = m & -m
        verts.append(lsb.bit_length() - 1)
        m ^= lsb
    degrees = [0] * 40
    for v in verts:
        degrees[v] = (adj[v] & mask).bit_count()
    by_degree = sorted(verts, key=degrees.__getitem__)
    best = greedy_independent(adj, by_degree, mask)
    alt = greedy_independent(adj, by_degree[::-1], mask)
    if alt > best:
        best = alt
    for order in PERMS:
        alt = greedy_independent(adj, order, mask)
        if alt > best:
            best = alt

    # Upper bound: if the clique cover meets the greedy bound, done.
    if clique_cover_bound(adj, mask, best) <= best:
        return best

    seen = {}

    def search(mask, cur):
        nonlocal best
        # Reductions: a vertex of degree 0 or 1, or degree 2 whose
        # neighbours are adjacent, belongs to some maximum independent
        # set; take it and drop its closed neighbourhood.
        while True:
            if not mask:
                if cur > best:
                    best = cur
                return
            vertices = mask.bit_count()
            if cur + vertices <= best:
                return
            branch_v = -1
            branch_deg = -1
            reduced = False
            m = mask
            while m:
                lsb = m & -m
                v = lsb.bit_length() - 1
                m ^= lsb
                nb = adj[v] & mask
                deg = nb.bit_count()
                if deg <= 1:
                    cur += 1
                    mask &= ~(nb | lsb)
                    reduced = True
                    break
                if deg == 2:
                    u_lsb = nb & -nb
                    w_lsb = nb ^ u_lsb
                    if adj[u_lsb.bit_length() - 1] & w_lsb:
                        cur += 1
                        mask &= ~(nb | lsb)
                        reduced = True
                        break
                if deg > branch_deg:
                    branch_deg = deg
                    branch_v = v
            if not reduced:
                break

        if clique_cover_bound(adj, mask, best - cur) <= best - cur:
            return
        if seen.get(mask, -1) >= cur:
            return
        seen[mask] = cur

        # Branch on a vertex of maximum degree: leave it out, or take it
        # (which also excludes all of its neighbours).
        b = BITS[branch_v]
        search(mask & ~b, cur)
        search(mask & ~(adj[branch_v] | b), cur + 1)

    search(mask, 0)
    return best


def min_vertex_cover(adj, n):
    active = 0
    for v in range(n):
        if adj[v]:
            active |= BITS[v]
    if not active:
        return 0
    # Split into connected components; covers add up over components.
    alpha = 0
    rest = active
    while rest:
        seed = rest & -rest
        comp = seed
        frontier = seed
        while frontier:
            reach = 0
            f = frontier
            while f:
                lsb = f & -f
                reach |= adj[lsb.bit_length() - 1]
                f ^= lsb
            frontier = reach & rest & ~comp
            comp |= frontier
        alpha += component_alpha(adj, comp)
        rest &= ~comp
    return active.bit_count() - alpha


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = "/input/" + name
            out_path = "/output/" + name[:-3] + ".out"
            break
    if in_path is not None:
        with open(in_path, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()

    nums = iter(map(int, data.split()))
    t = next(nums, 0)
    answers = []
    for _ in range(t):
        n = next(nums)
        m = next(nums)
        adj = [0] * n
        for _ in range(m):
            u = next(nums)
            v = next(nums)
            adj[u] |= BITS[v]
            adj[v] |= BITS[u]
        answers.append(str(min_vertex_cover(adj, n)))

    text = "\n".join(answers)
    if text:
        text += "\n"
    if out_path is not None:
        if not os.path.isdir("/output"):
            os.mkdir("/output")
        with open(out_path, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
