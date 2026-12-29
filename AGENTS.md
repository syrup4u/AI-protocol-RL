# AGENTS.md

RL framework for learning crash-fault distributed protocols (Atomic Commit, Consensus/Primary Backup, SimpleMajority)
with zero human knowledge, studying **permutation invariance** (smaller datasets, faster convergence) and
**generalization** from few nodes to many. The LLM half of the study lives in another repo.

## Where knowledge lives
| Need | Read |
|---|---|
| What the project is, results, report↔code terms | `docs/overview.md` |
| Protocol rules, states, rewards, adding a protocol | `docs/protocols.md` |
| Which file does what, training loop, gotchas | `docs/code_map.md` |
| Invariance levels, dataset sizes, invariant models | `docs/invariance.md` |
| RL algorithm results, why RL fails, future ideas | `docs/rl_findings.md` |
| Why models fail on more nodes, the proposed fix, test plan | `docs/generalization.md` |
| Unfinished work, known bugs | `docs/open_questions.md` |
| Final paper (current claims: RL only, generalization grid, counting-problem proofs) | `docs/project_report/paper.tex` |
| Earlier write-ups (superseded; `final.tex` includes the LLM part and outdated generalization limits) | `docs/project_report/main.tex`, `final.tex`, `math/math.tex` |
| Run commands, benchmark options | `ENV.md`, `run.sh` |

## Setup
```bash
git submodule update --init --recursive      # lib/set_transformer (required by model/base.py)
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Running (always from repo root)
```bash
python -m pytest -s
python main.py init -P atomic_commit --workdir results/temp/X   # writes config.yaml; edit model/algorithm there
python -u main.py train    -p 3 -r 3 --workdir results/temp/X
python main.py evaluate -p 5 -r 4 --z3 --workdir results/temp/X   # fast; or --invariance 3 for exhaustive
python main.py evaluate -p 4 -r 2 -gt --workdir results/temp/X    # human ground truth
```
`-r` = rounds; for ac/pb max crashes = rounds-1 (report's `3N-2F` = `-p 3 -r 3`).
Training resumes from `<workdir>/model.pth` if present. Scratch runs go in `results/temp/` (gitignored).

## Reports
`docs/project_report/build.sh` builds `main.pdf`, `final.pdf` and `paper.pdf` (falls back to bibtex if biblatex/biber are missing).
PDFs and LaTeX intermediates are gitignored.

## Conventions
- Indices are 0-based in code (`round_idx`), human-readable values 1-based (`round`).
- Don't change the existing `results/` artifacts; they back the numbers in the reports.
- Keep `docs/` concise and up to date when findings or code structure change.
