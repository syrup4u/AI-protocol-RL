# Open Questions / Unfinished Work

## 1. Generalization to more nodes (closed, not solved)
Decisions depend on how many copies of a value arrive, so rare values (and the round flag) fade as N grows.
Proposed fix: duplicate-blind input for AC/PB, counts as levels relative to N for quorum rules. Two-layer groups (main.tex §Generalization Design) are rejected. See `docs/generalization.md`.

## 2. Scaling verification / data
Exhaustive enumeration explodes; Z3 helps but the transition table still enumerates all inbox combos
(`|states|^N`). Ideas: canonical multiset inboxes for invariant models, sampling, multi-process eval.

## 3. Convergence root cause
Path ambiguity/divergence (see `docs/rl_findings.md`) is not solved by invariance. Directions: reward shaping,
constraints, algorithms beyond MC-DQN.

## 4. Generalization to more faults
Mostly the same cause as §1: with duplicates removed, the saved models pass every tested fault count up to 10 nodes.

## 5. DQN exploration schedule
The epsilon-greedy bug in `model/dqn.py::get_action` is fixed, but the old schedule (1.0→0.2) looks slower than no exploration
on pb 3N-3R (see `docs/rl_findings.md`), so exploration is off by default (`eps_start = eps_end = 0`).
Open: does any schedule help, e.g. exploring per node/per rollout instead of per round, or on AC with more epochs?
