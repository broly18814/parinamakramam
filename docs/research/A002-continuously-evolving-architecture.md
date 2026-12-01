# A002: a small model whose architecture keeps evolving into new designs

**Asked for by the founder** on 16 November 2026: "evolution of architecture is not just adding weights or layers it should evolve to new architecture not regular existing ones". On 1 December 2026: "write A002 but before gather whole knowledge needed for this".
**Replaces** the approach of [A001](A001-evolving-architecture.md), whose three proposals become parts of one system here. The decision is D-060.
**Built on** the research in [R003](R003-evolving-architectures/REPORT.md), six sourced research notes, and the targeted checks in section 2.
**Status:** design, 1 December 2026. **Nothing here is a result.** Each stage below is pre-registered before its code. EVO-0's test is fixed in full in section 7.

**Labels:**
- **Fact:** a source, or our own measurement.
- **Design:** our proposal.
- **Hypothesis:** to be tested.

---

## 1. The dream, and the honest version of it

### In plain words

**The dream:**
- a small model that keeps learning new topics;
- whose *design* keeps changing into designs nobody has drawn, not just more layers;
- so it gets smarter and faster while its size stays the same.

**What the research says** (R003):
1. **New designs can be evolved from basic operations.** Google did it twice: AutoML-Zero rediscovered how neural networks learn from scratch, and Primer found an improvement now used in large models.
   - Both cost hundreds to thousands of days of Google's chips.
   - One month of this Mac is about 1/180 of Primer's search.
   - No one has found a verified new language-model design on one laptop. If this works, it's new.
2. **A small model's memory is limited.** It stores about 2–3.6 bits of knowledge per parameter, so a 10M model holds about 2.5–4.5 MB. No design changes that. So "keeps learning new topics" has to mean:
   - **general skill lives in the model;**
   - **specific facts and code live in an external store** the model searches.
3. **Learning forever at a fixed size works with a simple recipe:** re-read some old material (replay) and recycle dead parts of the network. The fancy methods didn't beat it.
4. **Evolution that never stops producing new designs** has never been shown in any artificial system. We treat it as a hypothesis we measure, not a promise.

**So the honest version:**
- **One model of fixed size** keeps learning a stream of English and Python.
- **In the background, an evolutionary search** keeps inventing new designs from basic operations, on tiny test models.
- **When a new design beats the current one at the same size,** the model's knowledge moves into the new design.
- **Useful patterns that evolution keeps finding become new building blocks** for later designs: the system discovers, composes and evolves its own building blocks, as the founder's brief says.
- **A twin model that never evolves,** given everything else including the same total computing, is the yardstick. **"It keeps getting smarter" counts only if its lead over the twin keeps growing.**

### In engineering terms

- **The goal is an outer loop and an inner loop at a fixed parameter count P:**
  - **outer loop:** an architecture search over typed programs of about 30 primitives, on about 0.6M-parameter proxies;
  - **inner loop:** one champion trained continually on a topic stream;
  - **migration:** function-preserving edits or distillation, whenever an evolved design beats the champion's at P.
- **Fitness:** the area under the validation bits-per-byte curve within a fixed wall-clock budget, with measured decode speed as a second objective. A recall gate (MQAR) sits in front of both.
- **The test:** a Transformer++ twin with equal total compute (search included). The headline claim is a positive slope over time of evolving − twin, with a 95% interval excluding 0.

## 2. Knowledge gathered before writing this

### R003, the main research (16 Nov 2026; `R003-evolving-architectures/`)
Its six notes, about 40,000 words, each fact with a source:
- how machines discover architectures;
- what people invented in 2021–2026;
- learning forever at a fixed size;
- self-rewiring networks;
- capability per parameter;
- what's practical on this Mac in MLX.

### Checked again on 1 Dec 2026, because the first stages depend on them
- **MLX:** 0.32.5 is current (25 Nov 2026).
  - It has a built-in **Muon** optimizer, plus AdamW and Lion.
  - It has `cumsum` and `cummax`, but **no general scan primitive**, so scans are built from chunked cumulative sums.
  - This Mac's research environments have 0.31.2. **EVO-0 pins 0.32.5.**
