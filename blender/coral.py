"""One red coral painted flat on an ocean blue panel, for the windows of the water gear."""
import math, random


def tree(x, y, high, seed=1, wide=1.):
    """Branches [(points, start width, end width)] of a coral growing up from (x, y); y points down."""
    r, out = random.Random(seed), []

    def grow(p, a, length, w, depth):
        P, bend = [p], r.uniform(-.10, .10)
        for _ in range(6):
            a += bend + r.uniform(-.09, .09)
            p = (p[0] + math.sin(a)*length/6*wide, p[1] - math.cos(a)*length/6)
            P.append(p)
        end = w*(.62 if depth else .5)
        out.append((P, w, end))
        if depth:
            for s in (-1, 1): grow(P[-1], a*.75 + s*r.uniform(.38, .62), length*r.uniform(.60, .78), end, depth - 1)
            if depth > 1:
                for s, k in ((-1, 3), (1, 4)): grow(P[k], a + s*r.uniform(.75, 1.0), length*r.uniform(.42, .55), end*.8, depth - 2)
    grow((x, y), 0, high*.36, high*.115, 3)
    return out


def balanced(x, y, high, wide, half, first):
    """The fullest upright tree within half a width of the middle, from 80 random ones."""
    best = None
    for seed in range(first*100, first*100 + 80):
        B = tree(x, y, high, seed, wide)
        X, Y = ([q[i] - o for P, *_ in B for q in P] for i, o in ((0, x), (1, y)))
        left, right, tall = -min(X), max(X), -min(Y)
        k = min(half/max(left, right), high/tall)          # fit the window
        score = abs(left - right)/half + abs(sum(X)/len(X))/half*2 + abs(k*tall - high)/high + abs(k*max(left, right) - half)/half
        if best is None or score < best[0]: best = (score, k, B)
    _, k, B = best
    return [([(x + (a - x)*k, y + (b - y)*k) for a, b in P], w0*k, w1*k) for P, w0, w1 in B]


def coral(dot, x, y, high, half, seed=1, wide=1.):
    """high and half the width: the room it has. dot(x, y, radius, colour) paints a disc."""
    B = balanced(x, y, high, wide, half, seed)
    def layer(col, k, add=0, dx=0, dy=0):
        for P, w0, w1 in B:
            n = 60
            for i in range(n + 1):
                t = i/n; f = t*(len(P) - 1); j = min(int(f), len(P) - 2); f -= j; w = w0 + (w1 - w0)*t
                dot(P[j][0]*(1 - f) + P[j+1][0]*f + dx*w, P[j][1]*(1 - f) + P[j+1][1]*f + dy*w, w*.5*k + add, col)
    e = high*.009
    layer("#0a2347", 1, e); layer("#c4202f", 1); layer("#ff4438", .76, 0, -.10, -.06); layer("#ff8f6b", .30, 0, -.22, -.12)
    r = random.Random(seed)
    for P, w0, w1 in B:
        for q in P[1::2]: dot(q[0] + r.uniform(-.1, .2)*w0, q[1], w1*.13, "#ffe3cf")
