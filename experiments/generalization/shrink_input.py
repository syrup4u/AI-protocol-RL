from flat import *
import sys
proto, p = load(sys.argv[1]); print("=====", proto)
cells = [(N, R) for N in range(3, 11) for R in range(3, N+1)]
def summ(name, pol):
    r = {c: check(pol, proto, *c) for c in cells}
    print(f"{name:34} 3N3R={'ok' if r[(3,3)] else 'FAIL'}  passes {sum(r.values())}/{len(cells)} cells (N=3..10, R=3..N, F=R-1)", "fails:", [f"{n}N{q}R" for (n, q) in cells if not r[(n, q)]][:8])
summ("saved model", p)
for c in (1, 2, 3): summ(f"same weights, copies capped at {c}", lambda k, z, o, l, c=c: p(k, min(z,c), min(o,c), min(l,c)))
# reduce a big inbox to a 3-token inbox with the same set of values (what the model was trained on)
def small(k, z, o, l):
    v = [z > 0, o > 0, l > 0]; t = [int(x) for x in v]
    i = 0 if v[0] else 1
    t[i] += 3 - sum(t); return p(k, *t)
summ("same weights, shrunk to 3 tokens", small)
bad = [(k, z, o, N-z-o) for k in 'fml' for N in range(3, 11) for z in range(N+1) for o in range(N+1-z) if z+o > 0 and (p(k, z, o, N-z-o) < 2) != (k == 'l')]
from collections import Counter
print("inboxes where the model answers for the wrong round type, by N:", dict(sorted(Counter(sum(b[1:]) for b in bad).items())), "e.g.", bad[:5])
rl = Counter(); 
for (N, R) in cells:
    t = check(p, proto, N, R, trace=True)
    if t: rl["wrong round type" if any((v < 2) != (t[0] == 'l') for v in t[2][-1][2]) else "wrong/conflicting value"] += 1
print("first failure found per failing cell:", dict(rl))