- **NAS-Bench-NLP** (Apache-2.0, commit `a6d90a3`): 14,322 recurrent-cell designs trained on Penn Treebank for 50 epochs.
  - **Per design:** losses and wall time for each epoch, and a status.
  - **Fingerprints:** a 10-number fingerprint per design (`doc2vec_features_lowdim.csv`), usable to find similar designs.
  - **Download:** to `/Volumes/projects/hope/work/evo/nas-bench-nlp`, outside the repository. The logs zip has SHA-256 `233c4538…7ec7e2`. Only the file format was read before section 7 was written.
- **MQAR** (Zoology, Apache-2.0, `zoology/data/multiquery_ar.py`): the recall test, used exactly as published.
  - **The setup:** keys come from the lower half of the vocabulary and values from the upper half. Each key is asked again later, at gaps drawn from a power law (a = 0.01), and every other position holds random tokens.
  - **Published settings:** vocabulary 8,192; sequence lengths 64 to 1,024; 4 to 256 key-value pairs.

## 3. The system (design)

### 3.1 The genome: a typed program over about 30 primitives

A design is a Primer-style program: a main program plus a bank of sub-programs. A call may only go to a higher-numbered sub-program, so there are no loops in the call graph.

**The primitive groups:**

| Group | Primitives |
|---|---|
| Elementwise | add, subtract, multiply, safe divide, learned scale, learned shift |
| Nonlinear | ReLU, squared ReLU, sigmoid, tanh, SiLU, clamped exp, sin, cos |
| Learned maps | linear map (widths from a shared bank), RMS norm over features |
| Time (causal only) | shift by k; one-token learned look-back; causal cumulative sum and mean; causal depthwise convolution (3, 7, 15); chunked decay scan; gated scan |
| Memory (matrix state) | outer-product write, delta-rule write, read |
| Control | call a sub-program; repeat a sub-program K times with shared weights; gate two branches |
| Ready-made | causal softmax attention over a window of 16, 64 or all positions. **It's excluded in EVO-1.** |

- **Held fixed:** the parameter count is held within ±1% of P by resizing one designated "slack" width after every mutation.
- **Checks, before any training, cheapest first:**
  1. shapes and types;
  2. a forward pass within memory;
  3. **the causality probe.** A gradient from position t must be exactly 0 for every later position, and perturbing future tokens must leave earlier outputs bit-identical in float32. Without this, evolution finds ways to peek at the answer.
- **Killed:** any candidate with NaN or Inf, or a step more than 4× slower than the twin's.
- **Duplicates skipped** by two fingerprints:
  - a structural hash, of the sorted graph without dead nodes;
  - a functional hash, of the rounded outputs on a fixed probe batch.
- **Per-timestep Python loops aren't allowed:** they ran 8× slower on this Mac (R003).

### 3.2 Mutations that keep what was learned

- **Primer's six mutations:** delete, insert, delete-and-insert, change a field, swap two instructions, perturb a constant. Plus two more:
  - change a repeat count;
  - resample a whole sub-tree from the grammar.
- **Optional:** an LLM rewrite of a sub-program, for a capped minority of children, logged separately, because LLM proposals lean towards published designs.
- **Weight inheritance:** a child starts from its parent's trained weights.
  - **"Grow" edits are exact:** a new part's output weights start at zero, so the function is unchanged (Net2Net; Gesmundo and Maile).
  - **Each grow is paired with a "shrink"** that removes the same number of parameters from the least useful units, measured by continual backprop's utility. A short healing period follows.
- **Swapping one operation type for another** has no published exact method. Two approximate recipes:
  - an annealed blend, y = x + (1 − g)·Old(x) + g·New(x), with New starting at zero and g rising from 0 to 1;
  - distillation of Old into New.

  The temporary extra parameters are capped at 5% of P and recorded.
- **The clone control:** every inheriting child is compared with an unchanged copy of its parent trained for the same extra steps. Otherwise "trained longer" would pass for "better design".

### 3.3 Fitness and selection

