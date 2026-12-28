from fractions import Fraction as Fr
def lv(TH): return lambda c, N: sum(c*t.denominator > t.numerator*N for t in TH) + (c == N)
for name, TH in (("none/some/all", [Fr(0)]), ("+1/2", [Fr(0), Fr(1,2)]), ("+1/3,1/2,2/3", [Fr(0), Fr(1,3), Fr(1,2), Fr(2,3)])):
    f = lv(TH); P = lambda N: {(f(z,N), f(o,N), f(N-z-o,N)) for z in range(N+1) for o in range(N+1-z) if z+o}
    allp = set().union(*(P(N) for N in range(3, 101))); seen = set(); out = []
    for N in range(3, 30):
        seen |= P(N); out.append(f"{N}:{len(allp-seen)}")
        if not allp-seen: break
    print(f"{name}: {len(allp)} classes up to N=100; unseen after training on 3..N ->", " ".join(out))
