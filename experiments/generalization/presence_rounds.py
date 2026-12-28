from flat import check
from presence_policies import keys
from multiprocessing import Pool
from collections import Counter
def run(a):
    proto, hi = a; c = Counter()
    for lo in range(1 << 12):
        bits = (hi << 12) | lo; T = {k: bits >> i & 1 for i, k in enumerate(keys)}
        pol = lambda k, z, o, l: T[(k, int(z > 0), int(o > 0), int(l > 0))] + (0 if k == 'l' else 2)
        a3, a4 = check(pol, proto, 3, 3), check(pol, proto, 3, 4)
        if not (a3 or a4): continue
        al = all(check(pol, proto, N, R) for N in (4,5,6,7,8,10) for R in range(3, N+1))
        c['3R'] += a3; c['4R'] += a4; c['3R&4R'] += a3 and a4; c['3R->all'] += a3 and al; c['4R->all'] += a4 and al; c['3R&4R->all'] += a3 and a4 and al
    return proto, c
if __name__ == '__main__':
    with Pool(6) as P:
        t = {}
        for p, c in P.imap_unordered(run, [(p, h) for p in ("atomic_commit", "primary_backup") for h in range(64)]): t.setdefault(p, Counter()).update(c)
    print("duplicate-blind policies:", {p: dict(c) for p, c in t.items()})
