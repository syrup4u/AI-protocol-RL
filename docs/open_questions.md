# Open Questions / Unfinished Work

## 1. Two-layer generalization (main.tex §Generalization Design, Fig `figure/generalization.png`)
L1: small-N model runs on every size-k subset of nodes (C(N,k) subsets); L2: aggregator (learned, or human pooling
`any`/`majority` in `model/decision_maker.py::PoolingHuman`) merges subset finals into the global decision.
Argument for safety: provenance invariants (if the global result is X, some subset must reach X).
Open: is human pooling "knowledge injection"? Can isolated groups work, or must groups exchange at the last round (TODO.md)?
State of code: `generalize.py evaluate` calls `verifier.evaluate_generalization`, which is commented out in
`verifier/verifier.py`; the live implementation is `process/two_layer.py::evaluate_generalization`. Needs rewiring before use.
`generalize.py train` is a stub.

## 2. Scaling verification / data
Exhaustive enumeration explodes; Z3 helps but the transition table still enumerates all inbox combos
(`|states|^N`). Ideas: canonical multiset inboxes for invariant models, sampling, multi-process eval.

## 3. Convergence root cause
Path ambiguity/divergence (see `docs/rl_findings.md`) is not solved by invariance. Directions: reward shaping,
constraints, algorithms beyond MC-DQN.

## 4. Generalization to more faults
Why ST+MC-DQN generalizes in nodes but breaks at higher fault counts; unseen inbox patterns vs. attention dilution by `Lost`.

## 5. DQN exploration schedule
The epsilon-greedy bug in `model/dqn.py::get_action` is fixed, but the old schedule (1.0→0.2) looks slower than no exploration
on pb 3N-3R (see `docs/rl_findings.md`), so exploration is off by default (`eps_start = eps_end = 0`).
Open: does any schedule help, e.g. exploring per node/per rollout instead of per round, or on AC with more epochs?
