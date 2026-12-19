# RL Findings

## Setup (final.tex)
500-epoch limit, 10 runs per case, Set Transformer + invariance L3, Z3 for verification.
Config of the final models: `results/{ac,pb}_p3_r3/config.yaml` (dqn, set_transformer, `encode_round_number: false`).

## Results
| Algo | AC | Consensus (pb) |
|---|---|---|
| A2C / PPO | 0/10 on 3N-1F | 0/10 on 3N-1F |
| DQN (bootstrapped TD) | 0/10 | 0/10 |
| Degraded DQN (MC) | 10/10 on 3N-2F, 4N-3F; gen ✓5N-3F ✗5N-4F | 10/10; gen ✓7N-5F ✗7N-6F |
Early report (main.tex): ST+DQN generalized for sm 3-1→4-1,5-1 and ac 3-2→4-2,5-2,6-2; MLP, MLP-op, ST+PPO did not.

## Why RL fails (final.tex Fig `fig/two_cases.pdf`)
1. **Skew**: most inputs lead to final state A; model hits ~99% but never 100%. Fix: resample failed cases (`sample_ratio`).
2. **Oscillation**: two initial states share an intermediate state but need different finals → contradictory updates
   to the same Q entry; bootstrapped A2C/DQN never converge. MC target (final reward only) works.
- Loss keeps oscillating even in successful runs (`fig/training_loss*.pdf`): fixes are statistical, not logical.
- Generalization failure: some intermediate inboxes never occur at small N (e.g. `[110]` impossible with 3 nodes and no crash);
  `Lost` tokens dominate attention when many nodes crash at large N.

## Limitations noted
Verification cost scales badly even with invariance; learned policies are hard to explain; generalization is limited.

## Future directions (from reports + TODO.md)
- Smarter dataset/eval: input generator instead of materializing (7N-3R = 49.7M patterns, 10G+ RAM), multi-process eval,
  extended validation on larger N, importance sampling of failed cases.
- Reward redesign / constraints; Bayesian optimizer baseline; Z3 decision maker.
- Different assumptions: fix #crashed nodes instead of #rounds; allow early decisions.
- Combine RL + LLM (self-repair loop with Z3 counterexamples); formal proofs for generated protocols.