- **Primary fitness:** the area under the validation bits-per-byte curve in a fixed wall-clock budget, on mixed English and Python. A design that learns faster *or* runs faster scores better, as in Primer.
- **Second objective:** measured decode tokens per second at batch 1 and 16, on an idle Mac with MLX pinned. Selection keeps the Pareto front.
- **Gate:** an MQAR recall battery.
- **From EVO-5 on, a plasticity probe:** how fast a copy learns a never-seen shard.
- **Selection:** aging (regularised) evolution, with halving hurdles at about 30 s, 90 s and 3 min of training.
  - Survivors are re-run with a second seed. A child is promoted only if it beats the population median by more than 2 × the measured seed standard deviation.
  - Finalists get a 3-point learning-rate sweep, and their learning-rate sensitivity is reported.
  - **Three disjoint data splits:** search, promotion, and a final test touched once.

### 3.4 Learning forever at size P (the inner loop)

- **The stream:** ordered English topics and Python repositories, split by date.
- **Replay:** 5–25% of each batch is old material from a reservoir.
- **The schedule:** a constant learning rate with no re-warming, plus L2 towards the initial weights.
- **Recycling:** dead feed-forward units are reset, with their output weights zeroed so the output never jumps.
- **Watched:** the dead-unit fraction, effective rank and weight norm, the warning signs of losing the ability to learn.
- **Optional, each kept only if it beats replay alone:**
  - a sparse memory layer counted inside P (for example 8,192 slots × 64 values, about 5% of P at 10M);
  - an external store of code and text searched like RepoCoder, reported outside P;
  - a "sleep" phase that distils documents from the context into the weights.

### 3.5 The motif library: evolution's own building blocks

- **What's tracked:** every 2–8-operation sub-graph of every evaluated design is hashed and credited with the fitness of the designs carrying it.
- **What counts as useful:** a motif that persists much more than in a **shadow run** (the same mutations, random selection), by Bedau–Packard activity statistics. That shows it's useful, not drift.
- **What a promoted motif becomes:** at most 32 are kept, evicted when their use falls.
  - each becomes a callable sub-program and a single-step insertion for the mutations;
  - the most used become fused Metal kernels, the realistic route to **faster at the same size**.
- **This is EXP-005's idea** (learned building blocks) applied to models instead of code. It has no published precedent, so it must beat a no-library arm at equal budget to stay.

### 3.6 Migration: knowledge moves into each new design

- **When it happens:** the search's best design beats the champion's architecture from scratch at P.
- **How:** the champion's knowledge moves by a chain of function-preserving edits if one exists, otherwise by distillation (the old champion teaches, the new design learns at P, on replay, the store and the current stream).
- **When it's accepted:** only if the new design matches the old on a fixed reference set and on earlier topics, within a tolerance set in advance, and beats it on the new design's target.
- **Cost:** charged to the evolving system.

### 3.7 What P is

**P counts every stored parameter, embeddings and memory slots included.** The champion's P is **10M**, proxies about 0.6M, confirmation 25M.
- **Why 10M:** about 220M tokens an hour on this Mac (C1), so a compute-optimal run takes an hour and a 10× overtrained run takes a night.
- **The tokenizer is shared by every model,** and EXP-M1 chooses it. With P counting embeddings, a 32,768 vocabulary would eat most of a 10M budget, which is why EXP-M1's small-vocabulary arms matter here.

## 4. The fair test

- **The twin:** Transformer++ at the same P, with the speedrun's transferable tricks:
  - rotary positions, QK-norm, squared ReLU, zero-initialised output projections, logit softcap;
  - Muon for hidden matrices and AdamW for the rest, if EVO-0's twin calibration confirms it.

  It shares the tokenizer, data stream, replay, recycling, schedule and external store. **A weak baseline is how most published gains shrank later** (nGPT, Titans, HRM; R003).
- **Two ledgers:**
  - **deployment:** the same P and measured decode speed;
  - **total compute:** the twin gets the same GPU time as the *whole* evolving system, search included. It spends it on more tokens and on hyperparameter tuning.
