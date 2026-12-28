# Exact checker for the ONE-LAYER protocol with a permutation-invariant policy. Global state = (#alive zeros, #alive ones, forced).
# pol(kind, n0, n1, nl) -> 0..3 ; kind: 'fl' only round, 'f' first, 'm' middle, 'l' last. Outputs 0/1 final, 2/3 DoNothing.
import functools
def check(pol, proto, N, R, F=None, trace=False):
    F = min(R-1, N-1) if F is None else F; ac = proto == "atomic_commit"
    cur = {(N-k, k, ((1 if k == N else 0) if ac else (0 if k == 0 else 1 if k == N else 2))): None for k in range(N+1)}; hist = [cur]
    for r in range(R):
        last = r == R-1; kind = 'fl' if R == 1 else 'f' if r == 0 else 'l' if last else 'm'; nx = {}
        for s in cur:
            z, o, fc = s; left = F-(N-z-o)
            for a in range(min(z, left)+1):
                for b in range(min(o, left-a)+1):
                    if z+o-a-b == 0: continue
                    f2 = 2 if ac and fc == 1 and a+b else fc; outs = {}
                    for d0 in range(a+1):
                        for d1 in range(b+1):
                            x = (z-a+d0, o-b+d1); x = (*x, N-sum(x)); outs.setdefault(pol(kind, *x), x)
                    bad = any((v < 2) != last for v in outs) or (last and (len(outs) > 1 or (f2 < 2 and f2 not in outs)))
                    if bad: 
                        if not trace: return False
                        path = [(s, (a, b), outs)]; q = s
                        for h in reversed(hist): 
                            if h[q] is None: break
                            path.append(h[q]); q = h[q][0]
                        return (kind, f2, path[::-1])
                    if not last:
                        A = z+o-a-b; vs = {v-2 for v in outs}
                        for t in ([(A, 0, f2)] if vs == {0} else [(0, A, f2)] if vs == {1} else [(A-i, i, f2) for i in range(A+1)]): nx.setdefault(t, (s, (a, b), outs))
        cur = nx; hist.append(cur)
    return None if trace else True
def model_policy(model, env, S):
    import torch
    i0, i1 = S.get_initial_states(); d0, d1, L = S(2), S(3), S.get_lost_state()
    def msgs(kind, n0, n1, nl): a, b = (i0, i1) if kind[0] == 'f' else (d0, d1); return [a]*n0+[b]*n1+[L]*nl
    @functools.lru_cache(None)
    def q(kind, n0, n1, nl):
        with torch.inference_mode():
            t = env.get_state_all([msgs(kind, n0, n1, nl)], int(kind in ('l', 'fl'))); return tuple(model.q_net(model.input_encoder(t))[0].tolist())
    p = lambda *x: max(range(4), key=lambda i: q(*x)[i]); p.q = q; return p
def load(d):
    import os, common, config
    from model.environment import Environment
    cfg = config.load_config(os.path.join(d, "config.yaml")); rel = common.PROTOCOL_TABLE[cfg.protocol]
    m = common.initialize_model(cfg, 3, 3, os.path.join(d, "model.pth")); m.eval()
    return cfg.protocol, model_policy(m, Environment(rel["state"], rel["state_offset"]), rel["state"])
