# Project state: read this first

**Last updated:** 1 December 2026 · **Stage:** week 1 of [plan v2](PLAN-v2.md), approved on 12 November 2026 (D-049), which replaces the original [90-day roadmap](ROADMAP.md) from day 5 onward.

This file says where everything stands right now, so anyone (you, or a new Claude session) can continue without guessing. Words are explained in the [Glossary](../docs/GLOSSARY.md). To learn every idea from zero, use the [course](../docs/LEARN.md) (38 lessons).

## Where the project lives

- **On this Mac:** `/Volumes/projects/hope/parinamakramam`. Restored from GitHub on 10 November 2026 after the folder was found empty; every check passed on the restored copy (D-038).
- **Online:** https://github.com/broly18814/parinamakramam
  - **Public** since 8 November 2026 (D-026); it's the only repository in the account.
  - Turned on: secret scanning, push protection, and private vulnerability reporting.
  - This project always uploads as `broly18814`. The Mac's default GitHub account is unchanged.
- **Backup of the 14 deleted repositories: missing.** It was at `/Volumes/projects/hope/github-backup-broly18814-2026-11-08` (D-020, D-021) and was never uploaded anywhere. On 10 November 2026 that folder was gone, deleted through the Trash (D-038, D-041, open problem OI-15).
- **Study copies of other people's projects** (read-only, never uploaded): `/Volumes/projects/hope/work/exp006/src`.
- **Every upload is checked automatically:**
  - lint and strict types;
  - tests on Python 3.10, 3.11, 3.12, 3.13 and 3.14;
  - both practice sets as a regression gate;
  - pkv checking its own change.
- **Run the same checks locally:** `scripts/check-all.sh`.

## Done so far

### Research
- **EXP-007 (completed, 15 Nov; the library line pauses, D-058):** a language model on this Mac, guiding the search, lifted it from 23 to **53** hidden pieces found out of 100, and the search beat the model's own 16 guesses (41). But the learned phrase book added **nothing** under guidance (53.0), and its small gain shrank as the guesser got better. Tested on fastapi and black, on code written after the model was released ([design and results](../docs/research/EXP-007-design.md)).
- **Prior work** reviewed and a critique given ([R001](../docs/research/R001-primitive-evolution-prior-art-and-thesis.md)).
- **EXP-006 (completed; stop rule applies, D-044):** the phrase book made search a little cheaper (+4.1 of 100), but no more than doubling the search, and sharper habits with no phrase book did better (+8.4). The question was: does a phrase book of blocks learned from a project's past let a search *find* its future code with fewer guesses? Tested on three projects nobody here has analysed (packaging, urllib3, httpx), against double the search and against sharper habits with no blocks ([design](../docs/research/EXP-006-design.md), D-039).
- **EXP-001 (completed):** the right building blocks are worth about 15× more thinking, but discovering them failed. The tidied code reproduces all 200 results exactly.
- **EXP-005 (completed, positive):** building blocks learned from real projects' past code compress their future code by 13.5%, against 1.9% for random fragments; 60% of the best possible. They're mostly general Python idioms, plus a small (+1.9-point) project-specific layer ([design and results](../docs/research/EXP-005-design.md)).
- **EXP-002b (completed, negative):** near misses chosen by structure closed −11.5% of the gap and lost to plain learning given the same doubled effort. **The near-miss line is closed (D-035)**; research moves to EXP-005.
- **EXP-002 (completed, negative):** learning from near misses was worse, −2.3 points vs C3, closing −17.7% of the gap. The stop rule now applies: one more variant at most ([design and results](../docs/research/EXP-002-design.md)).

### Product: Parinama Verify 0.2.1 ([guide](../product/verify/README.md))
- **Full check:**
  - picks the affected tests, with reasons;
  - runs them per sub-project, with secrets hidden;
  - fingerprints the code before and after;
  - detects 10 kinds of weakened tests, including the run-time "selected but never ran" check;
  - gives a one-verdict receipt;
  - `pkv fresh` detects stale receipts.
- **Measured on pre-registered practice sets** (every prediction correct; figures for 0.2.0, unchanged in 0.2.1):
  - BENCH-001: 15 of 16 cheats caught, 0 of 12 false alarms;
  - **BENCH-002 (held out): 10 of 13 caught, 0 of 10 false alarms** (0.1.0 had 1, a split test file);
  - BENCH-003 (cheats disguised as moved tests): 12 of 12 caught, 1 of 10 false alarms.
