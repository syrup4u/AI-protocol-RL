import common, config, torch, torch.nn.functional as Fn
from omegaconf import OmegaConf
from model.base import MLP
from model.environment import Environment
from flat import *
MLP.encode_sequence = lambda self, x: Fn.one_hot(x.long(), num_classes=self.input_size).float().amax(dim=1)
import sys
for proto, RR, s in (("atomic_commit",3,3),("atomic_commit",4,4),("primary_backup",4,3),("primary_backup",3,1)):
    cfg = OmegaConf.structured(config.Config); cfg.protocol = proto; cfg.model.name = "mlp_op"; cfg.model.encode_round_number = False
    rel = common.PROTOCOL_TABLE[proto]; m = common.initialize_model(cfg, 3, 3, f"results/temp/generalization/max_{proto}_{RR}_{s}.pth"); m.eval(); p = model_policy(m, Environment(rel["state"], rel["state_offset"]), rel["state"])
    for c in ((3,3),(4,3),(4,4)):
        seen = set(); q = lambda *x: (seen.add((x[0],)+tuple(int(v>0) for v in x[1:])), p(*x))[1]
        t = check(q, proto, *c, trace=True)
        if c == (3,3): base = set(seen)
        print(proto, f"trained 3N{RR}R seed {s}", c, "ok" if t is None else f"FAIL in round '{t[0]}', outputs->inbox {t[2][-1][2]}", "classes not met at 3N-3R:", sorted(seen-base))
