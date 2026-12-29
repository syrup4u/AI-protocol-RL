# Generalization to More Nodes

Status: **RL work on generalization is closed** (2026-12-23). The cause is known and partial fixes were tested in a prototype.
The framework itself was not changed; scripts to reproduce the numbers are in `experiments/generalization/`. Next direction: LLM-designed protocols (separate repo).

## Conclusion

1. **RL policies here do not generalize reliably to larger clusters.** They learn a numeric boundary from small clusters, and those do
   not determine where the boundary belongs (sections 1, 2 and 4).
2. **The obstacle is not RL's trial and error.** A network trained directly on correct answers fails in the same way (section 4). The
   limit comes from learning a rule from small-N examples: several rules fit them all, and only an assumption can pick one.
3. **The assumption can be supplied, at a cost.** "Only presence matters" fixes most of AC and PB. "Only simple fractions of N matter" fixes
   one-round quorum rules. Both weaken the claim of zero human knowledge, and the second is untested with RL or several rounds.
4. **Convergence is a separate, unsolved problem.** AC often did not finish training even with the fix.

Wording for a paper: "policies learned from small clusters without assumptions about the rule do not reliably generalize", **not**
"RL cannot generalize". Section 3 contains counterexamples to the second statement.

### What moving to LLMs changes

An LLM writes a rule as code, such as `count > N/2`, which is defined for every N. That avoids the problem of section 1. It does not
avoid these:

| Issue | RL | LLM |
|---|---|---|
| Human knowledge | little, added through assumptions we can list | a lot, from training data, and we cannot list it |
| Which rule is right for large N | undetermined by small-N data | chosen from prior knowledge; can still be wrong |
| Evidence of correctness | exact check up to some N | the same; passing small N proves nothing about large N |
| New protocol or a known one? | not copied, but may rediscover a known one | may be copied; novelty must be shown |

So the research question changes from "can AI find a protocol with zero human knowledge?" to "can AI design a correct protocol that is
not already known?". What carries over from this work:
- Check every candidate over a grid of N, R and F, not one setting. The saved RL model for AC passes 5N-4R and fails 4N-4R.
- Ask for rules written in terms of N and F, and aim for a proof for all N.
- Test on problems with changed assumptions, so that a memorized protocol fails.

## Original goal and notation

Train on 3 and 4 nodes, and have the same model be correct on larger clusters and other round counts.

Notation: `5N-4R-3F` = 5 nodes, 4 rounds, up to 3 crashes. F = R-1 unless stated. An inbox is the multiset of values a
node receives in one round, plus the round flag. `DN0` / `DN1` = `DoNothing_Zero` / `DoNothing_One`.

## 1. The problem: decisions depend on how many copies there are

RL fits the model statistically to the inboxes seen in training. A model that learned `444` and `445` has learned them at
3-node proportions. With 7 nodes, `4444445` appears: the `5` is now 1 token in 7 instead of 1 in 3, its weight in the
pooled representation shrinks, and the model can answer as if it were not there. The protocol rule ("is there a 5?") is
unchanged, but the numbers feeding it have moved outside the range the model was fitted on.

Both permutation-invariant models have this property. MLP-op averages the tokens. Set Transformer uses softmax attention,
which spreads out as tokens are added. Permutation invariance removes the *order* of messages but keeps their *count*.

## 2. Evidence from the saved models

Models: `results/{ac,pb}_p3_r3` (Set Transformer, MC-DQN, trained on 3N-3R). Every failure below is exact, not sampled.

**The effect occurs exactly as described.** Atomic commit, last round, no lost messages:

| Inbox | Decision |
|---|---|
| 2 to 5 `DN1` + one `DN0` | Commit |
| **6 `DN1` + one `DN0`** (7 nodes) | **Abort** |
| only `DN1` (3 to 9 copies) | Abort |

From 7 nodes on, the single `DN0` is ignored.

**The round flag is hit hardest.** "Is this the last round?" is also a single token in the same set, so it is always
outnumbered. When it fades, the model answers for the wrong kind of round, for example `DoNothing` in the last round.
In 23 of 25 failing settings for PB, and 26 of 27 for AC, the first failure found is of this kind.

**The learned rule itself is fine.** We kept the weights and only changed the input: each inbox is shrunk to 3 tokens
containing the same *set* of values (`4444445` becomes `445`).

| Settings passed (N=3..10, R=3..N, F=R-1; 36 in total) | AC | PB |
|---|---|---|
| Saved model | 9 | 11 |
| Same weights, inbox shrunk to 3 tokens | **36** | **36** |

