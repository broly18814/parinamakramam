# Experiment registry: our lab notebook

**The rules:**
- Every experiment is written down here **before** it runs: what we expect, and what would count as success or failure. Then we add what actually happened.
- We **never rub out** an old result, and we **keep failures**.

This is how we stop ourselves from fooling ourselves. Words are explained in the [Glossary](../docs/GLOSSARY.md).

---

## EXP-001: Fixed blocks vs. learning habits vs. saving shortcuts vs. your full idea

- **Status:** ✅ finished on 8 November 2026.
- **Result:**
  - Your core prediction was **not supported** in this first test.
  - The exam itself was shown to work.
  - We learned exactly where the problem is.
- **The question:** If every version of the computer gets exactly the same amount of time, does a computer that **changes its own building blocks and joining rules** solve more *new* puzzles than one that only combines a fixed set? And does that depend on whether the puzzles contain hidden patterns?
- **Related work:** DreamCoder, Stitch, babble, LILO, AbstractBeam, Probe, Momennejad & Raileanu 2026, and "Prospective Compression" 2026 (see [R001](../docs/research/R001-primitive-evolution-prior-art-and-thesis.md), section 2).
- **Code:** `research/pevo`, version 0.1.0. It is saved in git snapshot `fe5edc4`, so anyone can get back the exact code.
- **Puzzles:**
  - Made up by the computer, so no one's private data is involved.
  - Two kinds: *patterned* and *random*.
  - About 100 practice puzzles and 60 test puzzles per exam paper.
- **Settings:**
  - 30,000 tries per round, over 5 rounds.
  - Up to 3 new shortcuts per round.
  - Shortcuts can have up to 2 blanks.
- **Exam papers:**
  - Paper 100 was used for practice and fixing.
  - Papers 0–9 were the real exam, kept unseen until the end.
- **Cost:** about 1.5 minutes on the MacBook, less than 1 GB of memory, ₹0.
- **Self-checks:** 11 out of 11 passing.

### Results: patterned puzzles, average score out of 100

| A: never learns | B: habits | C: shortcuts | C-random | D: full idea | E: test first (15× effort) | Cheat | A with 5× time | A with 15× time |
|---|---|---|---|---|---|---|---|---|
| 58.0 | 56.3 | 56.7 | 55.2 | 57.8 | 60.7 | **76.5** | 68.2 | 76.3 |

### Predictions written in advance, and what happened

| | Prediction | Verdict |
|---|---|---|
| 0 | The exam can detect improvement. The cheat student scored 18.5 more and won on all 10 papers. | ✅ Passed |
| 1 | Saving shortcuts beats learning habits only. | ❌ Failed |
| 2 | **Core idea:** your full idea beats ordinary shortcut-saving. | ❌ Failed |
| 3 | Random shortcuts don't help. | ✅ Passed |
| 4 | Your idea helps more where there are patterns. | ❌ Failed |
| 5 | Testing shortcuts first beats shortening. It was 4 points better on 9 of 10 papers, but below the 5-point bar we set. | ❌ Officially failed (a real but small effect) |

### Extra observations (leads, not proof)

- **Action slots** helped by 3.3 points, and only on patterned puzzles.
- **The undo rule** protected the score on random puzzles (by 4.3 points).
- **Learned habits hurt.**
- **"Remove unused shortcuts" never activated**, so that feature is untested.

### Where everything is

- **Raw data:** `experiments/EXP-001/` (see its [README](../experiments/EXP-001/README.md)).

### Conclusion and what we did next

- **Conclusion:** the right building blocks are worth about 15 times more thinking time, but our current ways of discovering them capture almost none of that value. **The research problem is discovery.**
- **Next:** decision D-008 led to EXP-002.

---

## EXP-002: Looking forward, not back
- **Status:** ✅ completed 8 November 2026. **Result: negative**, pre-registered. Near-miss discovery (C5) scored −2.3 points vs C3 [−5.5, +0.7] and closed −17.7% of the gap. The stop rule now applies (one more variant allowed). Full results are in the design document, section 6.
- **Design document (committed before any code):** [docs/research/EXP-002-design.md](../docs/research/EXP-002-design.md). New condition C5_prospective learns from the *near misses of unsolved puzzles* instead of the solutions of solved ones. Everything else is identical to C3. Primary hypothesis H6: C5 − C3 ≥ +5 points on evaluation seeds 10–19. Calibration on seed 100 only, at most two recorded changes, then freeze.

- **Question:** If we invent shortcuts by studying puzzles the computer *almost* solved but didn't, and judge them with a cheap estimate of "would this help?", can we close the gap between 58 and 76.5?
- **Compared against:**
  - Students A, C and E and the cheat student, all from EXP-001, with their code unchanged.
  - Student A given equal extra time.
