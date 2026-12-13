#!/usr/bin/env python3
"""MST Blitz: exact minimum spanning tree weight, fast.

Kruskal over edges packed into single ints (w<<42|u<<21|v) when
weights fit, so sorting is a fast int sort; tuple fallback for
huge weights (w up to 2^62). Path-halving union-find, early exit.
"""
import os
import sys


def solve(data: bytes) -> bytes:
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    n, m = nums[0], nums[1]
    if n <= 1:
        return b"0\n"
    body = nums[2:2 + 3 * m]
    packable = n < (1 << 21) and all(
        -(1 << 40) <= body[i + 2] < (1 << 40)
        for i in range(0, len(body) - 2, 3))
    edges = []
    append = edges.append
    if packable:
        for i in range(0, len(body) - 2, 3):
            u, v, w = body[i], body[i + 1], body[i + 2]
            if u != v:
                append(((w + (1 << 40)) << 42) | (u << 21) | v)
    else:
        for i in range(0, len(body) - 2, 3):
            u, v, w = body[i], body[i + 1], body[i + 2]
            if u != v:
                append((w, u, v))
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = taken = 0
    need = n - 1
    mask = (1 << 21) - 1
    for e in edges:
        if packable:
            u, v = (e >> 21) & mask, e & mask
            w = (e >> 42) - (1 << 40)
        else:
            w, u, v = e
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru == rv:
            continue
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        total += w
        taken += 1
        if taken == need:
            break
    return (str(total) if taken == need else "-1").encode() + b"\n"


def main() -> None:
    inp = None
    if os.path.isdir("/input"):
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                inp = name
                break
    if inp:
        data = open(os.path.join("/input", inp), "rb").read()
        os.makedirs("/output", exist_ok=True)
        open(os.path.join("/output", inp[:-3] + ".out"), "wb").write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