So for these two models the failure comes from counts, not from the protocol logic. Shrinking after training is not a safe fix in
general: it depends on which value is used as padding (padding with `Lost` instead breaks AC everywhere, 3N included).
The property should be built in before training.

**The reported limits are not real limits.** The saved models pass 5N-4R (AC) and 7N-6R (PB), but fail smaller settings:
AC fails 4N-4R (confirmed with the repo's Z3 verifier) and PB fails 5N-3R (3 of 11,238 patterns, repo simulator, invariance level 2).
"Generalizes up to N" must mean that every smaller setting passes too.

## 3. The fix for "any X" rules: make the model blind to duplicates

Let the policy see *which* values are present, not how many: `f(4444445) = f(445) = f(45)`.

- **MLP-op:** replace mean pooling with max pooling over the one-hot tokens (one line in `MLP.encode_sequence`).
- **Set Transformer:** remove duplicate tokens before the encoder.
- **Round flag:** covered by both. It can also be fed separately, outside the pooled set.

**Why this should generalize.** With values {0, 1, Lost} there are only 6 possible inboxes per round type, because a
node always has its own value. A larger cluster adds no new ones. If training meets all of them, nothing is extrapolated.

**Exhaustive check.** There are 2^18 duplicate-blind policies that answer with a final state in the last round and `DoNothing`
before it. We tested all of them:

| Policies correct on... | AC | PB | ...and also correct for N=4..8 and 10, R=3..N |
|---|---|---|---|
| 3N-3R | 64 | 256 | half (32 / 128) |
| 3N-4R | 64 | 256 | half (32 / 128) |
| **3N-3R and 3N-4R** | 32 | 128 | **all** (32 / 128) |

Two things are missing from 3N-3R training, and both have to be added:

1. **4 rounds.** 3N-3R has only one middle round, so a middle round followed by another is never trained.
2. **4 nodes.** One input class, a last-round inbox holding 0, 1 and Lost together, never occurs in a correct 3-node run (3 or 4 rounds)
   but always occurs on larger clusters. A trained network may answer anything there, including `DoNothing`. With 4N-3R
   and 4N-4R added, no new class appears up to 10 nodes.

So with duplicate-blind input, zero failures on **3N and 4N with 3 and 4 rounds** implies zero failures for the larger settings
in the table, whichever solution RL finds.

**First training comparison.** Repo training code on a single setting, 5 seeds each, 7 minutes per run on one CPU core.
It does not yet use the combined training set above. Exploration is off, as in all reported DQN results (see `docs/code_map.md`), so one rollout per
input stands in for the 20 identical ones.

| Model | Protocol, trained on | Reached zero failures | Pass 3 rounds, N=4..10 | Pass all, N=4..10, R=3..N |
|---|---|---|---|---|
| MLP-op, **max pooling** | AC, 3N-3R | 3 / 5 | 2 | 2 |
| | PB, 3N-3R | 5 / 5 | 5 | 2 |
| | AC, 3N-4R | 1 / 5 | 0 | 0 |
| | PB, 3N-4R | 5 / 5 | 4 | 4 |
| MLP-op, mean pooling (current) | AC, 3N-3R | 2 / 5 | 0 | 0 |
| | PB, 3N-3R | 4 / 5 | 1 | 1 |
| | AC, 3N-4R | 1 / 5 | 0 | 0 |
| | PB, 3N-4R | 2 / 5 | 0 | 0 |
| Set Transformer (current) | AC, 3N-3R | 0 / 5 | - | - |
| | PB, 3N-3R | 3 / 5 | 1 | 0 |
| | AC, 3N-4R | 0 / 5 | - | - |
| | PB, 3N-4R | 4 / 5 | 1 | 1 |

Of the runs that finished training, 8 of 14 max-pooling models pass the full grid, against 1 of 9 for mean pooling and 1 of 7
for Set Transformer. The remaining max-pooling failures were not all diagnosed; the four inspected match the two gaps above
or a model trained on 4 rounds failing at 3. The fix does not solve convergence: AC in particular
often ran out of time. The time limit penalizes Set Transformer most, since it trains slowest.

## 4. Protocols that need counting (majority, 2/3 quorums)

Removing duplicates is only right for rules of the form "is there any X?". Paxos-style rules ask "is it more than N/2?", BFT-style
rules "more than 2N/3?". There the count matters, but only **relative to N**.

**One explanation covers both cases.** All these rules compare a fraction, count / N, with a threshold: 0 for "any", 1/2 for
majority, 2/3 for BFT quorums. Training on small N never shows where the threshold is, only an interval that contains it:

| True rule | What training on N=3 shows | Where a larger N lands |
|---|---|---|
| any X (> 0) | 0/3 is no, 1/3 is yes | 1/7 is between them: the `4444445` case |
| majority (> 1/2) | 1/3 is no, 2/3 is yes | 3/7 and 4/7 are between them |
| > 2/3 | 2/3 is no, 3/3 is yes | 3/4 is between them |

The network puts its boundary somewhere in the interval, and a larger N falls on the wrong side of it.
Duplicate removal is the special case that fixes the threshold at 0.

**Proposed input: levels relative to N.** Replace each value's count by its level: none, up to 1/3, up to 1/2, up to 2/3, below N, all N.
The model is not told which threshold matters; it has to learn that. N is a known cluster parameter.

**Test.** One-round rules "decide yes if yes-votes > threshold x N", learned by a small MLP and then checked for every vote count up to
N=100. Supervised on the correct answers, so this tests the input format, not RL. 10 seeds; each cell is the number of seeds correct up to N=100:

| Input | Rule | Train N=3 | N=3,4 | N=3..5 | N=3..7 |
|---|---|---|---|---|---|
| Present or not | > 1/2 | 0 | 0 | cannot be trained | cannot be trained |
| | > 2/3 | 0 | cannot be trained | cannot be trained | cannot be trained |
| Fraction (mean pooling) | > 1/2 | 4 | 4 | 10 | 10 |
| | > 2/3 | 0 | 0 | 0 | 0 |
| **Level** | > 1/2 | **10** | **10** | **10** | **10** |
| | > 2/3 | 0 | **10** | **10** | **10** |

- Mean pooling does well on majority, probably because yes and no are mirror images, which puts the boundary near 1/2. It fails on 2/3 just
  beyond the training sizes (at N=10 after training on 3..7).
- Levels need enough node counts to tell the thresholds apart: 2 of 3 is both "more than 1/2" and "more than 1/3".
- "Present or not" trains on majority at N=3 and is still wrong at N=5. A simpler input can only be accepted after
  training on enough node counts to rule it out.

**Input ladder.** Use the simplest level that trains to zero failures, on enough node counts:

| Step | What the policy sees per value | Enough for | Classes of (0, 1, Lost) inboxes | All seen when training on |
|---|---|---|---|---|
| 1 | present or not | AC, PB | 6 | N=3 |
| 2 | none / at most 1/2 / more / all | majority | 15 | N=3..5 |
| 3 | add 1/3 and 2/3 | BFT-size quorums | 42 | N=3..11 |
| 4 | exact fraction (current models) | anything, but does not extrapolate | grows with N | never |

"All seen" counts possible inboxes, not those reached in a run. More steps mean more freedom, so for the larger steps, seeing every
class does not prove that a trained multi-round protocol generalizes. That still has to be checked on larger N.

**Without a list of thresholds.** A variant learns a threshold per value and then rounds it to the simplest fraction that fits the training
data. For thresholds 0, 1/3, 1/2 and 2/3, training on N=3 and 4 is enough to recover all four exactly. Tested on
one-round rules only, by calculation, not inside a network.

**Is this human knowledge?** Listing 1/3, 1/2 and 2/3 is a stronger assumption than permutation invariance: it says "decisions depend on
simple fractions of N", though not which one or how. Report it openly, and compare with the variant above.

**What this does not solve.** Counting is only one obstacle to Paxos or BFT:
- Our simulator is synchronous and crash-only. Paxos also needs message delays, leaders and ballot numbers, which are unbounded.
- BFT needs nodes that send different messages to different receivers. Levels count distinct senders, but detecting such a node needs sender identity.
- No multi-round quorum protocol has been trained with this input. `simple_majority` has one round.

Alternatives considered:

| Idea | Assessment |
|---|---|
| Train on more node counts, or add duplicated tokens | Moves the limit outwards; still extrapolates beyond the largest N trained |
| Add verifier counterexamples from larger N to training | Useful with any model, but the same limit applies, and verification gets costlier with N |
| Sharper attention (temperature) | Weakens dilution but does not remove it |
| Feed the round flag separately, keep counts | Fixes the most frequent failure, not the `4444445` case. Worth an ablation |

## 5. Test plan (only if this work is reopened)

| # | Test | Expected |
|---|---|---|
| G1 | Current models (mean pooling, Set Transformer), trained on 3N | fail at some larger N |
| G2 | **Main result:** duplicate-blind models, trained on 3N and 4N with 3 and 4 rounds together | every seed that converges passes N=3..10, R=3..N |
| G3 | Duplicate-blind models, trained on 3N-3R only | some seeds fail at R ≥ 4 or N ≥ 4 |
| G4 | Ablation: round flag separate, counts kept | fewer wrong-round failures, still fails at larger N |
| G5 | RL on `simple_majority`, N=3..5: present-or-not, mean pooling, levels | present-or-not cannot be trained; levels pass up to N=100 |
| G6 | RL on AC and PB with levels instead of present-or-not | open: shows what the extra freedom costs |
| G7 | A multi-round protocol that needs a quorum (to be defined) | open: the key test for the general claim |

AC and PB, 10 seeds each. "Pass" means zero failures over all schedules. Report the full N x R grid, not only the largest
passing setting. Do not use results at node counts outside the training set to pick seeds.

**Code needed:** the pooling / de-duplication option in `model/base.py` and `config.py`; training on several node and round counts in
`process/general.py`; an exact checker for larger N. For a permutation-invariant policy, the global state is just the number
of live nodes holding each value, so N=10 is checked in well under a second, without enumerating patterns.
A prototype agreed with the repo simulator on 360 of 360 randomly altered policies (N=3 and 4, up to 4 rounds).
On the saved models it also agrees with the repo verifiers on 10 larger cells: AC 4N-4R, 5N-5R, 6N-5R, 7N-5R (Z3);
PB 4N-4R, 5N-4R, 5N-3R (enumeration), 6N-6R, 7N-6R, 7N-7R (Z3). Z3 did not finish PB 8N-7R in 25 min.

## 6. Notes for a paper

**Claim (working).** Many distributed protocol rules compare count / N with a threshold. Small clusters only show an interval containing that
threshold, so a network that sees raw proportions must guess, and fails on larger clusters. Giving it levels relative to N turns
generalization in N from extrapolation into coverage of a finite input set. "Any X" (duplicate removal) is the simplest case.

**What supports it:** the `4444445` flip, the round-flag failures, the unchanged-weights experiment, the exhaustive policy
count, and the training comparison (section 3).

**Still missing:**
- A proof for all N. So far this is checked up to N=10 (12 for the shrunk saved models).
- The main experiment (G2), more seeds, and a multi-round protocol that needs counting (G7).
- A correction of the generalization limits stated in `final.tex` (section 2).

**Related work to read first** (found by search, abstracts only so far):
- Veličković et al., *Softmax is not Enough (for Sharp Size Generalisation)*, [arXiv:2410.01104](https://arxiv.org/abs/2410.01104):
  proves that softmax attention disperses as tokens are added. This is the general form of the problem in section 1.
- John, Konnov, Schmid, Veith, Widder, [arXiv:1210.3846](https://arxiv.org/abs/1210.3846), and the threshold-automata survey
  [arXiv:2011.14789](https://arxiv.org/abs/2011.14789): verification of fault-tolerant algorithms by abstracting counters.
  Closest to the ladder in section 4, and a possible route to a proof for all N.

## 7. Rejected: two-layer groups

**Idea.** Run a fixed 3-node protocol in all C(N,3) groups for rounds 1 to R-1. In round R, all nodes exchange group results
and a trained second layer decides.

**Why rejected.** Groups do not exchange messages in the middle rounds, so a group's result can end up known to one node
only. If that node crashes during the final exchange, the others disagree:

1. AC, 4N-4R-3F, all start with Commit. Round 1: node 0 crashes, reaching only node 3. Group {0,1,2} moves towards Abort.
2. Round 3: node 1 crashes, so node 2 is the only live member of {0,1,2}.
3. Round 4: node 2 crashes and its broadcast misses node 3. Node 2 has seen an Abort; node 3 has seen only Commit.

No second layer, learned or hand-written, can repair this. We enumerated every permutation-invariant 3-node protocol that is
correct for 3N-3R-2F (1,280 for AC, 2,048 for PB); none has a valid second layer at 4N-4R-3F. With groups of 3 the design is
limited to 2 crashes, fewer than one-layer models can handle. It also leaves the problem of section 1 in place, since the second layer must still
handle a growing number of inputs.

**Useful by-products:** invariance level 3 is not valid for grouped protocols (at AC 5N-3R it drops 1 of 31 real cases).
The existing code (`generalize.py`, `process/two_layer.py`, `simulator/subset.py`, `model/decision_maker.py`) does not run
and can be removed.