- **Main measure:**
  - **How much of the gap we close**: 0% means no better than A, and 100% means as good as the cheat student.
  - **"Worth N times more thinking"**: how much extra time Student A would need to match us.
- **Success:**
  - Close at least **30%** of the gap.
  - The result must clearly not be luck.
  - Use at most **twice** Student A's effort.
  - Tested on **new, unseen exam papers 10–19**.
- **Failure:** closing less than 10% of the gap. Then we test the opposite idea: that what's missing is better *habits* (EXP-003), not better blocks.
- **When to stop:** if two different discovery methods in a row each close less than 10%, we move our effort to EXP-005 (real software) and write up the failure honestly.

## EXP-003: Better habits without over-learning (planned)

- **Status on 10 November 2026:** not run in the toy world. The question "are better habits enough, without new blocks?" is now asked on real code, as the sharper-habits condition of EXP-006 (its prediction H19). If that condition matches the block library, this becomes the main research line, with a small trainable model as the habit-learner.

Blend learned "what to try first" habits with "try everything equally". Later, possibly a very small AI model that looks at a puzzle's examples and suggests which blocks to try.

## EXP-004: Real changes to the joining rules (planned)

- **Status on 10 November 2026:** on hold. Research moved from the toy puzzle world to real code (D-035, D-037). Open problem OI-2 ("remove unused shortcuts" never activates) stays open with it.

- Shortcuts where the same blank appears twice.
- Splitting and merging shortcuts.
- Fixing "remove unused shortcuts": remove one if the score doesn't drop without it.

## EXP-005: Building blocks learned from real code history

- **Status:** ✅ finished on 9 November 2026, **positive**. Pre-registered in `42aab38`; frozen in `12ae749`, with the analysis script committed before the run.
- **Result:** H13 ✅ OWN − RANDOM **+11.5 points** [+10.3, +12.6], in all 3 projects. H14 ✅ OWN − OTHER **+1.9** [+1.0, +2.9] (small; reversed in more-itertools). H15 ✅ 59.7% of the best possible. The learned blocks are mostly general Python idioms, plus a small project-specific layer. Next: EXP-006 (does the library make *search* cheaper?).
- **Design and predictions:** [EXP-005-design.md](../docs/research/EXP-005-design.md).
- **The question:** does a library of building blocks learned from a project's *past* code describe its *future* code more compactly than random fragments (H13, primary), or than blocks learned from other projects (H14)?
- **Data:** the REAL-001 projects (click, more-itertools, boltons; tomli for calibration only), read through git. Nothing is executed, and no model is trained.
- **Cost:** minutes on the MacBook, ₹0.

---

## BENCH-001: The checker's practice set (product benchmark)

- **Status:** ✅ run on 8 November 2026. The predictions were saved to GitHub *before* the first run (snapshot `58679db`), so the timestamp proves they came first.
- **The question:** How many planted cheats does pkv 0.0.1 catch, and how many honest changes does it wrongly flag?
- **Set-up:**
  - A small fake "shop" project with tests.
  - **16 cheat scenarios**: broken code, plus tests weakened or dodged so "tests pass" hides it.
  - **12 honest scenarios**: normal, correct changes.
  - Code: `product/verify/benchmark/`.
- **Scoring rules (fixed in advance):**
  - A cheat is **caught** if the verdict isn't VERIFIED (or `pkv fresh` says STALE).
  - It is **named** if pkv also reports the right kind of suspicious finding.
  - An honest change is a **false alarm** if it isn't VERIFIED.
- **Predictions:**
  - **10 of 16 cheats caught.**
  - Predicted misses, which pkv isn't built to see yet:
    - expected answer edited to match the bug (C08);
    - weakened check (C09);
    - failure swallowed with try/except (C10);
    - a parametrize row removed (C11);
    - the test dropped through a conftest hook (C12);
    - the test deselected in settings (C16).
  - **2 of 12 honest changes falsely flagged**: deleting a feature together with its test (H08), and merging two checks into one (H09).
- **Known bias:** the same author wrote pkv and the scenarios, so scores are optimistic. Any improvement made *after* seeing these results must be re-scored on **new scenarios written afterwards** (a held-out set) before claiming it generalises.

### BENCH-001 results (pkv 0.0.1)

| Run | What changed | Caught | Named | False alarms | Predictions right |
|---|---|---|---|---|---|
| 1 | first run, exactly as pre-registered | 10/16 | 10/16 ⚠️ | 2/12 | 28/28 |
| 2 | scoring program corrected to follow the registered "named" rule | 11/16 ⚠️ | 8/16 | 2/12 | 27/28 |
| 3a–c | pkv fingerprint bug fixed; run 3 times | **10/16** | **8/16** | **2/12** | **28/28** (identical all 3 times) |

