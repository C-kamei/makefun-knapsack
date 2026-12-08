import os
from bisect import bisect_right


def lane_ones(lanes, L):
    if lanes * L <= 2048:
        return ((1 << (lanes * L)) - 1) // ((1 << L) - 1)
    ones = 1
    block = 1
    while block < lanes:
        ones |= ones << (block * L)
        block <<= 1
    return ones & ((1 << (lanes * L)) - 1)


def dp_capacity(items, W, total_v):
    # Lane-parallel DP over capacities: lane c of a big integer holds the
    # best value using capacity c. Lanes are L bits wide with the top bit
    # as a guard, so a shift by w lanes plus a broadcast add of v updates
    # every capacity at once, and a SWAR comparison takes the lane-wise max.
    if len(items) > 4 * (W + 1):
        # At most W // w items of weight w can be taken; keep the best.
        by_w = {}
        for w, v in items:
            by_w.setdefault(w, []).append(v)
        items = []
        total_v = 0
        for w, vs in by_w.items():
            vs.sort(reverse=True)
            for v in vs[:W // w]:
                items.append((w, v))
                total_v += v
    L = total_v.bit_length() + 1
    lanes = W + 1
    ones = lane_ones(lanes, L)
    guard = ones << (L - 1)
    full = (1 << (lanes * L)) - 1
    dp = 0
    shifts = []
    filled = 1
    while filled < L:
        step = min(filled, L - filled)
        shifts.append(step)
        filled += step
    masks = {}
    for w, v in items:
        mask = masks.get(w)
        if mask is None:
            mask = masks[w] = full ^ ((1 << (w * L)) - 1)
        cand = ((dp << (w * L)) + v * ones) & mask
        # mask of lanes where dp >= cand
        m = ((dp | guard) - cand) & guard
        for s in shifts:
            m |= m >> s
        dp = (dp & m) | (cand & ~m)
    return (dp >> (W * L)) & ((1 << L) - 1)


def dp_value(items, W, total_v, total_w):
    # Lane-parallel DP over values: lane x holds the least weight reaching
    # value x (capped at an INF above W). Same SWAR idea, lane-wise min.
    if len(items) > 200:
        # A feasible set holds only the smallest weights of each value,
        # and only while their prefix sum fits.
        by_v = {}
        for w, v in items:
            by_v.setdefault(v, []).append(w)
        items = []
        total_v = 0
        for v, ws in by_v.items():
            ws.sort()
            s = 0
            for w in ws:
                s += w
                if s > W:
                    break
                items.append((w, v))
                total_v += v
    max_w = max(w for w, v in items)
    h = (W + 1).bit_length()
    inf = 1 << h
    L = h + 2
    while inf + max_w >= (1 << (L - 1)):
        L += 1
    lanes = total_v + 1
    ones = lane_ones(lanes, L)
    guard = ones << (L - 1)
    full = (1 << (lanes * L)) - 1
    inf_bc = inf * ones
    dp = inf_bc - inf  # lane 0 = 0, the rest INF
    shifts = []
    filled = 1
    while filled < L:
        step = min(filled, L - filled)
        shifts.append(step)
        filled += step
    masks = {}
    for w, v in items:
        pair = masks.get(v)
        if pair is None:
            low = (1 << (v * L)) - 1
            pair = masks[v] = (full ^ low, inf_bc & low)
        cand = (((dp << (v * L)) + w * ones) & pair[0]) | pair[1]
        cand &= full
        # mask of lanes where cand >= dp (keep dp there); else take cand
        m = ((cand | guard) - dp) & guard
        for s in shifts:
            m |= m >> s
        dp = (dp & m) | (cand & ~m)
    lane_mask = (1 << L) - 1
    ans = 0
    x = dp
    for val in range(lanes):
        if (x & lane_mask) <= W:
            ans = val
        x >>= L
    return ans


def mitm(items, W):
    half = len(items) // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(a + w, b + v) for a, b in left if a + w <= W]
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(a + w, b + v) for a, b in right if a + w <= W]
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            rw.append(w)
            rv.append(v)
            best = v
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        tot = v + rv[i]
        if tot > ans:
            ans = tot
    return ans


def solve_case(items, W):
    if not items or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(items)
    # Estimated lane-word work for the two DPs; MITM is Python-level loops,
    # roughly two orders of magnitude dearer per unit.
    cap_cost = n * (W + 1) * (total_v.bit_length() + 1)
    val_cost = n * (total_v + 1) * ((W + 1).bit_length() + 2)
    if n <= 34 and (1 << (n // 2)) * 400 < min(cap_cost, val_cost):
        return mitm(items, W)
    if cap_cost <= val_cost:
        return dp_capacity(items, W, total_v)
    return dp_value(items, W, total_v, total_w)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = list(map(int, f.read().split()))
    out = []
    i = 1
    for _ in range(data[0]):
        n = data[i]
        W = data[i + 1]
        i += 2
        it = iter(data[i:i + 2 * n])
        i += 2 * n
        items = [(w, v) for w, v in zip(it, it) if w <= W and v]
        out.append(str(solve_case(items, W)))
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
