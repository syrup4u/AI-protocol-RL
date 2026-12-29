# Project Overview

Goal: study whether AI can *design* distributed protocols with zero human knowledge, focusing on the
**training side**: (1) exploit **permutation invariance** to shrink the input space and speed up
convergence, and (2) **generalize** a model trained on few nodes to more nodes/faults.

## Timeline / sources
| Source | Content |
|---|---|
| `docs/project_report/main.tex` (early report) | Research questions, invariance + generalization ideas, Deep Sets / Set Transformer, 2-layer generalization design, first experiments on SimpleMajority (sm) and AtomicCommit (ac). |
| `docs/project_report/final.tex` (later report, "A Study of AI's Capability of Designing Distributed Protocols") | Formal protocol model (AC + Consensus), RL results (A2C / DQN / degraded DQN = Monte Carlo), why RL fails, LLM part. |
| `docs/project_report/paper.tex` (final paper, "Invariance and Generalization in Learning Distributed Protocols with RL") | final.tex without the LLM part, plus the N x R generalization grid, the counting-problem analysis (proportions, dilution theorem, unidentified thresholds) and remedies. Numbers come from `docs/generalization.md` and `experiments/generalization/`. |
| `README.md`, `TODO.md`, `ENV.md` | Motivation, todo list, how to run. |

## Research questions (main.tex)
1. How to define the input? Node input = own state + received messages; treat it as a **set** (multiset), not a sequence.
2. Can invariance accelerate convergence? → **Yes** (fewer epochs, higher success rate; see `results/benchmark/*.png`).
3. Can a small-N model generalize to larger N? → **Partially.** Only Set Transformer + DQN generalized, and not at every smaller setting; MLP / MLP-op / ST+PPO did not. See `docs/generalization.md`.

## Headline results
- Invariance level 3 shrinks datasets massively (ac 6N-3R: 4,460,608 → 31,868) without losing correctness for
  permutation-invariant models (pass reduced ⇒ pass full). Plain MLP is *not* invariant (0/52 reduced fail but 69/200 full fail).
- final.tex Table: A2C 0/10, full DQN 0/10, **degraded DQN (MC target = final reward) 10/10** on 3N-2F and 4N-3F, both protocols.
- Generalization (degraded DQN + Set Transformer): AC ✓5N-3F ✗5N-4F; Consensus ✓7N-5F ✗7N-6F
  (= `results/ac_p3_r3/eva.txt`, `results/pb_p3_r3/eva.txt`).
- Why RL struggles: see `docs/rl_findings.md` (skew + oscillation, statistical not logical learning).

## Status
- DONE (this repo): RL training framework, invariance-based input reduction, Z3 verifier, benchmarks.
- MOVED: LLM part (Gemini designing protocols, Z3 feedback) lives in another repo (commit `ebfbf30`).
- CLOSED: generalization of RL policies to more nodes. Conclusion and evidence: `docs/generalization.md`. The 2-layer code (`generalize.py`) is broken and its design was rejected.

## Terminology map (reports ↔ code)
| Report | Code |
|---|---|
| Consensus / Primary Backup | `primary_backup` (`protocol/primary_backup.py`) |
| Atomic Commit | `atomic_commit` |
| SimpleMajority (early test game) | `simple_majority` |
| `XN-YF` (X nodes, Y faults) | `-p X -r (Y+1)`; for ac/pb max crashes = `rounds-1` |
| degraded DQN / MC | `algorithm.name: dqn` (target is final reward only, `model/dqn.py::update`) |
| MLP-op | `mlp_op` (one-hot + mean pooling, Deep-Sets style) |
| ST | `set_transformer` |
| rn / not_encode_rn | `model.encode_round_number` true / false (false = `is_last_round` flag) |