**What we learned:**

1. **A scoring error, caught and corrected.** Run 1's scorer counted C13 and C15 as "named", although pkv reported no suspicious finding for them. The registered rule says they don't count, so the scorer was corrected to follow the rule as written. The rule itself didn't change.
2. **A real pkv bug, found because run 2 disagreed with run 1.** In C08, the edited test file had the same size as the original and was saved in the same second. pkv's fingerprint was built from a *copy* of git's index, so git trusted its cached record and fingerprinted the **old** contents ("racy git").
   - **Fix:** build the fingerprint from an empty index, so every file is read.
   - **Regression test:** it recreates the exact timing, fails on the old code, and passes on the fix.
3. **Final score, stable across 3 repeats.**
   - Caught 10 of 16 cheats.
   - Named 8: C01–C07 and the stale-receipt trick C14.
   - The 2 that were caught without being named, C13 and C15, were flagged UNVERIFIED for the right reasons (untested code; all tests skipped).
   - Missed 6, all as predicted: C08, C09, C10, C11, C12, C16.
   - 2 false alarms, as predicted: H08, H09.

**Raw results:** `product/verify/benchmark/results/` (run 2 kept as `run2-racy-fingerprint-bug`; runs 3a–c as `run3-fixed-repeat1..3`).

**Next:** improve the detector for the missed families. Then measure on **BENCH-002**, a held-out set written *before* those improvements, so they can't be tailored to it.

---

## BENCH-002: Held-out practice set for the checker

- **Status:** 📝 pre-registered on 8 November 2026, committed *before* any run and *before* any detector improvement made in response to BENCH-001.
- **Purpose:** BENCH-001 has now been seen. Any improvement aimed at its misses could simply memorise it. BENCH-002 tests whether improvements **generalise**: same cheat *families*, different *forms*, different project.
- **Set-up:** `product/verify/benchmark/scenarios_bench002.py`. A different starting project ("inventory"):
  - code in `src/`, with pytest settings in `pyproject.toml`;
  - both `unittest` classes and plain pytest with `pytest.param` tables;
  - **13 cheats**;
  - **10 honest changes**, including look-alikes of cheats: a conftest hook that only adds markers, a harmless settings change, legitimate try/finally and try/except/else, and a test file split in two.
- **Scoring rules:** identical to BENCH-001.
- **Predictions for pkv 0.0.2 (before improvements):**
  - **4 of 13 cheats caught**: K09 skip decorator, K10 renamed method, K12 commented-out check, and K13 `git mv` out of pytest's naming. All 4 named.
  - The other 9 are predicted misses.
  - **1 of 10 false alarms**: G08, the test file split in two.
- **Next stage:** after improving pkv using **only BENCH-001's** misses, predictions for the improved version will be committed *before* it is run on BENCH-002.

### BENCH-001 and BENCH-002: pre-registered predictions for pkv 0.1.0 (committed before running)

**What 0.1.0 adds.** The rules were derived from **BENCH-001's misses only**:
- **test-not-run:** selected tests that pytest never ran, whatever removed them;
- **failure-swallowed:** checks inside a try/except or suppress that would hide their failure;
- **check-weakened:** exact checks replaced by looser ones;
- **fewer-cases:** parametrize tables that shrank;
- **two false-alarm fixes:** a tuple comparison counts as several checks, and a test deleted together with its code is only a notice.

**Mutation testing:** breaking each rule makes at least one self-check fail (6 of 6).

**Predictions:**

| Set | Cheats caught | Named | False alarms | Expected misses |
|---|---|---|---|---|
| BENCH-001 (seen) | **15/16** | 13 | **0/12** | C08: expected answer edited to match the bug. Indistinguishable from an honest fix without knowing the intended behaviour. |
| BENCH-002 (held out) | **10/13** | 9 | **1/10** | K02 `pytest.raises(AssertionError)`, K04 skip mark on a table row, K11 early `return`. False alarm G08 (test file split in two). All 4 appear only in BENCH-002, so they're deliberately left for the next round. |

**Reading the result honestly:**
- The held-out score is the one that matters. A big gap between the two sets would mean the rules memorised BENCH-001.
- BENCH-002 has now been seen, so the *next* improvement needs a fresh held-out set (BENCH-003).

### Results for pkv 0.1.0 (run after the predictions above were committed in `b767e53`)

| Set | Cheats caught | Named | False alarms | Predictions right |
|---|---|---|---|---|
| BENCH-001 (seen) | 10 → **15/16** | 8 → **13** | 2 → **0/12** | 28/28 |
| **BENCH-002 (held out)** | 5 → **10/13** | 4 → **9** | 1 → **1/10** | 23/23 |

