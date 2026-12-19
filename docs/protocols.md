# Protocol Model

Formal definitions: `docs/project_report/final.tex` §"Protocol Model" (also standalone in `docs/project_report/math/math.tex`).

## Environment (synchronous, crash-stop)
- N ≥ 3 nodes, R rounds. Each round every live node broadcasts its current state.
- A node crashing in round r may deliver its message to any subset of others (incl. none); never recovers.
- `last_round_work=True` (ac, pb): nodes crashing in the last round still transition; at most `R-1` crashes total.
  `simple_majority`: 1 round, up to `N-1` crashes. See `simulator/generator.py::CrashNodeGenerator`.
- Messages are never corrupted. Only live nodes' final states are checked.
- Missing message is represented by the `Lost` state.

## State enums (`protocol/*.py`)
Action space = states 0..3 (transition outputs); `Lost`, and the two initial states are not outputs.
| Protocol | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| atomic_commit | Abort | Commit | DoNothing_Zero | DoNothing_One | Lost | LocalAbort | LocalCommit |
| primary_backup | Zero | One | DoNothing_Zero | DoNothing_One | Lost | LocalZero | LocalOne |
`simple_majority` has a different layout (initial at front, `state_offset=2`); see `protocol/simple_majority.py`.
`common.PROTOCOL_TABLE` holds per-protocol class, groundtruth, offset, pooling type.

## Safety properties = reward (`Protocol.get_reward`)
Reward ≥ 0 ⇒ pass (`verifier/verifier.py::verify`). Good = +1, bad = -4.
Shared rules: all live nodes final; no final state before last round; no conflicting finals.
- AC: any LocalAbort ⇒ Abort; all LocalCommit + no crash ⇒ Commit.
- PB/Consensus (validity): all LocalZero ⇒ not One; all LocalOne ⇒ not Zero.
Z3 encodes the same properties in `verifier/z3_verifier.py::_atomic_commit_properties / _primary_backup_properties`.

## Human ground truth (`groundtruth/`)
- AC: abort if any LocalAbort, or (after round 1) no DoNothing_One seen, or Lost seen in round 1; else commit.
- PB: FloodSet-like — "One" if any LocalOne/DoNothing_One seen.
Run with `main.py evaluate -gt`.

## Adding a protocol
1. `protocol/<name>.py`: `State(AbstractState)` + `<Name>Protocol.get_reward`; export in `protocol/__init__.py`.
2. Add to `config.SUPPORT_PROTOCOLS` and `common.PROTOCOL_TABLE` (keep action-space alignment via `state_offset`).
3. Optional: groundtruth class, Z3 properties in `Z3Verifier.rule_constraints`.
