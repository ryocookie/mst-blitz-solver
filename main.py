"""Minimum Spanning Tree Blitz solver.

Input (one graph): first line ``n m``, then ``m`` lines ``u v w`` with
0-based endpoints and an integer weight.  Output: the total weight of a
minimum spanning tree as a single integer, or ``-1`` when the graph is
disconnected.

Method: Kruskal's algorithm.  The pure-Python path packs every edge into
one integer key ``(w << 2s) | (u << s) | v`` (``s`` = bits needed for a
vertex id) using C-level ``map`` chains, so sorting the edges is a sort
of plain ints -- much cheaper than sorting ``(w, u, v)`` tuples.  The
packing preserves weight order even for negative weights, because the
low ``2s`` bits always hold a value below ``2**(2s)``.  A disjoint-set
union with path halving and union by size then scans the sorted keys
and stops as soon as ``n - 1`` edges are taken.

For very dense graphs (``m > 96n``) only the cheapest ``6n`` edges are
selected first with ``heapq.nsmallest`` -- Kruskal almost always
finishes inside those; if the tree is still incomplete the full sorted
list is scanned from the current union-find state (already-seen edges
are then intra-component, so nothing is double-counted), keeping the
result exact.  Standard library only.

In grading, the input is the file in ``/input`` and the answer goes to
``/output/<stem>.out``; otherwise the graph is read from stdin and the
answer written to stdout.
"""

import heapq
import os
import sys
from itertools import repeat
from operator import lshift, or_


def _kruskal_packed(n, m, ints):
    """Kruskal over edges packed into single integer keys."""
    s = n.bit_length()
    s2 = 2 * s
    mask = (1 << s) - 1
    mask2 = (1 << s2) - 1
    # keys[i] = (w << 2s) | (u << s) | v, built by nested C-level maps
    # over the strided slices of the flat integer list.
    uv = map(or_, map(lshift, ints[2::3], repeat(s)), ints[3::3])
    keys = list(map(or_, map(lshift, ints[4::3], repeat(s2)), uv))

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    def scan(ordered_keys):
        nonlocal total, taken
        for k in ordered_keys:
            uvv = k & mask2
            ru = uvv >> s
            rv = uvv & mask
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += k >> s2
                taken += 1
                if taken == need:
                    return

    if m > 96 * n:
        scan(heapq.nsmallest(6 * n, keys))
        if taken < need:
            keys.sort()
            scan(keys)
    else:
        keys.sort()
        scan(keys)
    return total if taken == need else -1


def solve(data):
    """Return the MST total weight for one graph, or -1."""
    if not data:
        return -1
    head = data[:80].split()
    if len(head) < 2:
        return -1
    n = int(head[0])
    m = int(head[1])
    if n <= 0:
        return -1
    if n == 1:
        return 0
    if m < n - 1:
        # Too few edges to connect the graph; no need to parse them.
        return -1

    ints = list(map(int, data.split()))
    avail = (len(ints) - 2) // 3
    if avail < m:
        m = avail
        if m < n - 1:
            return -1
    elif avail > m:
        del ints[2 + 3 * m:]
    return _kruskal_packed(n, m, ints)


def main():
    data = None
    out_path = None
    try:
        names = [x for x in os.listdir("/input") if not x.startswith(".")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        stem = name.rsplit(".", 1)[0] if "." in name else name
        out_path = "/output/" + stem + ".out"
    else:
        data = sys.stdin.buffer.read()

    answer = str(solve(data)) + "\n"
    if out_path is not None:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(answer)
    else:
        sys.stdout.write(answer)


if __name__ == "__main__":
    main()