- **Extra arms:**
  - **B:** the best evolved design retrained from scratch (better design or better weights?);
  - **C:** random search at equal budget;
  - **D:** hyperparameter-only evolution of the Transformer;
  - **E:** the frozen twin plus retrieval only.
- **The suite, frozen and versioned:**
  - held-out English and Python bits per byte, by topic and by date;
  - BLiMP;
  - MQAR;
  - HumanEval and MBPP at pass@10 and pass@50;
  - the continual-learning matrix: ACC, backward transfer and forward transfer, evaluated every N steps.

  Plasticity is compared with a newborn model of the same size on the same new data.
- **Statistics:**
  - **A claim** needs P(A>B) ≥ 0.75, which takes 29 paired runs (Bouthillier et al.).
  - **Winner's curse:** finalists are re-trained on fresh seeds and data order.
  - **The test split** is used once, by one pre-registered finalist.

## 5. The stages (each pre-registered before its code)

| Stage | Purpose | Pass | Stop |
|---|---|---|---|
| **EVO-0** harness | MLX 0.32.5; check the search code on NAS-Bench-NLP's tables (CPU, section 7); build the twin at 0.6M and 10M; measure seed noise, 10 seeds each | Aging evolution with hurdles beats random search on the tables at equal budget (H34) | If not, fix the search code before any GPU search |
| **EVO-1** rediscovery | Remove the seed's token mixer and the attention primitive: can the search rebuild recall from primitives? | Some candidate reaches > 90% MQAR accuracy at length 256 with 32 pairs, within 2,000 candidates; **positive controls** (attention, and a hand-written delta-rule program) must reach it first | Fails twice after one revision of the primitive set: drop to block-level search |
| **EVO-2** static search | Seeded search (Transformer++, minGRU and gated-delta-rule programs) plus an equal-budget random arm; promote to 10M | A finalist beats the twin, P(A>B) ≥ 0.75 over 29 paired runs, gap > 2 × seed SD, decode not > 10% slower | Publish the negative; one revision of the search space, then stop the architecture line |
| **EVO-3** transfer | The finalist at 25M, on a second corpus and codebase | Gain keeps its sign and at least half its size | Treat it as a small-scale artefact |
| **EVO-4** inheritance | Weight-inheriting search with the clone control vs from-scratch | Reaches EVO-2's best with ≤ 50% of the compute | Keep from-scratch evaluation |
| **EVO-5** learning forever | Twin architecture only: naive; replay 5/10/25%; + recycling; + sparse memory; + store; 3 seeds | Plasticity-probe AUC within 5% of cycle 1; backward transfer at least replay-only's | Any add-on that doesn't beat replay-only is removed |
| **EVO-6** the whole system | Evolving system vs twins A–E, equal GPU shares, library vs no-library arm, about 8 weeks | Slope of evolving − twin > 0 with a 95% interval excluding 0, at weeks 4 and 8 | At week 4, if the interval sits at or below 0: stop evolution; ship twin + learning forever |

**Across every stage:**
- **Leakage:** any sign of it (an implausibly fast loss drop, or a failed causality probe) quarantines the candidate's whole family until re-tested.
- **Every number names** its seeds, MLX version, tokens, FLOPs and wall time.
- **The thresholds above are our proposals,** set relative to measured noise, not taken from the literature.

**EVO-5 doesn't depend on EVO-1 to EVO-4** (it uses the twin), so it can run in nights the search doesn't use.

## 6. What changes in the plan

1. **A001's three proposals** become parts of this system, not separate experiments:
   - evolved blocks → the outer loop;
   - growing modules → grow-and-shrink edits and the sparse memory, at fixed P;
   - fast memory and sleep → section 3.4.

   EXP-A1 to EXP-A4 are replaced by EVO-0 to EVO-6.
