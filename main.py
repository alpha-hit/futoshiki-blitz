"""Futoshiki Blitz solver.

Candidate designs drafted for this entry:
  1. Queue-driven bitmask domains: singleton elimination in rows/columns,
     inequality bound trimming through empty cells, MRV branching.
     Chosen: it uses every clue type during propagation, so the search
     tree stays tiny even on minimal-clue 8x8 grids, and each step is a
     few integer ops.
  2. Row-permutation DFS: precompute each row's legal permutations and
     stack rows against column masks. Rejected: 40320 permutations for
     N=8 must be filtered per puzzle, and cross-row inequalities only
     bite late, so sparse puzzles blow up.
  3. Plain cell-by-cell backtracking checking filled neighbours only.
     Rejected: ignores bounds through empty cells; the brief's hard
     puzzles need over a million tries that way.

Reads a batch from /input/<id>.in and writes /output/<id>.out when
/input holds a file (the grader layout); otherwise reads stdin and
writes stdout, so the public sample can be checked by hand.
"""
import os
import sys

# ABOVE[m]: bits for values > m. BELOW[m]: bits for values < m.
# Value v is bit (1 << v), v in 1..8.
ABOVE = [0] * 10
BELOW = [0] * 10
for _m in range(10):
    for _v in range(1, 9):
        if _v > _m:
            ABOVE[_m] |= 1 << _v
        if _v < _m:
            BELOW[_m] |= 1 << _v

# Per-size static tables, built once and reused across the batch.
_TABLES = {}


def tables(n):
    t = _TABLES.get(n)
    if t is not None:
        return t
    nn = n * n
    peers = []
    for i in range(nn):
        r, c = divmod(i, n)
        ps = [r * n + cc for cc in range(n) if cc != c]
        ps += [rr * n + c for rr in range(n) if rr != r]
        peers.append(tuple(ps))
    units = []
    for r in range(n):
        units.append(tuple(r * n + c for c in range(n)))
    for c in range(n):
        units.append(tuple(r * n + c for r in range(n)))
    full = (1 << (n + 1)) - 2  # bits 1..n
    t = (peers, units, full)
    _TABLES[n] = t
    return t


def propagate(dom, stack, peers, greater, smaller, full):
    """Shrink domains until fixed point. False on contradiction.

    stack holds cells whose domain just shrank.
    greater[i]: cells that must exceed i. smaller[i]: cells below i.
    """
    inqueue = bytearray(len(dom))
    for i in stack:
        inqueue[i] = 1
    above = ABOVE
    below = BELOW
    while stack:
        i = stack.pop()
        inqueue[i] = 0
        d = dom[i]
        if d == 0:
            return False
        if d & (d - 1) == 0:
            # Singleton: its value leaves the row and column.
            nd_bit = ~d
            for p in peers[i]:
                pd = dom[p]
                if pd & d:
                    pd &= nd_bit
                    if pd == 0:
                        return False
                    dom[p] = pd
                    if not inqueue[p]:
                        inqueue[p] = 1
                        stack.append(p)
        # Inequality bounds through this cell, filled or not:
        # a greater neighbour must beat i's smallest possible value,
        # a smaller neighbour must stay under i's largest.
        lo = (d & -d).bit_length() - 1
        hi = d.bit_length() - 1
        keep_g = above[lo]
        for j in greater[i]:
            jd = dom[j]
            nj = jd & keep_g
            if nj != jd:
                if nj == 0:
                    return False
                dom[j] = nj
                if not inqueue[j]:
                    inqueue[j] = 1
                    stack.append(j)
        keep_s = below[hi]
        for j in smaller[i]:
            jd = dom[j]
            nj = jd & keep_s
            if nj != jd:
                if nj == 0:
                    return False
                dom[j] = nj
                if not inqueue[j]:
                    inqueue[j] = 1
                    stack.append(j)
    return True


def hidden_singles(dom, units):
    """Assign values that fit in only one cell of a row/column.

    Returns a list of newly assigned cells, [] if none, None on
    contradiction (a value with no home in some unit).
    """
    changed = []
    for unit in units:
        once = 0
        twice = 0
        for i in unit:
            d = dom[i]
            twice |= once & d
            once |= d
        singles = once & ~twice
        if singles:
            for i in unit:
                d = dom[i]
                hit = d & singles
                if hit:
                    if d & (d - 1):
                        # d holds exactly one single-home value in a
                        # consistent puzzle; assign it.
                        if hit & (hit - 1):
                            return None
                        dom[i] = hit
                        changed.append(i)
                    singles &= ~hit
                    if not singles:
                        break
        # Naked pairs: two cells holding the same two values lock
        # those values out of the rest of the unit.
        pair_seen = {}
        for i in unit:
            d = dom[i]
            if d.bit_count() == 2:
                if d in pair_seen:
                    for j in unit:
                        if j != i and j != pair_seen[d] and dom[j] & d:
                            nd = dom[j] & ~d
                            if nd == 0:
                                return None
                            dom[j] = nd
                            changed.append(j)
                else:
                    pair_seen[d] = i
    return changed


def search(dom, peers, units, greater, smaller, full, degree):
    """Depth-first search over propagated domains; returns solved dom."""
    # Hidden singles to a fixed point before branching.
    while True:
        changed = hidden_singles(dom, units)
        if changed is None:
            return None
        if not changed:
            break
        if not propagate(dom, changed, peers, greater, smaller, full):
            return None
    # Branch on the most constrained open cell (MRV, degree tiebreak).
    best = -1
    best_key = None
    for i, d in enumerate(dom):
        c = d.bit_count()
        if c > 1:
            key = (c, -degree[i])
            if best_key is None or key < best_key:
                best_key = key
                best = i
                if c == 2 and degree[i] >= 6:
                    break
    if best < 0:
        return dom
    d = dom[best]
    # Least-constraining value first: the value fewest peers still
    # allow is the likeliest to lead straight to the unique solution.
    bits = []
    while d:
        bit = d & -d
        d ^= bit
        hits = 0
        for p in peers[best]:
            if dom[p] & bit:
                hits += 1
        bits.append((hits, bit))
    bits.sort()
    for _, bit in bits:
        child = dom[:]
        child[best] = bit
        if propagate(child, [best], peers, greater, smaller, full):
            solved = search(child, peers, units, greater, smaller,
                            full, degree)
            if solved is not None:
                return solved
    return None


def solve_one(n, givens, ineqs):
    peers, units, full = tables(n)
    nn = n * n
    greater = [[] for _ in range(nn)]
    smaller = [[] for _ in range(nn)]
    degree = [0] * nn
    for a, b in ineqs:  # a < b
        greater[a].append(b)
        smaller[b].append(a)
        degree[a] += 1
        degree[b] += 1
    dom = [full] * nn
    stack = []
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << v
            stack.append(i)
    # Every cell starts in the queue so inequality bounds from empty
    # cells (e.g. a chain forcing a minimum) apply from the start.
    stack.extend(range(nn))
    if not propagate(dom, stack, peers, greater, smaller, full):
        return dom
    solved = search(dom, peers, units, greater, smaller, full, degree)
    return solved if solved is not None else dom


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        dom = solve_one(n, givens, ineqs)
        for r in range(n):
            row = dom[r * n:(r + 1) * n]
            out_lines.append(" ".join(
                str((d & -d).bit_length() - 1) for d in row))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve_batch(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