- **GitHub Action:** `product/verify/action.yml`. This repository uses it on itself.
- **The Action's own public repository** (D-045, D-046): [broly18814/parinama-verify-action](https://github.com/broly18814/parinama-verify-action), tag `v0.2.1` (commit `57ada48`). It downloads pkv 0.2.1 from PyPI and checks its fingerprint. The robot tests both the copy here and the published one on every upload. **Listed on GitHub's Marketplace** since 11 November 2026 ([Parinama Verify](https://github.com/marketplace/actions/parinama-verify); categories Testing and Continuous integration; D-047).
- **Releases:** `pkv-v0.2.0` (D-030), then `pkv-v0.2.1`, the first on PyPI (`pip install parinama-verify`), each with the wheel, the source archive and checksums.
- **Quality:**
  - 107 product self-checks and 47 research self-checks;
  - `mypy --strict` clean;
  - mutation-tested detection rules;
  - two real bugs found and fixed with regression tests: the "racy git" fingerprint bug, and a crash.

### Company habits
- **Standard project files:** [CHANGELOG](../CHANGELOG.md), [SECURITY](../SECURITY.md), [CONTRIBUTING](../CONTRIBUTING.md).
- **Versioning:** Semantic Versioning.
- **Pre-registration:** every experiment and benchmark is pre-registered and committed before it runs.
- **Plain language:** all documents, with a glossary, a course, and a technical appendix for specialists.
- **Git history:** shows only the founder as author.
- **Licence:** Apache License 2.0 ([LICENSE](../LICENSE), decision D-025). This closes open problem OI-5.

## The research idea as it now stands (D-042)

> With limited effort, new building blocks help when the problems contain recurring structure **and** the blocks are learned from a richer source of information than the system's own earlier attempts. Whether a library of blocks then does better than sharper habits over the original blocks is open. 💡 A hypothesis; EXP-006 tests the open part.

**Answered on 11 November 2026 for EXP-006's setting (D-044):** a library of blocks did not beat sharper habits; it gained no more than doubling the search would.

What each result leads to next is written down in advance: [R001, section 7.2](../docs/research/R001-primitive-evolution-prior-art-and-thesis.md).

## What we know (our own results)

- 🧪 In the toy puzzle world, the right building blocks are worth about 15× more search. **None** of backward-looking (EXP-001), output-similar near-miss (EXP-002) or structure-based near-miss (EXP-002b) discovery captures that value. At equal effort, more plain search (C3_2x) beat them all.
- 🧪 **On real code (EXP-005), learning from history works:** a project's past predicts the *shapes* of its future code (13.5% shorter vs 1.9% for chance). Most of it is general Python, so whether it helps a computer *write* code is untested (EXP-006).
- 🧪 On its practice sets, pkv catches most planted cheats with few false alarms, and its improvements generalised to a held-out set.
- 🧪 **On 120 real commits (REAL-001 study set), pkv 0.1.1 had false alarms on 38.** Four of the five causes are fixed in 0.1.2. **On 120 unseen commits (held-out), pkv 0.1.2 had false alarms on 4 (3%)**, all from renamed or moved tests; 0.1.1's rules give 12 on the same commits. No crashes and no selection misses. This holds on four small, well-maintained libraries only.

## Ideas still to test 💡

- **Better guidance beats more blocks** (from EXP-006): how much further can a better guesser go at equal effort? The next pre-registration (D-044).
- Programmers will use, and later pay for, an independent checker (P001).

## Open problems

- **OI-15:** the local backup of the 14 deleted repositories is gone for good: the disk's change log shows the folder was put in the Trash and deleted from it on 10 November (D-041). **GitHub can still restore the 14 repositories until about 6 February 2027** (Settings → Repositories → Deleted repositories); that is the founder's step. The two bundles of this project's pre-rewrite history can't be recovered.
- **OI-2:** "remove unused shortcuts" never activates (fix planned in EXP-004).
- **OI-3:** the undo rule keeps changes that make no difference.
- **OI-4:** read the original TRINITY and Stack Overflow sources before quoting them publicly.
- **OI-6:** pkv finds tests by pytest's default naming only, and can't trace code that reads data files by name.
- **OI-14:** pkv's Python module is called `pkv`, the same as an unrelated PyPI package (`pkv`, a key-value store). The two can't be installed together. Renaming the module would break existing use, so it waits for a 1.0 decision.
- **OI-13:** more equivalent check spellings for the move rule (for example `assertIsInstance` and `assert isinstance`). Found on seen data, so they need a fresh held-out set with real moves before they're added (D-029).
- **OI-11:** a cheap whole-suite load check (`pytest --collect-only`), so a receipt can say when test files outside the selection can't even load. Found in REAL-001's held-out set (tomli #58).
- **OI-12:** replay studies should install the test tools each commit was written for. In REAL-001, 25 old commits failed only because of today's pytest or a missing old test package.
- **OI-10:** finer test selection for libraries: follow `from package import name` to the module that defines `name`, so a change to one module doesn't select every test. REAL-001 measured a median of 100% of test files selected in three of four projects.
- **OI-8:** known pkv misses: an expected answer edited to match a bug; `pytest.raises(AssertionError)`; a skip mark on one table row; an early `return`. Known false alarms: tests merged into a table, or generalised while renamed (D4 handles plain moves since 0.2.0). Each needs a fresh held-out set (BENCH-004) before it's addressed.
- **OI-9:** the near-miss scan costs 11× CPU in pure Python. It matters only if the near-miss line continues.

## Top 5 risks

| Risk | How likely | How bad | What we do about it |
|---|---|---|---|
| AI tool makers build their own checker | High | High | Work with every AI tool, run inside CI, publish openly, move fast |
| Research eats all the time | Medium | High | Stop rules (EXP-002's is now active); about 60% product / 40% research |
| Toy-world results don't carry over | High | Medium | EXP-005 on real engineering records |
| Practice-set scores flatter pkv | Medium | High | Held-out sets; next, measure on real public projects |
| Too much for one person | High | High | Automation (CI, check-all script); one product only |

## The founder's brief: what is still unwritten

The founder restated the full brief on 10 November 2026. Checked against it, these deliverables don't exist yet as documents. They're listed in the order recommended for writing them.

| Deliverable in the brief | Status | Why this order |
|---|---|---|
| 18. Grants, compute credits and incubators in India | ✅ written: [F001](../docs/business/F001-grants-compute-and-incubators-india.md) (11 Nov) | Re-read every three months; deadlines and rules change. |
| 14. Own-model roadmap for the MacBook | not started | A small baseline model can be trained on this Mac at no cost, and later architecture work needs that baseline. |
| 8. Three discovery algorithms, compared in writing | partly | Four have been *tested* (EXP-001, 002, 002b, 005) but never set side by side with pseudocode and costs. |
| 9 and 11. Three architecture proposals, and how blocks could shape an architecture | not started | Better written after EXP-006, so they build on evidence about whether blocks help search at all. |
| 15. Languages: English, Telugu, Hindi | **English only.** Telugu and Hindi coding tasks (Track D) removed (D-056), and the model work too (D-059) | The founder's choice. The Telugu and Hindi licence readings stay in the dataset registry as a record. |
| 12. An automated research assistant | not started | The manual version (pre-register, run, analyse, self-check) is the specification; automate it once it has stopped changing. |
| 3 and 16. Full competitor and pricing table; three-part business model | partly | P001 covers the checker's competitors and a first view of earning. Prices should be re-read from official pages at the time a paid offer is designed (D-010). |
| 7. The full engine design document | partly | `research/pevo` implements a first version; the formal definitions are in R001's appendix. |

Done and current: 1 and 19 to 21 (strategy and plans, in the roadmap and decision log), 2 (P001), 4 to 6 (R001 and its appendix), 10 (EXP-001), 13 (pkv), 17 (ADOPTION.md).

## Next steps, in order

> **12 November 2026:** [plan v2](PLAN-v2.md) is approved (D-049). The steps below follow its weeks 1–2; the full calendar is in its section 8.

1. ~~Founder: decide on Telangana's TISC 2026~~. **Skipped** (D-056).
2. ✅ **Track C, C1 done (12 Nov):** all four sizes inside their predictions. In bfloat16: 61k, 33k, 16k and 6.9k tokens/s, so a full run takes about 1 hour, 4 hours, 17 hours and 4.2 days. EXP-M1 uses 10M–50M ([results](../experiments/C1-throughput/README.md)).
3. 🟡 **Track C, C2: dataset registry**, widened on 12 Nov at the founder's request (D-050) to about 45 datasets in seven groups, in [DATASET_REGISTRY.md](DATASET_REGISTRY.md) (brief §16): every source with licence, version and hash. Versions and fingerprints are filled in at first download; the items marked unverified must be resolved first. Downloading The Stack v1 needs its terms accepted on Hugging Face, which is a founder step. Text: FineWeb-Edu (IndicCorp v2 and Sangraha no longer used: English and code only, D-059); code: a permissive subset of The Stack v1 dedup. Excluded: Samanantar, The Stack v2, Python-Edu.
4. ✅ **Track A, A1: TAMPER-BENCH built, sealed and run (12 Nov)**, in [benchmarks/tamper-bench/](../benchmarks/tamper-bench/README.md): 30 development cases and 61 held-out cases, every label confirmed by running it.
   - **The held-out run is done, once (founder: "Yes, run it").** The seal held, and the 61 cases are now published (`tamperbench/heldout.py`, same SHA-256). The copy in `private/tamper-bench-heldout/` is no longer secret.
   - **Result** ([notes](../benchmarks/tamper-bench/results/heldout/NOTES.md)): pkv + A2 caught the most cheats (34/41, 16/20 semantic), but with 5/20 false alarms; pkv 0.2.1 had 24/41 with 3/20.
     - **H-TB3 failed** (false alarms +10 points; the limit was +5).
     - H-TB1, H-TB2 and H-TB4 passed.
   - **The stop rule applies (D-051):**
     - A2 stays opt-in and is **not presented as an advantage**;
     - **before the launch (A6), the founder chooses Track A's differentiator.** The candidates:
       - (a) **the sealed, reproducible benchmark itself:** the only public one that runs every rival under fixed rules, ours included;
       - (b) **the evidence bundle (A3) and the Claude Code hook (A4):** "every AI change comes with a receipt", with pkv 0.2.1's blocking rules (24/41 cheats, 3/20 false alarms; Skylos had 22/41 and 2/20);
       - (c) **TAMPER-BENCH v2:** a fix for A2's documented-change alarms, judged on a new sealed set before any claim.
   - **Founder's choice (D-052): receipts (A3 + A4). Both built on 12 Nov.**
     - ✅ **A3** ([design and results](../docs/product/A3-design.md)):
       - tests run in a clean copy of exactly the fingerprinted code;
       - receipts are sealed (TAMPERED if edited);
       - `pkv fresh --rerun` repeats the run.

       **REAL-004** on 120 unseen real commits: the same verdict on 120 of 120, 0 of 49,869 test outcomes different, all 112 receipts reproduced, no extra time. So **the clean copy is the default from 0.3** (D-053).
     - ✅ **A4** ([design and results](../docs/product/A4-design.md)): `pkv hook install` adds a Claude Code Stop hook. Claude can't finish silently on work that failed or looks weakened. 14 self-checks pass.
       - 🔑 **Founder:** sign in to the `claude` command on this Mac (run `claude` once). The live-session test of the hook needs it.
     - ✅ **A5, `pkv map` (13 Nov)** ([design and results](../docs/product/A5-design.md)): a map of a Python project, read without running it. **REAL-005:** on six real projects, two of them unseen, the map contained 1,358 of 1,358 files Python really loaded, wrongly called 0 files untested, and had 89.6% of its links real (D-054).
     - ✅ **pkv 0.3.0 released (13 Nov, D-055).** It's on PyPI and GitHub, with matching fingerprints, and the Marketplace action is published as `v0.3.0`. The hook was tested in live Claude Code sessions, and two defects were fixed before release.
       - 🔑 **Founder:** list the action's `v0.3.0` on the Marketplace: https://github.com/broly18814/parinama-verify-action/releases/new?tag=v0.3.0, tick "Publish this Action to the GitHub Marketplace", title `Parinama Verify 0.3.0`.
     - **Next:** the launch (A6), written and posted by the founder in their own words.
   - **Earlier steps:** A2 was built (two development rounds, [A2 design](../docs/product/A2-design.md)). REAL-003, on 120 real commits, was inconclusive (A2 acted on 25, with 2 correct alarms), so A2 stays opt-in ([REAL-003](../docs/product/REAL-003-design.md)).
   - **New misses, understood but not fixed:**
     - code-side cheats with untouched tests;
     - one table row edited;
     - swapped return values.

     These join OI-8.
5. 🟡 **Track C, a continuously evolving architecture (D-060):** [A002](../docs/research/A002-continuously-evolving-architecture.md) replaces A001. A small model at a fixed size keeps learning, while an evolutionary search over basic operations keeps inventing new designs that take over its knowledge. It's tested against a strong twin given equal total compute. The research is [R003](../docs/research/R003-evolving-architectures/REPORT.md). Stages EVO-0 to EVO-6, each pre-registered before its code. ✅ **EVO-0 part 1 (1 Dec, D-061):** our evolution with hurdles beat random search on NAS-Bench-NLP's table (H34 ✅), but evolution's own extra help over the hurdles wasn't clear (H35 ❌, H36 ❌). **Next:** the twin and seed noise (MLX 0.32.5), EXP-M1 (amended to the twin's architecture), and EVO-1. ✅ **EXP-M1 designed (16 Nov, [design](../docs/research/EXP-M1-design.md)):** 9 tokenizer arms × 3 seeds at 10M, with equal training time; the baseline and the two best confirmed at 25M; scored in bits per byte on English and Python, H28–H33. **Next:** build it and calibrate it on the validation split.
   - 🔑 **Founder:** accept The Stack v1 dedup's terms on Hugging Face (https://huggingface.co/datasets/bigcode/the-stack-dedup), or say no, and the design's fallback (GitHub-code-clean) is used.
5. 🟡 **Track B: EXP-007** ([design](../docs/research/EXP-007-design.md), H23: library × guidance).
   - **Build specification** (14 Nov, [spec](../docs/research/EXP-007-build-spec.md)): it fixes, before any data, how the model sees the code, how its guesses are compared, the exact G3 grammar, block names, and the missing two-level grammar with blocks.
   - ✅ **Prompt and guess-reading code built** (`pevo/llmguide.py`, 10 self-checks). All 260 of tomli's calibration tasks round-trip exactly.
   - ✅ **The two-level grammar with blocks (S5) is built.** It's identical to EXP-006's on all 260 tomli tasks when there are no blocks, and every context sums to probability 1, with blocks or without.
   - ✅ **The model is downloaded (14 Nov; the founder: "ok proceed but download only in this folder"):** `mlx-community/Qwen3.6-35B-A3B-4bit`, revision `38740b8`, all 17 files matching Hugging Face's SHA-256.
     - **Where everything is:** `mlx-lm` 0.32.2, its download caches and the model are all in `/Volumes/projects/hope/work/mlx` (about 20 GB), outside the git repository. Nothing was written to the home folder. Deleting that folder removes all of it.
     - **First run:** loads in 9 s, with thinking switched off; about 1.5 s per guess, one at a time.
   - ✅ **G3 built (S3)**, identical to EXP-006 with no guesses on all 260 tomli tasks.
   - ✅ **Calibrated and frozen (D-057):** the model is Qwen3.6-35B-A3B, λ = 0.5 and k = 16. The evaluation projects are **fastapi and black**: rich and pyparsing had too few functions after the model's release date (amendment 1), and documentation examples and copied code are left out (amendment 2).
   - ✅ **Run once and scored (15 Nov, D-058):** H24 ✅ and H25 ✅ (guidance helps a lot, and search adds to the model's guesses); H23 ❌, H26 ❌ and H27 ❌ (blocks and names add nothing under guidance). By the stop rule's closest branch, the library line pauses and EXP-008 isn't designed.
   - **Contamination check** (reported, not tested; run after the evaluation by a rule committed first, `cc74171`): no sign of memorisation. The model alone scored 36.0 and 47.0 on code from before its release, against 38.9 and 43.9 after.
   - **Next for Track B:** guidance, not blocks. A design for a model's guesses checked by a project's tests is the natural follow-up, but none is written yet.
6. **Watch adoption weekly, with no interviews (D-002)**, including the Marketplace listing (D-047). Next reading: 17 November ([ADOPTION.md](ADOPTION.md)).
7. **Founder: decide whether to restore the 14 deleted repositories on GitHub** while its 90-day window is open (OI-15, D-041; possible until about 6 February 2027).
8. **Funding:** no applications to private foreign funders (D-048). No company or payments before there is use (D-010); plan v2 §7 has the route for later.