2. **EXP-M1 stays first for the model work,** with one amendment written before any of its code: **its model becomes this design's twin architecture** (rotary positions, QK-norm, squared ReLU, zero-initialised output projections, logit softcap). The tokenizer it chooses then fits the twin and every evolved design. Its optimizer stays AdamW, as designed, and the twin's optimizer is calibrated in EVO-0. EXP-M1's "10M" counts the core, while A002's P counts everything; the difference is stated wherever both appear.
3. **EVO-0's table check needs no GPU and no tokenizer,** so it runs now, while EXP-M1 waits for the founder's decision on The Stack's terms.
4. **The order of the Mac's nights:**
   1. EVO-0's twin and seed noise;
   2. EXP-M1 (about 71 h);
   3. EVO-1 (about 1–2 days);
   4. EVO-2 (about 2 weeks);
   5. EVO-3 and EVO-4.

   EVO-5 fills gaps. EVO-6 needs about 8 weeks.

## 7. EVO-0, part 1: does our search code beat random search? (pre-registered)

### In plain words

Before spending weeks of the Mac on evolution, we check that our evolution code works at all. NAS-Bench-NLP is a table of 14,322 small designs that others already trained, with each one's score after every training round. So we can pretend to train a design by looking up its score: the search runs in seconds, with no GPU. If our evolution can't beat picking designs at random on this table, the code or the method is wrong, and nothing is spent on the real search until it's fixed.

### In engineering terms (fixed before the search code is written)

- **Table:** the single-run Penn Treebank logs at commit `a6d90a3`.
- **Training a design to epoch e** costs the sum of its first e epoch wall times, and returns its validation losses up to e.
  - A design whose log ends early, or has a non-finite loss, stops there. Its time is still charged, and its fitness is its best finite validation loss so far (none if there is none).
- **Budget:** each trial gets **200 full-training equivalents**: 200 × the median 50-epoch wall time over all designs.
- **Arms**, each **100 trials** (seeds 0–99; within a seed, every arm draws the same initial random designs):
  - **RS-50:** random designs, each trained to 50 epochs.
  - **RS+H:** random designs with halving hurdles. Train to 5 epochs, and continue to 15 only if the validation loss beats the median of all epoch-5 losses seen so far in the trial. Then the same rule at 15 before going to 50.
  - **AE-50:** aging evolution, population 20 and tournament 5.
    - The first 20 designs are random.
    - A child is a uniformly random pick among the parent's 10 nearest designs by Euclidean distance on the 10-number fingerprint, skipping designs already evaluated. If all 10 have been evaluated, the next nearest unevaluated design is taken.
    - Each child is trained to 50 epochs; the oldest design leaves.
  - **AE+H:** AE-50 with RS+H's hurdles. A child stopped at a hurdle joins the population with its fitness at that point.
- **Fitness:** a design's best validation loss over the epochs it trained.
- **Reported result:** the test loss of the design with the best fitness, at its best-validation epoch.
- **Regret:** reported test loss − the lowest test loss of any design in the table.
- **Statistics:** the mean regret per arm, and the paired difference per seed, with a 95% percentile bootstrap (10,000 resamples of the 100 seeds, seed 0).

**Population 20 and tournament 5** are Primer's defaults (100 and 10), scaled down to this budget, because a population of 100 would use half the budget on random starts. That choice is made here, before any run.

| ID | Prediction | Pass |
|---|---|---|
| **H34 (primary)** | Our evolution with hurdles beats random search | RS-50 − AE+H mean regret > 0, range excluding 0 |
| **H35** | Evolution adds to hurdles alone | RS+H − AE+H > 0, range excluding 0 |
| **H36** | Evolution helps even without hurdles | RS-50 − AE-50 > 0, range excluding 0 |

**My honest prior:**
- **H34:** about 65%. NAS-Bench-NLP's authors found random search competitive, and Hyperband best.
- **H35:** about 45%.
- **H36:** about 50%.

**How it's read:**
- **H34 fails:** the search code and the mutation are checked for bugs. Any change gets a new pre-registration, run on **seeds 100–199**, so the fix isn't tuned on the same trials.
- **H34 passes:** the code goes on to the twin and seed-noise part of EVO-0.
- **Limit:** this checks the *search code* on a cell space far simpler than ours. It's not evidence that evolution will find good language-model designs.

**Self-check:** the published output reproduces exactly from the saved table, by a test.

## 8. My honest priors for the whole programme

