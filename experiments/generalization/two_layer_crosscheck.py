# Independent cross-check: repo generator + repo SubsetManager + repo ground truth, exchange in last round.
import sys, time, logging
from collections import Counter
import common
from simulator.generator import get_sender_idx_from_input
from simulator.subset import SubsetManager
logging.disable(logging.CRITICAL)
proto, N, R, lvl, Fmax, cap = sys.argv[1], *map(int, sys.argv[2:7])
rel = common.PROTOCOL_TABLE[proto]; S = rel["state"]; gt = rel["groundtruth_class"]; lost = S.get_lost_state()
t0 = time.time()
rig = common.initialize_input_generator(rel, N, R, lvl); tg = time.time() - t0
par, lab = {}, {}
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
ini0, ini1 = S.get_initial_states(); sm = SubsetManager(N, 3); done = used = 0; anyfail = 0
for p in rig.all_inputs:
    if time.time() - t0 > cap: break
    done += 1
    nc = sum(map(len, p.crash_pattern))
    if nc > Fmax: continue
    used += 1
    sm.init_states(p.initial_states)
    for r in range(R - 1):
        mb = get_sender_idx_from_input(p, r, True)
        sm.apply_states(gt.get_actions(sm.get_msgs_with_mask(mb), int(r == R - 2)))
    mb = get_sender_idx_from_input(p, R - 1, True)
    n1 = sum(s is ini1 for s in p.initial_states)
    forced = (0 if n1 < N else (1 if nc == 0 else None)) if proto == "atomic_commit" else (0 if n1 == 0 else 1 if n1 == N else None)
    keys = set()
    for box in mb:
        if not box: continue
        keys.add(tuple(sorted(sub.subset_states[i].value if j in box else lost.value for sub in sm.all_subsets for i, j in enumerate(sub.subset_ids))))
    dec = 0 if proto == "atomic_commit" else 1       # human rule: any Abort / any One
    ds = {dec if dec in k else 1 - dec for k in keys}
    anyfail += len(ds) > 1 or (forced is not None and ds != {forced})
    ks = list(keys)
    for k in ks: par.setdefault(k, k); lab.setdefault(k, set())
    for k in ks[1:]:
        a, b = find(ks[0]), find(k)
        if a != b: par[a] = b; lab[b] |= lab[a]
    if forced is not None: lab[find(ks[0])].add(forced)
bad = sum(1 for k in par if find(k) == k and len(lab[k]) == 2)
print(f"{proto} {N}N-{R}R lvl{lvl} F<={Fmax}: patterns={len(rig.all_inputs)} checked={done} used={used} L2inputs={len(par)} human-rule fails={anyfail} contradictions={bad} complete={done==len(rig.all_inputs)} gen={tg:.0f}s total={time.time()-t0:.0f}s")
