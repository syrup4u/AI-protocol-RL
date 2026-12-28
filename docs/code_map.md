# Code Map

~3.9k LoC Python. Entry points at repo root; everything runs from the repo root (flat imports like `import config`).

| Path | Role |
|---|---|
| `main.py` | CLI: `init` / `train` / `evaluate` (workdir holds `config.yaml`, `model.pth`, `training.log`, `evaluation.log`). |
| `config.py` | Structured OmegaConf config (dataclasses); `default_config.yaml` is generated from it. |
| `common.py` | `PROTOCOL_TABLE`, `initialize_input_generator`, `initialize_model` (model input/output sizes). |
| `process/general.py` | Core loop: `train`, `_train_one_case` (rollout), `_evaluate_model` (exhaustive check), `evaluate`. |
| `process/two_layer.py`, `generalize.py`, `model/decision_maker.py`, `simulator/subset.py` | Experimental 2-layer generalization (L1 per-subset model + L2 aggregator). |
| `experiments/generalization/` | Standalone scripts behind `docs/generalization.md`; not used by the framework. |
| `process/model_test.py` | Helper to query a trained policy on hand-written inputs. |
| `simulator/generator.py` | Enumerates inputs: initial states × crash patterns × message-delivery patterns; invariance filters (`generate_filtered_inputs`). |
| `simulator/state_machine.py` | `StateMachine` = history recorder (no logic); `StateMachineManager.apply_mask` builds a node's inbox. |
| `model/environment.py` | Inbox list → tensor `(N_alive, N+1)` = `[round_token, msg_1..msg_N]`; action idx → State. |
| `model/base.py` | `MLP` (+ `encode_sequence` one-hot mean-pool for mlp_op), `SetTransformer` (ISAB/SAB enc + PMA dec, token embedding), `PolicyConstraint.force_same_action`. |
| `model/dqn.py` | DQN with replay buffer; **target = final reward only** (degraded DQN / MC). Builders `build_{mlp,mlp_op,set_transformer}_model`. |
| `model/a2c.py` | A2C / PPO-clip actor-critic with GAE. |
| `verifier/verifier.py` | Reward ≥ 0 check. |
| `verifier/z3_verifier.py` | Symbolic verifier: enumerates the policy's transition table over all inbox combos, Z3 searches for a counterexample run. Much faster than exhaustive for large N/R. |
| `groundtruth/` | Human protocols (used with `-gt`). |
| `benchmark.py` | Repeated-training benchmarks (options 1–4, see `ENV.md`); `lib/draw.py` plots. |
| `lib/set_transformer` | git submodule (juho-lee/set_transformer) — `from lib.set_transformer.modules import ISAB, PMA, SAB`. |
| `tests/` | pytest: generator + policy constraint + DQN exploration. |
| `results/` | Saved runs: `ac_p3_r3`, `pb_p3_r3` (final.tex models), `benchmark/` plots, `old_logs_models/` (main.tex-era). Naming in `results/README.md`. |

## Training loop (process/general.py::train)
```
inputs = all (invariance-filtered) patterns; failed = inputs
for epoch in 1..epochs:
  for sample_size times: pattern = sample(all w.p. sample_ratio, else failed)   # resampling of failures
     repeat episode_repetition rollouts: for each round, mask inbox per crash/msg pattern,
        all live nodes act with the same shared policy; reward = Protocol.get_reward(final global state)
     algo.train_model(...)
  failed = evaluate(failed); if empty -> evaluate(all); if empty -> success
save model.pth
```
Every node shares one policy; inbox is the full N-vector with `Lost` for missing messages (own state included).

## Gotchas
- Model sizes depend on the protocol's state count and `rounds` (round embedding); loading a checkpoint needs a matching config. With `encode_round_number: true` the model cannot be evaluated on more rounds than trained (embedding size) — the saved generalization models use `false`.
- `model.pth` in workdir is auto-loaded by `train` (continues training, with epsilon at `eps_end`: the decay is not resumed). Delete it to start fresh.
- `model/dqn.py::get_action`: until 2026-12 the epsilon-random action was overwritten by argmax (missing `else`, since `d0379a6`), so exploration was off. All DQN results in the reports (both bootstrapped DQN 0/10 and MC-DQN 10/10) were produced that way; the defaults are now `eps_start = eps_end = 0`, which keeps that behavior (the saved `results/*/config.yaml` still say 1.0→0.2, so set both to 0 when retraining from those). Without epsilon, exploration came only from Q-init ≈ 0 vs. bad reward -4 plus resampling of failed inputs, and the 20 `episode_repetition` rollouts per input were identical. Effect of the fix: `docs/rl_findings.md`.
- Exhaustive eval (no `--z3`) explodes beyond ~5N-5R unless `--invariance 3`.
