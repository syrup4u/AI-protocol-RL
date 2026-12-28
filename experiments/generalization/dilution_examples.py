from flat import *
import sys
proto, p = load(sys.argv[1]); nm = ["final0", "final1", "DN0", "DN1"]
for n in range(2, 9): print(proto, f"last round: {n} DN1 + 1 DN0 -> {nm[p('l',1,n,0)]};  {n+1} DN1 only -> {nm[p('l',0,n+1,0)]}")
pol = lambda pad: (lambda k, z, o, l: p(k, *shr((z, o, l), pad)))
def shr(c, pad):
    t = [int(x > 0) for x in c]; idx = [i for i in (0, 1, 2) if t[i] and i != 2]; i = idx[0] if pad == 0 else idx[-1]
    if pad == 2 and t[2]: i = 2 if 3 - sum(t) < 2 or True else i
    t[i] += 3 - sum(t); return t
for pad in (0, 1, 2): print(proto, "shrink, padding choice", pad, sum(check(pol(pad), proto, N, R) for N in range(3, 13) for R in range(3, N+1)), "/", sum(1 for N in range(3, 13) for R in range(3, N+1)), "cells up to 12N")
print(proto, "saved model R=2 cells N=3..10:", [check(p, proto, N, 2) for N in range(3, 11)], "shrunk:", [check(pol(0), proto, N, 2) for N in range(3, 11)])
