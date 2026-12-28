# For duplicate-blind policies correct at 3N-3R & 3N-4R: does any larger N reach an input class never reached at 3N?
from flat import check
from presence_policies import keys
from multiprocessing import Pool
from collections import Counter
def run(a):
    proto, hi = a; c = Counter(); cl = Counter()
    for lo in range(1 << 12):
        bits = (hi << 12) | lo; T = {k: bits >> i & 1 for i, k in enumerate(keys)}; seen = set()
        def pol(k, z, o, l):
            q = (k, int(z > 0), int(o > 0), int(l > 0)); seen.add(q); return T[q] + (0 if k == 'l' else 2)
        a3 = check(pol, proto, 3, 3)
        if not a3: continue
        s3 = set(seen); seen.clear(); a4 = check(pol, proto, 3, 4); s4 = set(seen); seen.clear()
        [check(pol, proto, N, 3) for N in range(4, 11)]; big3 = set(seen)
        c['correct 3R'] += 1; c['3R: new class at N>3 (R=3)'] += bool(big3 - s3)
        if not a4: continue
        [check(pol, proto, N, R) for N in range(4, 11) for R in range(3, N+1)]; big = set(seen); new = big - s3 - s4
        c['correct 3R&4R'] += 1; c['3R&4R: new class at N>3'] += bool(new); cl.update(new)
        seen.clear(); ok4 = [check(pol, proto, 4, R) for R in (3, 4)]; c['3R&4R + 4N: still new at N>4'] += bool(big - s3 - s4 - set(seen))
    return proto, c, cl
if __name__ == '__main__':
    with Pool(30) as P:
        t = {}; u = {}
        for p, c, cl in P.imap_unordered(run, [(p, h) for p in ("atomic_commit", "primary_backup") for h in range(64)]): t.setdefault(p, Counter()).update(c); u.setdefault(p, Counter()).update(cl)
    for p in t: print(p, dict(t[p]), "new classes (round,has0,has1,hasLost):", dict(u[p]))
