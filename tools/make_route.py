"""Shortest drive through a list of BNG points on the built roads (game/data/roads.json) -> data/test_route.json (for check.py route).
  make_route.py E,N E,N [E,N ...]"""
import heapq, json, math, os, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
OK = {"primary", "secondary", "tertiary", "unclassified", "residential"}
E0, N0 = json.load(open(os.path.join(D, "place.json")))["origin"]
G = {}
for w in json.load(open(os.path.join(D, "..", "game", "data", "roads.json"))):
    if w["t"] in OK:
        P = [(round(E0 + p[0], 1), round(N0 - p[1], 1)) for p in w["pts"]]
        for a, b in zip(P[:-1], P[1:]):
            d = math.dist(a, b); G.setdefault(a, []).append((b, d)); G.setdefault(b, []).append((a, d))
out = []
pts = [min(G, key=lambda g: math.dist(g, tuple(map(float, s.split(","))))) for s in sys.argv[1:]]
for s, t in zip(pts[:-1], pts[1:]):
    Q, best, prev = [(0, s)], {s: 0}, {}
    while Q:
        d, u = heapq.heappop(Q)
        if u == t: break
        for v, w in G[u]:
            if d + w < best.get(v, 1e18): best[v] = d + w; prev[v] = u; heapq.heappush(Q, (d + w, v))
    leg = [t]
    while leg[-1] != s: leg.append(prev[leg[-1]])
    out += leg[::-1][1 if out else 0:]
json.dump({"route": out}, open(os.path.join(D, "test_route.json"), "w"))
print(len(out), "points", round(sum(math.dist(a, b) for a, b in zip(out[:-1], out[1:]))), "m")
