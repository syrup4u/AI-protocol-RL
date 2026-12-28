# All policies that see only WHICH values are present (not how many): correct at 3N-3R => correct at larger N?
from flat import check
from multiprocessing import Pool
from collections import Counter
import itertools
keys = [(k, z, o, l) for k in 'fml' for z, o in ((1,0),(0,1),(1,1)) for l in (0,1)]
def run(a):
    proto, hi = a; out = Counter(); fails = Counter()
    for lo in range(1 << 12):
        bits = (hi << 12) | lo; T = {k: bits >> i & 1 for i, k in enumerate(keys)}
        pol = lambda k, z, o, l: T[(k, int(z > 0), int(o > 0), int(l > 0))] + (0 if k == 'l' else 2)
        if check(pol, proto, 3, 3):
            out['ok3N3R'] += 1
            good4 = check(pol, proto, 4, 3) and check(pol, proto, 4, 4); out['ok4N(3R,4R)'] += good4
            r = {N: all(check(pol, proto, N, R) for R in range(3, N+1)) for N in (5, 6, 7, 10)}
            for N in r: out[f'ok{N}N,all R'] += r[N]
            out['3R only, all N<=10'] += all(check(pol, proto, N, 3) for N in (4,5,6,7,8,9,10))
            out['ok4N but fail later'] += good4 and not all(r.values())
    return proto, out
if __name__ == '__main__':
    with Pool(30) as P:
        tot = {}
        for proto, o in P.imap_unordered(run, [(p, h) for p in ("atomic_commit", "primary_backup") for h in range(64)]): tot.setdefault(proto, Counter()).update(o)
    for p in tot: print(p, dict(tot[p]))
