from flat import *
import sys
proto, p = load(sys.argv[1]); print("=====", proto)
for N in range(3, 9): print(f"{N}N:", " ".join(f"{R}R/{min(R-1,N-1)}F={'ok' if check(p, proto, N, R) else 'FAIL'}" for R in range(2, min(N,7)+2)))
for c in [(N, R) for N in range(3, 9) for R in range(3, 9)]:
    t = check(p, proto, *c, trace=True)
    if t:
        print("first failure (N,R)", c, "round kind", t[0], "required", t[1])
        for st in t[2]: print("   alive(0s,1s,forced)", st[0], "crash", st[1], "outputs->inbox(n0,n1,lost)", st[2])
        break
nm = {'f': 'first', 'm': 'mid', 'l': 'last'}
for k in 'fml':
    for lost in (0, 1, 2):
        for rare in (0, 1):
            seq = [(p(k, *( (n, 1) if rare else (1, n) ), lost)) for n in range(1, 61)]
            print(f"{nm[k]:5} lost={lost} one '{rare}' among n '{1-rare}': n=1..60 ->", "".join(map(str, seq)))
