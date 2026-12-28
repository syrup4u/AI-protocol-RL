# Generalization experiments

Prototype scripts behind the numbers in `docs/generalization.md`. Research code: kept to reproduce results, not used by the framework.

Run from the repo root, after the setup in `AGENTS.md` (the `lib/set_transformer` submodule is required). The C++ files need `g++`.

```bash
export PYTHONPATH=. OMP_NUM_THREADS=1
E=experiments/generalization
```

`flat.py` is the shared one-layer checker. It is exact for permutation-invariant policies: the global state is only the number of live
nodes holding each value, so no crash patterns are enumerated.

| Doc section | Command | Shows |
|---|---|---|
| 2 | `python $E/probe.py results/ac_p3_r3` (or `pb_p3_r3`) | which N, R the saved model passes, and its first failure |
| 2 | `python $E/dilution_examples.py results/ac_p3_r3` | the `4444445` flip; effect of the padding value |
| 2 | `python $E/shrink_input.py results/ac_p3_r3` | 9/36 against 36/36 with the same weights; wrong-round failures |
| 3 | `python $E/presence_policies.py`, `presence_rounds.py`, `presence_classes.py` | all 2^18 duplicate-blind policies; the input class missing at 3 nodes |
| 3 | `python $E/train_compare.py max atomic_commit 1 100 3 420` | trains one model: kind, protocol, seed, epochs, rounds, time cap (s) |
| 3 | `python $E/diagnose_failures.py` | why four max-pooling models fail (needs those models, see below) |
| 4 | `python $E/quorum_inputs.py`, `quorum_coverage.py` | majority and 2/3 rules up to N=100; class coverage |
| 5 | `python $E/validate_flat.py 0` (seeds 0 to 5) | `flat.py` against the repo simulator, 60 policies per seed |
| 7 | `two_layer_feasibility.cpp` | does any layer 2 exist for a given layer 1? |
| 7 | `two_layer_enumerate.cpp` | the same for every 3-node layer 1 |
| 7 | `python $E/two_layer_crosscheck.py atomic_commit 4 4 2 9 250` | the 4N-4R contradiction, using the repo simulator |

The Z3 and simulator checks of section 2 use `main.py evaluate`. It overwrites `evaluation.log` in the workdir, so run it on a copy of `results/ac_p3_r3`.

## Two-layer checkers
```bash
mkdir -p results/temp
g++ -O2 -o results/temp/feas $E/two_layer_feasibility.cpp
g++ -O2 -o results/temp/enum $E/two_layer_enumerate.cpp
results/temp/feas ac exch gt 4:4            # protocol, exch|iso, layer 1, N:R[:F[:K]]
seq 0 35 | xargs -P 36 -I{} results/temp/enum ac 3 {} 36 | grep SUM     # layer-1 rounds, shard, number of shards
```
- `contradictions` above 0 means no layer 2 exists. **Several settings in one command must share one layer 2, so their
  contradictions add up.** Run settings separately to judge each one alone.
- `exch`: group results are exchanged in the last round. `iso`: no exchange. `K` is the group size (default 3).
- `SUM` columns: tables tried, correct at 3N, composable at 4N (two input formats), composable at 4N and 5N. Add them up over the shards.

## Training runs
`logs/train_compare.txt` holds the 60 runs of the section 3 table (`max|mean|st`, both protocols, 3 and 4 rounds, seeds 1 to 5, 100 epochs,
420 s, up to 26 in parallel). `F2` = 3 rounds at N=4..10; `allR` = every R=3..N at N=4..10; `Y` = pass.
The cap is wall-clock time, so a different machine can time out on different runs.
Models are written to `results/temp/generalization/`, which is gitignored. The script stops if the model file already exists.
