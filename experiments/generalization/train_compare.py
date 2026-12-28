# Train one model with the repo code on 3 nodes, then check it exactly at larger N.
# args: model(mean|max|st) protocol seed epochs rounds time_cap_seconds
import sys, time, random, torch, logging, common, config, os
from omegaconf import OmegaConf
import torch.nn.functional as Fn
from model.base import MLP
from process import general
from model.environment import Environment
from flat import check, model_policy
kind, proto, seed, ep, RR, cap = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); logging.disable(50); torch.set_num_threads(1)
random.seed(seed); torch.manual_seed(seed); torch.cuda.is_available()
if kind == "max": MLP.encode_sequence = lambda self, x: Fn.one_hot(x.long(), num_classes=self.input_size).float().amax(dim=1)
cfg = OmegaConf.structured(config.Config); cfg.protocol = proto; cfg.model.name = "set_transformer" if kind == "st" else "mlp_op"; cfg.model.encode_round_number = False; cfg.train.epochs = ep
import model.dqn as dqn
# Without exploration the repeated rollouts of one input are identical, so run one and copy it 20 times (much faster).
cfg.algorithm.dqn.eps_start = cfg.algorithm.dqn.eps_end = 0.0
cfg.train.episode_repetition = 1; _tm = dqn.train_model; T0 = time.time()
class Stop(Exception): pass
def tm(c, m, trajectories, rewards, others):
    if time.time()-T0 > cap: raise Stop
    tj = {k: v*20 for k, v in trajectories.items() if k != "one_episode"}; _tm(c, m, tj, rewards*20, {"episodes": 20})
    trajectories.clear()
dqn.train_model = tm
OUT = "results/temp/generalization"; os.makedirs(OUT, exist_ok=True); path = f"{OUT}/{kind}_{proto}_{RR}_{seed}.pth"
if os.path.exists(path): sys.exit(f"{path} already exists; move it away first (training would resume from it)")
t = time.time()
try: ok, e = general.train(cfg, RR, 3, {"model_path": path})
except Stop: print("RES", kind, proto, f"3N{RR}R", seed, "TIMEOUT", flush=True); sys.exit()
t = time.time()-t
rel = common.PROTOCOL_TABLE[proto]; m = common.initialize_model(cfg, 3, 3, path); m.eval(); p = model_policy(m, Environment(rel["state"], rel["state_offset"]), rel["state"])
res = {f"{N}N{R}R": check(p, proto, N, R) for N in range(3, 11) for R in range(3, N+1)}
print("RES", kind, proto, f"3N{RR}R", seed, "trained", ok, "epochs", e, f"{t:.0f}s", "checker3N", res["3N3R"], "F2:", "".join("Y" if res[f"{N}N3R"] else "-" for N in range(4, 11)), "allR:", "".join("Y" if all(res[f"{N}N{R}R"] for R in range(3, N+1)) else "-" for N in range(4, 11)), flush=True)