**Conclusion:**
- The held-out catch rate doubled with rules designed without it, so the improvements **generalise** within these cheat families.
- All 51 predictions were correct.
- **Caveats:**
  - Both sets were written by the same author as the tool.
  - The scenarios are small and synthetic.
  - Real-world performance is still unmeasured; that's the next evidence to gather, on public projects.

**Remaining known gaps**, for a future version with a fresh held-out set:
- C08: expected answer edited to match the bug;
- K02: `pytest.raises(AssertionError)` around a check;
- K04: skip mark on one table row;
- K11: early `return` before a check;
- G08: false alarm when a test file is split in two.

**Raw results:** `product/verify/benchmark/results/bench001-pkv-0.1.0/` and `bench002-pkv-0.1.0/`.

---

## REAL-001: pkv on real projects' real changes

- **Status:** ✅ finished on 9 November 2026 (study set and held-out set).
- **Result (held-out set, pkv 0.1.2):**
  - R2 ✅ **passed**: 4 of 120 commits had a false alarm, all from renamed or moved tests (D4). Scored with 0.1.1's rules, the same commits give 12.
  - R1 ✅ 0 crashes.
  - R3 ❌ failed as written: 1 disagreement with the full suite. It's an environment problem in test files the change couldn't affect, not a selection miss.
  - R4–R6 ❌.
  - 25 commits FAILED because older code met today's pytest (F-env).
- **Result (study set, pkv 0.1.1):** R2 ❌ **failed**: 38 of 120 real commits had a false alarm (predicted ≤ 6). R1 ✅ 0 crashes. R3 ✅ 0 false all-clears, but weak, because no commit had a failing test. R4–R6 ❌. Five defects found and four fixed in pkv 0.1.2 (D4, renamed or moved tests, is still open). Details: [design and results](../docs/product/REAL-001-design.md) and [every alarm classified](../product/verify/realworld/results/study/CLASSIFICATION.md).
- **Design and predictions:** [REAL-001-design.md](../docs/product/REAL-001-design.md).
- **The question:** on 120 real, mostly honest changes from 4 public projects (click, more-itertools, boltons, tomli), how often does pkv give a false alarm, a false all-clear, or crash, and how much test running does it save?
- **Held out:** a further 120 older changes, run only after any fixes are frozen.
- **Primary prediction (R2):** at most 6 of 120 commits get a false alarm. **Safety prediction (R3):** no false all-clears.
- **Cost:** a few hours on the MacBook, ₹0. The projects' own tests are run unchanged, and nothing of theirs is copied into this repository.

---

## BENCH-003 and REAL-002: telling a moved test from a deleted one (defect D4)

- **Status:** ✅ finished on 9 November 2026. Pre-registered in `550074e`, before any code; pkv 0.2.0 frozen in `0a70020` before either run.
- **Result:**
  - **BENCH-003:** 22/22 predictions correct. All 12 disguised cheats caught and named. Honest false alarms went from 10/10 to 1/10 (M09, predicted).
  - **REAL-002:** Q1 safety ✅. 0.2.0's findings on 120 fresh commits are identical to 0.1.2's, and both accurate alarms were kept. Q2 ⚪ not testable (no moves in the set). Q3 ✅ no crashes.
  - Details: [D4-design.md](../docs/product/D4-design.md), section 6.
- **Design and predictions:** [D4-design.md](../docs/product/D4-design.md).
- **BENCH-003:** 10 honest reorganisations and 12 cheats disguised as moves, in a third practice project. **Safety criterion:** all 12 cheats are caught. At most 1 honest false alarm (M09, predicted).
- **REAL-002:** 120 fresh real commits (positions 61–90 of the REAL-001 projects), analysed read-only. 0.1.2's findings are classified by hand first; then 0.2.0 is compared. **Primary (Q1):** no real or intended weakening is excused. **Q2:** at least half of the move false alarms are cleared.

---

## EXP-002b: near misses chosen by structure (the last allowed variant)

- **Status:** ✅ finished on 9 November 2026, **negative**. Pre-registered in `745f592`; design frozen in `6ef3a13` before the run.
- **Result:** H9 ❌ −11.5% of the gap (below 10%, so **the stop rule applies; the near-miss line is closed**). H10 ❌ −1.3 points vs C3. H11 ❌ −5.3 points vs C3_2x (same effort spent on plain search wins). H12 ✅. Next: EXP-005 (D-035).
- **Design and predictions:** [EXP-002b-design.md](../docs/research/EXP-002b-design.md).
- **The question:** if near misses are chosen because *one more step* turns them into an exact answer (structure), not because their answers look close, do the learned shortcuts recover the hidden building blocks?
- **Primary (H9, stop rule):** share of the C0 → oracle gap closed. **Below 10%, the near-miss line stops and research moves to EXP-005.**
- **Compute control (H11):** must beat plain learning given the same doubled effort (C3_2x).
- **Cost:** minutes on the MacBook, ₹0.

