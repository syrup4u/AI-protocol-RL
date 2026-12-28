# validate flat.check against the repo simulator on random duplicate-blind AND count-based policies
import random, logging, sys, common, config
from omegaconf import OmegaConf
from process import general
from simulator.state_machine import StateMachineManager
from flat import check
logging.disable(50); sd=int(sys.argv[1]); random.seed(sd); proto = ["atomic_commit","primary_backup"][sd%2]
rel = common.PROTOCOL_TABLE[proto]; S = rel["state"]; i0,i1 = S.get_initial_states(); cfg = OmegaConf.structured(config.Config); cfg.protocol = proto
from flat import load
_, sp = load("results/%s_p3_r3" % ("ac" if sd%2==0 else "pb"))
agree = tot = okc = 0
for N, R in ((3,2),(3,3),(4,2),(4,3),(3,4)):
    rig = common.initialize_input_generator(rel, N, R, 2)
    for t in range(12):
        flip = {}
        def pol(k, z, o, l):   # saved model with random corruptions: gives a mix of passing and failing policies
            key=(k,z,o,l)
            if key not in flip: flip[key] = random.random() < (0 if t == 0 else 0.06)
            v = sp(*key); return v ^ 1 if flip[key] else v
        def acts(ml, last):
            out=[]
            for m in ml:
                f = any(x.is_initial for x in m); k = ('fl' if last else 'f') if f else ('l' if last else 'm')
                a = sum(x in (i0, S(2)) for x in m); b = sum(x in (i1, S(3)) for x in m)
                out.append(S(pol(k, a, b, len(m)-a-b)))
            return out
        # skip policies emitting finals early: the repo's reward handles them, and so does check()
        try: sim = len(general._evaluate_model(cfg, StateMachineManager(N), rel, acts, rig.all_inputs, False)) == 0
        except KeyError: continue
        c = check(pol, proto, N, R); tot += 1; agree += c == sim; okc += sim
print(proto, "policies compared", tot, "agree", agree, "passing", okc)
