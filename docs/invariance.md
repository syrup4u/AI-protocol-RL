# Invariance

Idea: a node's decision depends on the *multiset* of received states, not on who sent them
(holds for broadcast/vote-style crash-fault protocols; breaks for weighted votes, Byzantine identity, history-based logic).

## Two places it is used
1. **Model architecture** (permutation-invariant policy):
   - `mlp_op`: one-hot each token, mean-pool over the set (Deep Sets). `model/base.py::MLP.encode_sequence`.
   - `set_transformer`: token embedding → ISAB/SAB encoder (no positional enc) → PMA learned query. `model/base.py::SetTransformer`.
   - `mlp`: raw sequence → NOT invariant (baseline).
   - `PolicyConstraint.force_same_action`: nodes whose sorted inbox is identical get the same action in a rollout.
2. **Dataset reduction** (`simulator/generator.py::generate_filtered_inputs(level)`, config `train.invariance_level`, CLI `--invariance`):
   - L1: dedupe initial-state assignments up to node permutation.
   - L2: + dedupe crash patterns (crash nodes with same initial state / round / combo).
   - L3: + dedupe message-delivery patterns (receivers with same initial state and no earlier crash). Uses `lib/matrix.py::canonicalize_array`. Only exact when equal inputs ⇒ equal transitions. TODO in code: L3 can cover more.

Claim (main.tex Table 2): for permutation-invariant models, pass on reduced set ⇒ pass on full set.

## Dataset sizes (main.tex Table 1, full → L3)
sm 5N-1R 46,112→608; sm 6N-1R 1,171,520→3,118; ac 3N-3R 2,024→330; ac 4N-3R 29,200→1,481; ac 5N-3R 376,352→6,796; ac 6N-3R 4,460,608→31,868.
Reproduce: `python benchmark.py 3`.

## Convergence evidence
`results/benchmark/{merged,sm,ac}_{success_rate,convergence_comparison}.png`, logs in `results/old_logs_models/logs/benchmark/`.
Observation: MLP-op sometimes converges in fewer epochs than ST and trains faster; attention is not key to convergence,
but ST+DQN was the only combo that generalized to more nodes.
