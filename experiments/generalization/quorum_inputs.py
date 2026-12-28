# One-round threshold rules on (yes, N): PASS iff yes > theta*N. Learned from small N by MC-style Q regression; checked exactly up to N=100.
import torch, sys, random
from fractions import Fraction as Fr
from concurrent.futures import ProcessPoolExecutor
TH = [Fr(0), Fr(1,3), Fr(1,2), Fr(2,3)]
def level(c, N): return sum(c > t*N for t in TH) + (c == N)          # 0..5
def feats(kind, y, N):
    n = N-y
    if kind == "mean": return [y/N, n/N]
    if kind == "presence": return [float(y > 0), float(n > 0)]
    v = [0.]*12; v[level(y, N)] = 1; v[6+level(n, N)] = 1; return v
def cases(Ns, th):  # majority: exact tie on even N is unconstrained (as in simple_majority reward); 2/3 rule has no free case
    return [(y, N, int(y > th*N)) for N in Ns for y in range(N+1) if not (th == Fr(1,2) and 2*y == N)]
def run(a):
    kind, th, Ns, seed = a; torch.set_num_threads(1); torch.manual_seed(seed)
    C = cases(Ns, th); X = torch.tensor([feats(kind, y, N) for y, N, _ in C]); L = torch.tensor([c[2] for c in C])
    Q = torch.full((len(C), 2), -1.); Q[torch.arange(len(C)), L] = 1.
    m = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 64), torch.nn.ReLU(), torch.nn.Linear(64, 32), torch.nn.ReLU(), torch.nn.Linear(32, 2)); o = torch.optim.Adam(m.parameters(), 1e-3)
    ok = False
    for i in range(4000):
        q = m(X); 
        if i % 50 == 0 and i >= 300 and bool((q.argmax(1) == L).all()): ok = True; break
        l = torch.nn.functional.smooth_l1_loss(q, Q); o.zero_grad(); l.backward(); o.step()
    if not ok: return a, None
    first = None
    for N in range(3, 101):
        D = cases([N], th)
        with torch.no_grad(): p = m(torch.tensor([feats(kind, y, N) for y, N, _ in D])).argmax(1)
        if bool((p != torch.tensor([d[2] for d in D])).any()): first = N; break
    return a, first or 101
def simplest(lo, hi):      # simplest fraction t with lo <= t < hi
    d = 1
    while True:
        k = -(-lo.numerator*d // lo.denominator)
        if Fr(k, d) < hi: return Fr(k, d)
        d += 1
if __name__ == "__main__":
    jobs = [(k, th, Ns, s) for k in ("presence", "mean", "level") for th in (Fr(1,2), Fr(2,3)) for Ns in ((3,), (3,4), (3,4,5), (3,4,5,6,7)) for s in range(10)]
    res = {}
    with ProcessPoolExecutor(20) as P:
        for a, f in P.map(run, jobs, chunksize=2): res.setdefault(a[:3], []).append(f)
    for (k, th, Ns), v in res.items():
        t = [x for x in v if x is not None]; print(f"{k:9} rule >{th} train N={Ns}: trained {len(t)}/10, correct up to N=100: {sum(x == 101 for x in t)}/10, first failing N: {sorted(x for x in t if x < 101)}")
    print("--- level pairs (yes,no): which are needed up to N=100 but not seen in training?")
    allp = {(level(y, N), level(N-y, N)) for N in range(3, 101) for y in range(N+1)}
    for Ns in ((3,), (3,4), (3,4,5), (3,4,5,6,7)): print(Ns, len(allp), "unseen:", sorted(allp - {(level(y, N), level(N-y, N)) for N in Ns for y in range(N+1)}))
    print("--- simplest fraction consistent with training data")
    for th in (Fr(0), Fr(1,3), Fr(1,2), Fr(2,3)):
        for Ns in ((3,), (3,4), (3,4,5), (3,4,5,6,7)):
            C = cases(Ns, th); lo = max(Fr(y, N) for y, N, l in C if not l); hi = min(Fr(y, N) for y, N, l in C if l); print("true", th, "train", Ns, f"interval [{lo}, {hi}) -> {simplest(lo, hi)}")