| Stage | Prior that it passes |
|---|---|
| EVO-0 (H34) | about 65% |
| EVO-1: rebuilds recall from primitives | about 50% |
| EVO-2: an evolved design beats the strong twin at 10M | about 15–20% |
| EVO-3: that gain survives at 25M (given EVO-2) | about 50% |
| EVO-4: inheritance halves search cost | about 40% |
| EVO-5: learning forever at fixed size works with replay and recycling | about 70% |
| EVO-6: the lead over the twin keeps growing | about 10–15% |

**What is valuable even if evolution fails:**
- **EVO-5's model:** a small model that keeps learning English and Python without forgetting, plus a store, is a product in itself.
- **The harness:** a laptop-scale setup that can **disprove** architecture claims is rare. Almost no published discovery system has been replicated.

## 9. Limits known in advance

- **About 1/180 of Primer's compute a month.** Expect recombinations worth a few points, not a new family of models.
- **Proxy models of about 0.6M parameters** may reward tricks that don't survive at 10M. Lion's search over-fitted its proxy at about 15% of the search. That's why EVO-3 exists.
- **No exact method swaps an operation's type** while keeping the learned function. Migration by distillation costs compute, and it's charged.
- **The knowledge ceiling of 2–3.6 bits per parameter is physics, not engineering.** Breadth like a large model's needs the external store and tools (sampling plus tests), which are reported separately from P.
- **Open-ended novelty is a hypothesis.** It's measured by the motif library's activity statistics against the shadow run, never assumed.

## 10. EVO-0 part 1: result (1 December 2026, the one run)

Run from code `28fb160`, committed before the run. The whole run took 77 seconds on the CPU. Output: [`experiments/EVO-0/hypothesis_tests.txt`](../../experiments/EVO-0/hypothesis_tests.txt); every trial is in `experiments/EVO-0/results/trials.jsonl`. A self-check reproduces the output exactly from the saved trials.

### In plain words

- **Our evolution code works, and beats random search** on the 14,322-design table, with the same budget: the design it finally picks is clearly closer to the best one in the table.
- **But most of the gain comes from the hurdles,** the "train a little first, keep going only if promising" rule. Random search with the same hurdles did almost as well. Evolution's own extra help was small and not statistically clear here.
- **What it means for A002:** the hurdles are essential, and the quality of a mutation (how similar a child is to its parent) decides how much evolution adds. Here "similar" was a 10-number fingerprint of each design, which may be only weakly informative. In our real search, children are one small edit away from their parents, which is a much closer kinship.

### The numbers

Regret is test loss above the table's best (lower is better); 100 seeds.

| Arm | Mean regret | Median | Designs tried |
|---|---|---|---|
| RS-50 (random, full training) | 0.2204 | 0.2284 | 201.4 |
| RS+H (random, hurdles) | 0.2032 | 0.2125 | 510.9 |
| AE-50 (evolution, full training) | 0.2119 | 0.2210 | 174.8 |
| **AE+H (evolution, hurdles)** | **0.1952** | 0.2210 | 416.6 |

| | Paired difference [95% range] | Verdict | Prior |
|---|---|---|---|
| **H34** RS-50 − AE+H (primary) | **+0.0252** [+0.0118, +0.0390] | ✅ PASS | 65% |
| **H35** RS+H − AE+H | +0.0081 [−0.0045, +0.0210] | ❌ FAIL | 45% |
| **H36** RS-50 − AE-50 | +0.0085 [−0.0039, +0.0204] | ❌ FAIL | 50% |

**Noticed, not tested:** within the same budget, evolution tried fewer designs than random search (174.8 against 201.4 at full training). Its children were slower to train on average, so it drifted towards bigger designs. **In the real search, the fixed parameter count and the speed objective guard against this drift.**

**By the rule in section 7:** H34 passed, so the search code goes on to EVO-0's next part (the twin at 0.6M and 10M, and seed noise, with MLX 0.32.5). H35's and H36's failures are carried forward as a warning: EVO-2's equal-budget **random-search-with-hurdles arm** is the comparison evolution must beat, not plain random search.