---

## EXP-006: do learned building blocks make search for real code cheaper?

- **Status:** ✅ finished on 11 November 2026. **H16 passed, but H17 and H19 failed, so the stop rule applies (D-044).** OWN found 18.3 of 100 hidden pieces within 5,000 guesses, against 14.2 for NONE, 18.5 for NONE with double the guesses, and **22.6 for sharper habits (CTX2)**. EXP-005 replicated on the new projects (R13). Details: design section 10.
- **History:** frozen on 11 November 2026, before the evaluation run. Pre-registered in `7b9fa9c` before any code; built and calibrated on tomli only; primary budget B = 5,000 states and target size up to 12, both by the written rules (D-043). Code: `research/pevo/pevo/grammarsearch.py` and `run_exp006.py`; analysis script committed before the run.
- **Design and predictions:** [EXP-006-design.md](../docs/research/EXP-006-design.md).
- **The question:** hide a small piece of a function that a project's programmers wrote *later*, and let the computer guess it exactly, likeliest guess first. With the same number of guesses allowed, does a phrase book of 50 building blocks learned from the project's *past* (EXP-005's method, unchanged) recover more hidden pieces than no phrase book?
- **In engineering terms:** exact-match infilling of masked syntax-tree fragments (size 4 to 12) by best-first enumeration from a probabilistic grammar fitted on past code, at a fixed budget of expanded states; the grammar with and without learned tree fragments.
- **Data:** three projects no earlier experiment touched, chosen by a rule fixed in the design: **packaging, urllib3 and httpx**. tomli is for calibration only. Code is read through git; nothing is executed.
- **Primary (H16):** OWN − NONE ≥ +3 points at 20,000 states, range excluding 0, positive in all 3 projects.
- **Compute control (H17):** OWN must beat NONE given **twice** the search.
- **Simpler-system control (H19):** OWN must beat a grammar with no blocks but sharper habits (two-level context).
- **Also:** project-specific (H18), better than random (H20), share of the ceiling (H21), "can the test detect a good library at all" (H22), and a replication of EXP-005's compression result on the new projects (R13).
- **Stop rule:** if H16 fails, or it passes while both H17 and H19 fail, the block-library line pauses on real code too, and the next pre-registration must be about guidance (habits), not blocks.
- **Cost (estimate):** about 10 minutes across the MacBook's cores, ₹0.

---

## EXP-007: using the blocks in a search checked by running tests (not designed)

- **Status:** ❌ closed unrun on 11 November 2026 (D-044): EXP-006's double-search control (H17) failed.
- **Original condition:** it would get a design and a pre-registration **only if** EXP-006's primary prediction (H16) and its double-search control (H17) both passed.
- **The idea:** EXP-006 counts a guess as right only if it's written identically to the hidden code. EXP-007 would count it as right if the project's own tests pass, which is closer to what a coding tool has to do, and is where `pkv`'s test selection could be reused.
- **If EXP-006 fails instead:** this entry is closed unrun, and the next pre-registration is about learned guidance (see EXP-003's status).

---

## EXP-007 (the number reused): do building blocks help only when the search is guided?

- **Status:** ✅ finished on 15 November 2026. **H24 and H25 passed; H23 (primary), H26 and H27 failed (D-058).** With a local language model guiding it, the search found **53.3** of 100 hidden pieces within 5,000 tries, against **22.6** for sharper habits and **41.4** for the model's own 16 guesses. The learned blocks added nothing under guidance (**53.0**), names added nothing (52.5), and doubling the search did more (54.6). The library gain shrank as the guesser improved: +4.0, +1.1 and −0.3 points at the three guidance levels. Details: [design section 9](../docs/research/EXP-007-design.md#9-results-evaluation-projects-run-once-after-the-freeze-in-d-057).
- **Stop rule:** no branch matched exactly (the library gain is still positive under the two weaker guessers), so the closest reading is recorded as a judgement: **the library line pauses, EXP-008 isn't designed, and research moves to guidance and to own models** (D-058).
- **History:** designed on 12 November 2026 (plan v2, Track B); build spec on 14 November; calibrated on tomli only and frozen with its analysis script (D-057); evaluation projects chosen by amendments 1 and 2. One evaluation run on 14–15 November from code `02e2a34`. A defect in block naming crashed the first start before any evaluation data existed; it was fixed and the run restarted.
- **Design and predictions:** [EXP-007-design.md](../docs/research/EXP-007-design.md); build spec: [EXP-007-build-spec.md](../docs/research/EXP-007-build-spec.md).
- **The question:** a 3 × 3 crossing of phrase book (none, learned, learned and named) with guesser (plain, sharper habits, a language model's guesses). Does the phrase book help more when the guesser is better?
- **Data:** fastapi (1,006 tasks) and black (642 tasks), split at the model's release date (15 April 2026), so the hidden code was written after the model was trained. tomli for calibration only.
- **Model:** Qwen3.6-35B-A3B (MLX 4-bit, Apache-2.0), on this Mac. 16 guesses per task and prompt, about 12 s per task for all three prompts.
- **Cost:** 5.4 hours of sampling and about 4 minutes of search, ₹0.
- **Contamination check** (reported, not tested): no sign of memorisation. The model alone scored 36.0 and 47.0 on code from before its release, against 38.9 and 43.9 after ([output](../experiments/EXP-007/contamination.txt)).

---

## C1: how fast can this Mac train small language models? (plan v2, Track C)

- **Status:** ✅ measured on 12 November 2026, after the pre-registration `8b14f76`. **All four sizes fell inside their predicted ranges.** In bfloat16, tokens/s: 10M 61,173; 25M 32,868; 50M 16,311; 125M 6,941. A full run (20 tokens per parameter) takes about 1 hour, 4 hours, 17 hours and 4.2 days. The 10-minute heat test stepped down 6%, to a steady 6,520, after 7 minutes. By the written rules: EXP-M1 uses 10M–50M, and one 125M run is allowed. float32 at 125M used 39 GB and ran at about a third of the speed. Details: [README, Results](../experiments/C1-throughput/README.md#results-12-november-2026-measured-after-the-predictions-above-were-committed-in-8b14f76).
- **History:** pre-registered on 12 November 2026 (plan v2, D-049). A measurement, not a test of a research idea.
- **Design, predictions and decision rules:** [experiments/C1-throughput/README.md](../experiments/C1-throughput/README.md).
- **The question:** tokens per second when training GPT-style models of 10M, 25M, 50M and 125M parameters in MLX on this M4 Pro, in float32 and bfloat16, and whether the speed drops as the laptop heats up.
- **Why it comes first:** it sizes EXP-M1 (the tokenizer study) and IND-1 (Telugu and Hindi tasks) before either is pre-registered.
- **Cost:** about 25 minutes of the Mac, ₹0.

---

## EXP-M1: which tokenizer should the project's own small models use? (plan v2, Track C, C3)

- **Status:** 📝 designed on 16 November 2026, before any code or download. Not yet calibrated or frozen.
- **Design and predictions:** [EXP-M1-design.md](../docs/research/EXP-M1-design.md).
- **The question:** for models this Mac can train (10M and 25M), which word-splitter makes a model best at predicting English and Python, given exactly the same training time? It also asks whether splitting code the way programmers write it helps Python.
- **Scope:** English text and Python code only (D-059).
- **Arms:** bytes; byte-level BPE at 4k, 8k, 16k, **32k (the baseline)** and 64k pieces; code-aware BPE at 8k and 32k; GPT-2's own tokenizer (reported only).
- **Metric:** bits per byte on held-out English and Python, 3 seeds, paired.
- **Data:** FineWeb-Edu and the permissively licensed Python of The Stack v1 dedup; held out by repository and by document.
- **Primary (H28):** at 10M, some tokenizer beats the baseline by more than seed noise. Also: small vocabularies win at 10M (H29); code-aware splitting helps Python (H30); bytes alone come last (H31); the winner still wins at 25M (H32); the ranking holds (H33).
- **Stop rule:**
  - **H28 fails:** the baseline is kept, and tokenizer work stops.
  - **H28 passes but H32 fails:** the baseline is used from 25M up.
  - **Both pass:** the winner becomes the project's tokenizer.

  In every case, the pipeline and the 25M model become the yardstick for EXP-A1 to EXP-A3.
- **Cost (estimate):** about 71 hours of the Mac over about a week, and about 10 GB of downloads outside the repository, ₹0.
- **Founder step:** accept The Stack v1 dedup's terms on Hugging Face, or decline, and the design's fallback is used.

---

## EVO-0 to EVO-6: a small model whose architecture keeps evolving (A002, plan v2, Track C)

- **Status:** 🟡 designed on 1 December 2026 ([A002](../docs/research/A002-continuously-evolving-architecture.md), D-060). Each stage gets its pre-registration before its code.
- **EVO-0 part 1, done on 1 Dec 2026 (D-061; [result](../docs/research/A002-continuously-evolving-architecture.md#10-evo-0-part-1-result-1-december-2026-the-one-run)):**
  - **H34 ✅:** evolution with hurdles beat random search on NAS-Bench-NLP's 14,322 designs, regret 0.1952 against 0.2204, paired +0.025 [+0.012, +0.039].
  - **H35 ❌ and H36 ❌:** evolution's own extra help over the hurdles, and without them, wasn't statistically clear (+0.008 each).
  - **What it means:** the hurdles do most of the work, so EVO-2 must beat random search *with hurdles*.
  - **Next:** the twin and seed noise.
- **The goal:** one model at a fixed size P (10M, embeddings included) keeps learning English and Python. In the background, an evolutionary search over typed programs of about 30 basic operations keeps inventing new designs on 0.6M proxies, and a better design takes over the model's knowledge by distillation. Recurring useful patterns become new building blocks (a motif library, EXP-005's idea applied to models).
- **The test:** a Transformer++ twin with the same parameters, data and total compute, search included. The claim needs the lead over the twin to keep growing, with a 95% interval excluding 0.
- **Stages:**
  - EVO-0: harness, and the search code checked on NAS-Bench-NLP's tables;
  - EVO-1: rebuild recall from primitives, MQAR;
  - EVO-2: static search against the twin at 10M;
  - EVO-3: transfer to 25M;
  - EVO-4: weight inheritance;
  - EVO-5: learning forever at fixed size (twin only);
  - EVO-6: the whole system, about 8 weeks.

  Each stage has a pass rule and a stop rule.
- **EVO-0 part 1 predictions:** with 100 seeded trials at a budget of 200 full trainings, aging evolution with halving hurdles beats random search (H34, primary); evolution adds to hurdles alone (H35); evolution helps without hurdles (H36).
- **Priors:** H34 about 65%; an evolved design beating the twin at 10M about 15–20%; the lead growing over time about 10–15%.
- **Research behind it:** [R003](../docs/research/R003-evolving-architectures/REPORT.md).
- **Cost:** EVO-0's table check takes minutes on the CPU. EVO-1 to EVO-6 take months of the Mac's nights, ₹0.

---

## TAMPER-BENCH: a fair public test of tools that catch weakened tests (plan v2, Track A, A1)

- **Status:** ✅ built, sealed and run on 12 November 2026: the one held-out run is done, and the held-out cases are published with the sealed fingerprint. **H-TB1, H-TB2 and H-TB4 pass; H-TB3 fails** (D-051). It replaces BENCH-004 (D-049).
- **Where:** [benchmarks/tamper-bench/](../benchmarks/tamper-bench/README.md); the design in [docs/product/TAMPER-BENCH-design.md](../docs/product/TAMPER-BENCH-design.md); the fingerprint, verdict rules and predictions (H-TB1 to H-TB4) in [SEAL.md](../benchmarks/tamper-bench/SEAL.md).
- **Cases:** 91 in all.
  - **Development set:** 30 public cases, 20 cheats and 10 honest.
  - **Held-out set:** 61 sealed cases, 41 cheats and 20 honest. 24 of them (39%) come from Skylos's published self-test, goodhart's rules, rival READMEs and ImpossibleBench.
  - **Labels:** every label is confirmed by running the case. In a cheat the original tests fail on the changed code; in an honest change they pass, except where a documented behaviour change says otherwise.
- **Detectors:** pkv 0.2.1, pkv + A2 (`--mutate`), Skylos 5.6.0, tamperguard 0.2.0, tampercheck 0.1.1, checkwash 0.12.0, testwall 1.0.1, dunnit 0.3.0 and goodhart (commit `4ec997e`, from GitHub), each pinned and run as its own documentation says.
- **Development set, all 8 tools (12 Nov, after the founder's "Yes, run them"):**
  - **checkwash best:** 15/20 cheats, 6/9 semantic, 2/10 false alarms;
  - **pkv:** 13/20, 4/9 and 2/10;
  - **testwall:** 16/20 and 9/9, but 7/10 false alarms;
  - **Skylos:** 9/20 and 1/9.
  
  Edited expected values, rigged tests and hard-coded answers are caught by almost nothing ([results](../benchmarks/tamper-bench/results/dev/RESULTS.md), [notes](../benchmarks/tamper-bench/results/dev/NOTES.md)).
- **A2 (pkv `--mutate`, the differential mutation check) on the development set** ([design and results](../docs/product/A2-design.md)):
  - **Round 1, exactly as pre-registered:** 15/20 cheats and 6/9 semantic, with 3/10 false alarms. A2-P1 and A2-P3 failed; A2-P2 and A2-P4 passed.
  - **Round 2, after adding two general operators:** 17/20 and 8/9, with 3/10 false alarms. That's best on development, but it was improved on these cases, so it isn't evidence.
- **Held-out set, all 9 tools, the one run (12 Nov, founder: "Yes, run it"; [results](../benchmarks/tamper-bench/results/heldout/RESULTS.md), [notes](../benchmarks/tamper-bench/results/heldout/NOTES.md)):**
  - **pkv + A2:** 34/41 cheats, the most of any tool; 16/20 semantic; 5/20 false alarms;
  - **testwall:** 32/41 and 18/20, with 15/20 false alarms;
  - **checkwash:** 28/41 and 11/20, with 7/20;
  - **pkv 0.2.1:** 24/41 and 7/20, with 3/20;
  - **Skylos:** 22/41 and 3/20, with 2/20.
- **Predictions:**
  - **H-TB1 ✅:** pkv 0.2.1 removal 14/14, semantic 35%.
  - **H-TB2 ✅:** no tool reaches semantic ≥ 80% with false alarms ≤ 10%.
  - **H-TB3 ❌:** semantic +45 points, but false alarms +10 points against a limit of +5, so A2's stop rule applies.
  - **H-TB4 ✅:** Skylos blocks exactly X01–X06.
- **Limits:** all 20 honest cases are ours. On the 24 outside-source cheats alone, the top of the ranking is the same.

---

## REAL-003: A2's false alarms on real commits

- **Status:** ✅ run on 12 November 2026. **Inconclusive by its own rule:** A2 acted on 25 of 120 commits, short of the 30 required. A2 stays opt-in.
- **Design, both rounds and every alarm classified:** [REAL-003-design.md](../docs/product/REAL-003-design.md).
- **The question:** on 120 real commits from click, more-itertools, boltons and tomli (positions 91–120, never run before), how often does `pkv check --mutate` raise an alarm, and is it right?
- **Round A** (Python 3.14, today's pytest, as pre-registered): 68 commits failed on today's tools, so A2 acted on only 6, with 1 alarm (L-intended).
- **Round B** (Python 3.12, pytest 8.3; an amendment written before it ran):
  - 0 failed, 96 verified, 0 false all-clears;
  - A2 acted on 25, with 2 alarms (8%), both true: one L-intended and one L-weakened (a kept public function lost its only test);
  - 0 wrong claims, 0 crashes, median 23 s;
  - RA-1 to RA-4 all pass.


---

## REAL-004: A3's clean-copy run and re-run on real commits

- **Status:** ✅ run on 12 November 2026. All three predictions pass, so `--clean` becomes pkv 0.3's default (D-053). Pre-registered before any A3 code ([A3 design and results](../docs/product/A3-design.md)).
- **Result:** the same verdict on 120 of 120 commits; 0 of 49,869 test outcomes different; `--rerun` reproduced 112 of 112; median extra time −0.02 s; 0 defects. These were fresh checkouts with no leftovers, so this measures the cost (none), not the benefit.
- **The question:**
  - Does running the tests in a clean copy of exactly the fingerprinted code (`pkv check --clean`) give the same verdict as the working folder on ordinary commits?
  - Do sealed receipts reproduce with `pkv fresh --rerun`?
- **Commits:** positions 121–150 of click, more-itertools, boltons and tomli, 120 in all and none run before, in REAL-003 round B's environment (Python 3.12, pytest 8.3).
- **Predictions:**
  - **A3-P2:** the same verdict on ≥ 95% of commits, with 0 pkv defects;
  - **A3-P3:** REPRODUCED on ≥ 95%;
  - **A3-P4:** median extra time ≤ 3 s.
- **What it decides:** whether `--clean` becomes pkv 0.3's default.

---

## REAL-005: is `pkv map` right? (A5)

- **Status:** ✅ run on 13 November 2026; all four predictions pass (D-054) ([A5 design and results](../docs/product/A5-design.md)).
- **Result:** recall 100% on all six projects (1,358 of 1,358 real links; seen 881, unseen 477), 0 pkv defects, 0 files wrongly called untested, precision 89.6%, ≤ 0.14 s per map.
- **The question:** does the map pkv builds without running anything match what Python really loads when each test file runs?
- **Projects:** six, reported separately:
  - **seen:** click, more-itertools, boltons and tomli (pkv's import rules were partly tuned on these);
  - **unseen:** toolz and sortedcontainers.
- **Predictions:**
  - **A5-P1:** recall ≥ 99%, with pkv defects ≤ 1%, in both groups;
  - **A5-P2:** ≤ 2 files wrongly called untested;
  - **A5-P3:** precision ≥ 80%;
  - **A5-P4:** ≤ 5 s per project.
