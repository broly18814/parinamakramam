# Laptop feasibility and tooling: evolutionary architecture search and a continually learning small model on one Apple M4 Pro (48 GB) with MLX

Compiled 16 Nov 2026. Each bullet is tagged **FACT** (with a source link) or **INFERENCE** (my reasoning). Anything I could not verify is listed under "Gaps". **LOCAL** marks facts I measured myself on this machine on 16 Nov 2026 (MLX 0.31.2, Python, fp32/bf16). Scripts are in the session scratchpad and are not part of the project.

Software state on 16 Nov 2026:
- Latest MLX release: **v0.32.4, 14 Oct 2026**.
- Installed on this machine: **MLX 0.31.2**, released 22 Apr 2026. Upgrading is advisable: v0.32.x has compile, scan and thread-safety fixes (see section 1).
- Device report from `mx.metal.device_info()`: architecture `applegpu_g16s`, memory_size 51,539,607,552 B (48 GiB), max_recommended_working_set_size 40,200,896,512 B (~37.4 GiB), max_buffer_length 30,150,672,384 B (~28 GiB). **FACT (LOCAL)**.
- `mx.metal.device_info` prints a deprecation warning in 0.31.2. Use `mx.device_info`. **FACT (LOCAL)**.

---

## 1. MLX capabilities and limits for dynamic architectures (compile, scans, custom ops, precision, memory, parallel runs, checkpointing)

### Takeaway
MLX can express and train arbitrary graphs of primitives in Python. It evaluates lazily, has automatic differentiation, and its licence is MIT.

`mx.compile` caches one compiled graph per (function, input shapes, dtypes, input count). Every new candidate architecture therefore pays a one-off trace and compile. In my measurements that cost is about 0.1 s once Metal kernels are warm, but 1.6–2.8 s on the first use of new kernel types in a process. Training then runs 1.2–1.3x faster than eager.

There is no general `lax.scan` recurrence primitive. Per-timestep Python loops are slow: about 8x slower than a chunked `cumsum` formulation on forward+backward, and `mx.compile` does not rescue them. Causal shift, cumulative and decay-scan primitives should therefore be built from `cumsum` and chunking, or from custom Metal kernels (`mx.fast.metal_kernel` plus `mx.custom_function` VJP).

Running 2 tiny trainings concurrently nearly doubles total throughput at ~0.6M parameters, but gives only ~1.1x at ~3.6M parameters.

### Cited Findings

**Versions, licence, activity**
- FACT: MLX release dates: v0.32.4 2026-10-14; v0.32.3 2026-09-29; v0.32.2 2026-08-25; v0.32.1 2026-08-18; v0.32.0 2026-07-07; v0.31.2 2026-04-22; v0.31.1 2026-03-12; v0.31.0 2026-02-28. — [GitHub releases](https://github.com/ml-explore/mlx/releases) (dates via the GitHub API)
- FACT: ml-explore/mlx is MIT-licensed, ~29.2k stars, last push 2026-11-13. mlx-examples is MIT, last push 2026-04-06. mlx-lm is MIT, last push 2026-11-06. — [mlx](https://github.com/ml-explore/mlx), [mlx-examples](https://github.com/ml-explore/mlx-examples), [mlx-lm](https://github.com/ml-explore/mlx-lm)

**Compile behaviour**
- FACT: The MLX 0.32.4 docs describe `mx.compile` as follows:
  - It merges common work and fuses operations.
  - The first call traces, optimises and generates code, which "can be slow". Later calls reuse the cache.
  - Recompilation is triggered by changing the shape or number of dimensions of an input, the dtype of any input, or the number of inputs. Some changes rerun only part of the stack (shape); others rerun all of it (dtype).
  - The docs warn against compiling too often, for example anonymous functions created inside loops.
  — [MLX docs: Compilation](https://ml-explore.github.io/mlx/build/html/usage/compile.html)
- FACT: `shapeless=True` avoids shape-triggered recompiles. However, graphs that depend on input shapes (for example a `reshape` that bakes in the first shape) can silently misbehave; the docs suggest e.g. `flatten` instead. A related bug is "[BUG] shapeless matmul isn't" (#2607). v0.32.3 added shapeless compilation for scan ops. — [Compilation docs](https://ml-explore.github.io/mlx/build/html/usage/compile.html); [#2607 (mirror)](https://upd.dev/ml-explore/mlx/issues/2607); [releases](https://github.com/ml-explore/mlx/releases)
- FACT: Docs example: a GELU-like elementwise function on a 32×1000×4096 array took 15.5 ms uncompiled and 3.1 ms compiled on an M1 Max (~5x). — [Compilation docs](https://ml-explore.github.io/mlx/build/html/usage/compile.html)
- FACT: Rules for compiled code, from the docs:
  - Compiled functions must be pure.
  - Arrays that are not arguments are captured as constants.
  - A full training step (forward, backward and optimiser update) is compiled with `inputs=state, outputs=state`, where `state=[model.state, optimizer.state]`. Add `mx.random.state` if the step uses randomness such as dropout.
  - Printing or evaluating arrays inside compiled code crashes. Use `mx.disable_compile()` or the `MLX_DISABLE_COMPILE` environment variable for debugging.
  — [Compilation docs](https://ml-explore.github.io/mlx/build/html/usage/compile.html)
- FACT: Python scalars passed into compiled functions are treated as constants and force a recompile for each new value; the fix is to pass an `mx.array`. Issue #3964 reports the compile cache grows linearly with distinct values seen and entries are kept forever, so host memory grows without bound. #2643, "Compile is slow from scalars", is closed. #2585 shows a case (GEMM with bias) where compiled code was much slower than eager. — [#3964](https://upd.dev/ml-explore/mlx/issues/3964), [#2643](https://upd.dev/ml-explore/mlx/issues/2643), [#2585](https://upd.dev/ml-explore/mlx/issues/2585) (upd.dev mirrors of GitHub issues; summaries via search snippets)
- FACT: Open 2026 compile bugs:
  - #3932: a compiled function containing a multi-output op leaks the whole captured model.
  - #3940: `mx.compile` can return another function's result when a compiled function is released off its tracing thread.
  — [#3932](https://upd.dev/ml-explore/mlx/issues/3932), [#3940](https://upd.dev/ml-explore/mlx/issues/3940) (titles from search results; bodies not read)
- FACT: Compile fixes in 2026 releases:
  - v0.32.4: scalar merging in compile inputs/outputs; a cross-process race in the CPU compile cache.
  - v0.32.3: precision of float constants in compiled kernels.
  - v0.32.1: captured random state in compile; a collision in the custom Metal kernel cache.
  - v0.32.0: compile trace state made thread-local; the cache entry is rolled back when the first trace throws.
  — [releases](https://github.com/ml-explore/mlx/releases)

**Scans and recurrences**
- FACT: Fixes to scan (cumsum-family) ops in 2026:
  - v0.32.4: cumsum on non-contiguous bool arrays.
  - v0.32.3: scan/sort on zero-size axes; Metal grid sizing for strided scans.
  - v0.32.2: CPU scan over padded size-one axes; complex exclusive scan.
  — [releases](https://github.com/ml-explore/mlx/releases)
- FACT: Feature request #1441 (Sept 2024) asks for MLX equivalents of `jax.lax.scan` / `jax.lax.while_loop`. No such primitive appears in the release notes I read. — [#1441](https://upd.dev/ml-explore/mlx/issues/1441); [releases](https://github.com/ml-explore/mlx/releases)
- FACT: Issue #1500 asked for a GPU GRUCell. A maintainer closed it, noting the PyTorch reference "was not really a GPU accelerated kernel", while agreeing that MLX's RNN implementations need speeding up. — [#1500](https://upd.dev/ml-explore/mlx/issues/1500)
- FACT: D-CSIL/mlx-recurrence (MIT, 4 stars, last push 2026-06-11) provides fused Metal forward and backward kernels with segment checkpointing for four recurrences: Mamba-2 SSD scan, GLA scan, RG-LRU (Griffin) and rotational/complex LRU.
  - The author (Apple Developer Forums, Aug 2026; M3 Max 36 GB, macOS 26.4.1) reports recurrent-state peak memory down ~12–18x, total training peak 23.88 GB → 10.34 GB at the same batch, ~1.4x end-to-end training throughput, and 1.5–1.9x faster kernels than their own earlier full-state implementation.
  - The author notes a Python loop issues one Python-to-Metal dispatch per timestep.
  - No comparison against a cumsum formulation is given, and the thread has no replies.
  — [Forum thread 840535](https://developer.apple.com/forums/thread/840535), [repo](https://github.com/D-CSIL/mlx-recurrence)

**Custom kernels**
- FACT: `mx.fast.metal_kernel` (0.32.4 docs):
  - Arguments: `name`, `input_names`, `output_names`, and `source` (the kernel body only; the signature is generated). Per call: `inputs`, `output_shapes`, `output_dtypes`, `template`, `grid`, `threadgroup`, `init_value`.
  - Options: `ensure_row_contiguous`, `atomic_outputs`, `compile_options={"math_mode": "safe"|"relaxed"|"fast"}`, `verbose`.
  - Each kernel creation builds a new Metal library that may be JIT-compiled, so build the kernel once and reuse it.
  - Gradients: wrap with `@mx.custom_function` and define `@fn.vjp`.
  - Example: bilinear `grid_sample` went 55.7 → 6.7 ms forward (8x) and 676.4 → 16.7 ms VJP (40x) on an M1 Max.
  — [Custom Metal kernels docs](https://ml-explore.github.io/mlx/build/html/dev/custom_metal_kernels.html)

**Memory, precision, threads**
- FACT: Memory API: `get_active_memory`, `get_peak_memory`, `reset_peak_memory`, `get_cache_memory`, `get_array_buffer_size`, `set_memory_limit`, `set_cache_limit`, `set_wired_limit`, `clear_cache`. The overview page does not say what happens when the limit is exceeded. — [Memory management docs](https://ml-explore.github.io/mlx/build/html/python/memory_management.html)
- FACT: Release-note items on precision and threading:
  - v0.32.3: fp16/bf16 widened to fp32 in CPU reductions; thread-safety fixes for stream context managers; a `mx.clear_streams()` deadlock fixed.
  - v0.32.2: reduced-precision InstanceNorm stabilised.
  - v0.32.1: bf16 buffer itemsize mismatch fixed.
  - v0.32.0: `new_thread_unsafe_stream` added; thread-local CPU streams.
  - v0.32.4: VJP for `scaled_dot_product_attention` added, i.e. fused attention backward is new in Oct 2026.
  — [releases](https://github.com/ml-explore/mlx/releases)

**LOCAL measurements (MLX 0.31.2, M4 Pro 48 GB, 16 Nov 2026; single runs, no repeats, other apps idle-ish)**
- FACT (LOCAL), decay scan h_t = a⊙h_{t−1} + x_t with B=16, L=256, D=256, fp32:

  | Implementation | Forward | Forward+backward (eager) | Forward+backward (compiled) | First compiled call |
  |---|---|---|---|---|
  | Python loop | 6.2 ms | 21.2 ms | 24.3 ms | 1.6 s |
  | Chunked (C=32) cumsum: in-chunk cumsum with a^{−t}/a^{t} scaling, sequential carry across 8 chunks | 1.6 ms | 2.6 ms | 2.05 ms | 2.1 s |

  - Max absolute error of the chunked version vs the loop: 3.5e-6.
  - A bare `mx.cumsum` over (16, 256, 256) takes 0.57 ms.
- FACT (LOCAL), tiny causal LM (cumulative-mean token mixer + squared-ReLU MLP, vocabulary 256, batch 32×256 tokens, AdamW):

  | Model | Precision | Compiled | Tokens/s | Peak memory | First step |
  |---|---|---|---|---|---|
  | 0.62M params (d=128, 4 layers) | fp32 | yes | 620k | 590 MB | 2.8 s |
  | 0.62M params | fp32 | no (eager) | 468k | 730 MB | 0.39 s |
  | 0.62M params | bf16 | yes | 803k | — | — |
  | 3.6M params (d=256, 6 layers) | fp32 | yes | 160k | — | 0.125 s |
  | 3.6M params | fp32 | no (eager) | 133k | — | — |
  | 3.6M params | bf16 | yes | 200k | — | — |

  The 3.6M compiled first step took 0.125 s because it ran after the 0.62M model in the same process, so Metal kernels were already warm.
- FACT (LOCAL), concurrent independent processes (bf16, compiled):

  | Setup | Per-process tokens/s | Aggregate tokens/s | vs one process |
  |---|---|---|---|
  | 2 × 0.62M model | 741k and 787k | ~1.53M | ~1.9x |
  | 4 × 0.62M model | 431k–465k | ~1.79M | ~2.2x |
  | 2 × 3.6M model | 112k and 115k | ~227k | ~1.14x |

### Inferences
- INFERENCE: Compile each candidate's whole train step once, with a fixed batch and sequence shape. Compile cost is about 0.1 s warm and 2–3 s cold. It is negligible against a minutes-long proxy run, so recompilation is not a bottleneck. Python-loop recurrences and Python-scalar hyperparameters are the bottlenecks.
- INFERENCE: Run candidates in worker subprocesses that are recycled every K candidates. This bounds host-memory growth from compile caches (#3964, #3932) and gives crash isolation; a NaN or Metal fault in a random graph kills only one worker. It also gives a free 1.5–2x aggregate throughput at ~1M parameters, where a single run is overhead-bound.
- INFERENCE: The primitive set can be built entirely from native ops:
  - Causal time-shift: pad and slice.
  - Cumulative: `mx.cumsum` / `cumprod` / `cummax`.
  - Data-independent decay scan: chunked cumsum as above. Keep the chunk length so that a^{−C} stays within fp32 range, and do the scan maths in fp32 even when activations are bf16.
  - Data-dependent gated scan: log-space cumsum of log-gates inside chunks, or a custom Metal kernel with a VJP (or adopt mlx-recurrence's kernels).
  - Memory read/write: matmul-based linear-attention-style outer products, which can reuse GLA-style kernels.
- INFERENCE: The installed 0.31.2 predates the v0.32.x fixes (thread-local tracing, scan fixes, compile cache races). Pin a v0.32.4+ version for the search and record it in every result file.
- INFERENCE: For checkpointing, the standard MLX pattern is `model.save_weights(...safetensors)` plus `mx.save_safetensors` of `tree_flatten(optimizer.state)`. The genome (graph spec) should be stored as JSON next to the weights. I did not fetch the specific docs page; see Gaps.

### Gaps
- I did not verify what happens when `set_memory_limit` is exceeded, or the wired-memory sysctl guidance for macOS 26.
- No official MLX guidance exists on several concurrent training processes sharing one GPU. My concurrency numbers are single short runs.
- The local benchmarks are single trials of ~150 steps with no confidence intervals. Repeat them before relying on them.
- I did not open the MLX checkpointing/serialization docs page.

---

## 2. Small-model training speed references (MLX vs PyTorch MPS) and MLX implementations of non-Transformer blocks

### Takeaway
No peer-reviewed paper benchmarks MLX against PyTorch-MPS for small-LM *training*. Published comparisons are of inference or single ops (where MLX usually wins) plus informal training posts with mixed conclusions. Treat the user's own measurements and the local numbers above as the reference.

MLX ports exist for Mamba (mamba.py, MIT; Mamba-1 trains in MLX) and xLSTM (mlx-xLSTM, MIT, incomplete). Fused Metal linear-recurrence kernels exist (mlx-recurrence, MIT). I found no MLX implementation of RWKV, minGRU or TTT layers; they must be ported from permissively licensed PyTorch code.

### Cited Findings
- FACT: arXiv:2511.05502 (inference only, Nov 2025) ranks runtimes as MLX ~230 tok/s > MLC-LLM ~190 > llama.cpp ~150 > Ollama 20–40 > PyTorch MPS 7–9 tok/s. MPS often failed on 3B+ models because of a 4 GB tensor cap. — [arXiv 2511.05502](https://arxiv.org/abs/2511.05502v1)
- FACT: arXiv:2510.18921 benchmarks MLX transformer inference latency and op-level performance against PyTorch on CPU and an NVIDIA A10. — [arXiv 2510.18921](https://arxiv.org/abs/2510.18921) (abstract-level via search; not read in full)
- FACT: TristanBilot/mlx-benchmark (MIT, last push 2026-09-04) benchmarks MLX ops across Apple chips against MPS and CUDA. Its write-up reports MLX ~30% faster than MPS for linear layers and faster in most ops. — [repo](https://github.com/TristanBilot/mlx-benchmark); [article (blog)](https://towardsdatascience.com/how-fast-is-mlx-a-comprehensive-benchmark-on-8-apple-silicon-chips-and-4-cuda-gpus-378a0ae356a0/)
- FACT: A MATLAB Central post on small-GPT training (M1 Max) finds MLX ahead only for the smallest models, with PyTorch-MPS pulling ahead as the model grows. This contradicts the "MLX always faster" framing; both sources are informal. — [MATLAB Central](https://www.mathworks.com/matlabcentral/discussions/ai/888593-how-much-faster-does-a-small-gpt-train-on-an-apple-silicon-gpu)
- FACT: alxndrTL/mamba.py (MIT): MLX version added 22 Jan 2024, "supports inference as well as training". The README has no MLX speed numbers. PyTorch mamba.py is ~2x slower than official CUDA Mamba on an A100. Its Mamba-2 requires CUDA. — [mamba.py](https://github.com/alxndrTL/mamba.py)
- FACT: abeleinin/mlx-xLSTM (MIT, last push 2024-06-05) implements sLSTM and mLSTM blocks. A full model, tests and an LM example are TODO. — [mlx-xLSTM](https://github.com/abeleinin/mlx-xLSTM)
- FACT: PyTorch reference implementations and licences (GitHub API, 16 Nov 2026):

  | Repository | Licence | Notes |
  |---|---|---|
  | [state-spaces/mamba](https://github.com/state-spaces/mamba) | Apache-2.0 | |
  | [BlinkDL/RWKV-LM](https://github.com/BlinkDL/RWKV-LM) | Apache-2.0 | |
  | [NX-AI/xlstm](https://github.com/NX-AI/xlstm) | Apache-2.0 | |
  | [lucidrains/minGRU-pytorch](https://github.com/lucidrains/minGRU-pytorch) | MIT | |
  | [test-time-training/ttt-lm-pytorch](https://github.com/test-time-training/ttt-lm-pytorch) | MIT | last push 2024-07 |

- FACT: Fused recurrence kernels for MLX (Mamba-2 SSD, GLA, RG-LRU, rotational LRU) with reported speed and memory gains: see section 1. — [mlx-recurrence](https://github.com/D-CSIL/mlx-recurrence)
- FACT (user-supplied context): GPT-style bf16 MLX training on this machine runs at ~61k tok/s @ ~10M parameters, 33k @ ~25M, 16k @ ~50M and 6.9k @ ~125M.

### Inferences
- INFERENCE: Using 6·N·tokens/s and ignoring attention FLOPs, the user's numbers imply ~3.7, 5.0, 4.8 and 5.2 TFLOP/s effective at 10M/25M/50M/125M. My 3.6M bf16 model gives ~4.3 TFLOP/s and the 0.62M model ~3.0 TFLOP/s. The 4-process aggregate (~6.7 TFLOP/s nominal) shows that single tiny runs leave the GPU under-used.
- INFERENCE: Laptop throughput by model size, for budgeting:

  | Model size | Throughput | Tokens in 5 min | Notes |
  |---|---|---|---|
  | ~1M params | ~0.6–0.8M tok/s per process, ~1.5M aggregate with 2 processes | ~200M per candidate | |
  | ~10M params | ~61k tok/s | ~2.2M tok/min | 1 h ≈ 220M tokens |
  | ~25M params | ~33k tok/s | | 1 h ≈ 120M tokens |

- INFERENCE: A chunked/cumsum scan written in MLX ran close to native op speed locally (forward+backward 2–2.6 ms vs 0.57 ms for a bare cumsum). Non-attention primitives should therefore not be penalised by the hardware as long as they avoid per-timestep Python loops. Python-loop recurrent candidates would be ~8x slower in wall-clock and would lose any fixed-wall-clock comparison for engineering reasons, not architectural ones. This is a fairness issue; see section 3.

### Gaps
- I found no published MLX tokens/s figures for training Mamba, RWKV, minGRU or xLSTM on Apple GPUs.
- I found no rigorous MLX-vs-MPS training study.
- The M4 Pro GPU's peak bf16 TFLOP/s is not verified, so I cannot give a utilisation percentage.

---

## 3. Cheap, fair candidate evaluation: proxies, early stopping, rank correlation, zero-cost proxies, seeds, learning rate, "equal compute"

### Takeaway
The proven recipe has four parts:
1. Short training as the proxy, chosen so that a reference model reaches most of its full-run quality.
2. Population-relative early stopping: hurdles or successive halving (ASHA/Hyperband).
3. Retraining a top-k shortlist with several seeds.
4. Formal statistics: P(A>B) ≥ 0.75 needs about 29 paired runs to avoid false negatives.

Short-training rankings converge toward final rankings but are noisy among the top architectures. Zero-cost proxies are unreliable outside NAS-Bench-201 and are often beaten by parameter count or FLOPs, so they are a poor fit for an unusual primitive-op space.

Seed noise can reorder narrow-range search spaces. Learning-rate sensitivity is architecture-dependent and is a real confound. "Equal compute" should be fixed wall-clock on the same idle machine (Primer's implicit-efficiency objective), with parameters held fixed and FLOPs reported.

### Cited Findings

**Proxy length and hurdles (Primer, AutoML-Zero)**
- FACT: Primer (So et al., 2021) search setup:
  - Fitness was LM1B perplexity after a **fixed training budget** (24 TPUv2-hours), an "implicit efficiency objective": a change that doubles step time but triples sample efficiency counts as good.
  - 7 training hours served as a proxy for 24 h, because a vanilla Transformer reaches within 90% of its 24-h perplexity in 7 h (3.43x saving).
  - Hurdles at the 50th percentile, spaced so equal compute goes to each band, saved 6.25x; total saving 21.43x.
  - Average evaluation cost ~1.1 h per individual; ~25K individuals; the top 100 were retrained to pick the winner.
  — [Primer, arXiv 2109.08668](https://arxiv.org/abs/2109.08668)
- FACT: Primer's "halving hurdles":
  - The top 50% pass each hurdle. Maximum training is 7 h (25,200 s). Hurdles sit at 812.9 s, 2,438.7 s, 5,690.3 s and so on.
  - The method needs only one hyperparameter (the number of hurdles).
  - Four hurdles were used because five would put the first hurdle under ten minutes of training, "which we find empirically to be too noisy of a signal".
  — [Primer App. A.3](https://arxiv.org/abs/2109.08668)
- FACT: Primer used previously published Transformer hyperparameters with **no additional tuning** for candidates (a shared LR schedule); regularisation was disabled. — [Primer App. A.8](https://arxiv.org/abs/2109.08668)
- FACT: AutoML-Zero hurdles were set at the 75th percentile of unique population accuracies on a rolling basis, "we consistently save 75% of our compute". Hurdles gave a further ~5x throughput. — [AutoML-Zero, arXiv 2003.03384](https://arxiv.org/abs/2003.03384)

**Successive halving and multi-fidelity search**
- FACT: ASHA (Asynchronous Successive Halving) is parameterised by minimum resource r, maximum resource R and reduction factor η. Synchronous SHA is sensitive to stragglers; ASHA promotes configurations asynchronously. — [Li et al., ASHA, arXiv 1810.05934](https://arxiv.org/abs/1810.05934)
- FACT: On NAS-Bench-NLP, Hyperband reached the lowest final regret among RS (10- and 50-epoch), Hyperband, BO, RE, TPE and SMAC, averaged over 30 trials. — [NAS-Bench-NLP, arXiv 2006.07116](https://arxiv.org/abs/2006.07116)

**How well short training ranks architectures**
- FACT: NAS-Bench-201 trains with an LR schedule that reaches zero at the end of the short budget (H‡: 12 epochs, versus 200 epochs for H†). The rankings by validation accuracy at different time stamps "gradually converge" to the final-test ranking.
  - Non-weight-sharing methods (REA, RS, REINFORCE, BOHB) outperformed weight-sharing methods, attributed to "training a model for a few epochs with the converged LR scheduler" giving a good relative ranking.
  - Correlation between validation and test accuracy "dramatically decreases as we only pick the top performing architectures".
  — [NAS-Bench-201, arXiv 2001.00326](https://arxiv.org/abs/2001.00326)
- FACT: NAS-Bench-101 trained all 423k unique cells at four budgets {4, 12, 36, 108} epochs, annealing the LR to 0 by each stop epoch, with 3 repeats (~5M models in total). Validation/test correlation was r = 0.999 at 108 epochs. Run-to-run noise was lower at longer training. — [NAS-Bench-101, arXiv 1902.09635](https://arxiv.org/abs/1902.09635)
- FACT: NAS-Bench-NLP compared rankings by validation perplexity at 5, 10, 25 and 50 epochs against final test ranking (Fig. 5; numeric correlations not given in text). PTB and WikiText-2 performance correlated well ("good transfer properties"). — [arXiv 2006.07116](https://arxiv.org/abs/2006.07116)

**Zero-cost proxies**
- FACT: NAS-Bench-Suite-Zero (NeurIPS 2022 D&B) evaluated 13 zero-cost proxies on 28 tasks, using Spearman correlation over 1,000 random architectures per benchmark:
  - nwot and flops had the highest rank correlations across all benchmarks.
  - Snip and grasp do well on NAS-Bench-201 but "on average are outperformed by params and flops on the other benchmarks".
  - "no ZC proxy performs consistently across all benchmarks"; on some tasks (TransNAS-Bench-101-Micro Autoencoder, Room Layout) all proxies did poorly.
  - Proxies are biased: synflow correlates 0.57 with cell size on NB201-CIFAR-100, i.e. it favours larger architectures.
  - Earlier work found "number of parameters" and "FLOPS" competitive with all existing ZC proxies on most tasks.
  — [arXiv 2210.03230](https://arxiv.org/abs/2210.03230)

**Seed noise and statistics**
- FACT: Yang et al., "NAS evaluation is frustratingly hard" (ICLR 2020):
  - Tricks in the evaluation protocol matter a great deal.
  - The DARTS-style cell space has "a very narrow accuracy range, such that the seed has a considerable impact on architecture rankings".
  - The hand-designed macrostructure matters more than the searched operations.
  - They recommend comparing against random sampling from the same space under the same protocol, reporting a relative improvement over that random baseline.
  — [arXiv 1912.12522](https://arxiv.org/abs/1912.12522)
- FACT: Sciuto et al., "Evaluating the search phase of NAS": on PTB none of the tested NAS policies significantly outperformed random sampling. Weight sharing degraded candidate rankings (Kendall τ = 0.195 over 10 runs in the CNN space). — [arXiv 1902.08142](https://arxiv.org/abs/1902.08142)
- FACT: Bouthillier et al., "Accounting for Variance in ML Benchmarks" (MLSys 2021):
  - Data sampling, initialisation and hyperparameter choice "impact markedly the results".
  - Randomise as many sources as possible: init, data sampling, augmentation, and the whole HPO.
  - Use P(A>B) ≥ γ rather than comparing means, with γ = 0.75 "robust across all case studies".
  - At γ = 0.75, the minimal sample size for 5% false negatives is **29 trainings**. Detecting P(A>B) < 0.6 is impractical, needing >700 trainings below 0.55.
  - Prefer out-of-bootstrap resampling to fixed held-out sets for detecting small improvements.
  — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098)
- FACT: NAS-Bench-301 notes that tabular benchmarks built from a single seed carry noise, and that a surrogate model fitted on many architectures can predict true (seed-averaged) performance better than a one-seed table once trained on more than ~21,500 architectures. — [arXiv 2008.09777](https://arxiv.org/abs/2008.09777)

**Learning-rate confound**
- FACT: Wortsman et al. 2023 define LR sensitivity as E_{η∈[a,b]}[min(ℓ(A(η)), ℓ0) − ℓ*], where ℓ* is the loss at the best LR and ℓ0 the loss at initialisation.
  - qk-layernorm and z-loss (coefficient 1e-4) reduce LR sensitivity.
  - Scaling depth increases LR sensitivity.
  - Instabilities seen at large scale (attention-logit growth, output-logit divergence) reproduce in small models at high LR.
  — [arXiv 2309.14322](https://arxiv.org/abs/2309.14322)
- FACT: NAS-Bench-NLP grid-searched dropout on a random subset of architectures, then fixed the best-on-average configuration for all architectures; ~23% of sampled cells suffered numerical explosions. — [arXiv 2006.07116](https://arxiv.org/abs/2006.07116)

### Inferences
- INFERENCE: The LR confound is real. Three affordable laptop-scale options, in order of cost:
  - (a) Shared LR plus stabilisers (pre-norm, qk-norm-like normalisation, z-loss, warm-up, weight decay) to flatten LR sensitivity, as Primer did.
  - (b) A 3-point LR sweep (e.g. ×0.5, ×1, ×2 of a baseline) folded into the hurdle stage, keeping each candidate's best LR. This roughly triples first-rung cost.
  - (c) Evolving the LR multiplier as part of the genome; it is cheap but adds noise.

  Report LR sensitivity (Wortsman's metric) for every promoted architecture so that "better architecture" is not just "better-matched LR".
- INFERENCE: "Equal compute" definitions:
  - Primary: equal wall-clock on the same machine, same MLX version, no other GPU load, with candidates run serially or with the same concurrency level.
  - Report alongside: tokens seen, parameter count (fixed by design), and analytic FLOPs per token.

  A primitive that is slow only because it lacks a fused kernel (Python-loop scan) will be unfairly penalised under wall-clock. Either ban per-timestep Python loops from the primitive set, or also rank by equal tokens.
- INFERENCE: Seed protocol by stage:

  | Stage | Seeds |
  |---|---|
  | Proxy (~1M params, minutes) | 1 seed; noise is handled by hurdles and by re-evaluating survivors (aging/regularised evolution naturally re-tests lineages) |
  | Promotion (top ~10–20) | 3–5 seeds |
  | Final claims vs baseline | ~29+ paired runs for P(A>B) ≥ 0.75 at small effect sizes, or a bootstrap CI on the paired bpb difference |

  29 runs at 10M params × 10 min each is ~5 GPU-hours per comparison, which is feasible.

### Gaps
- I did not extract numeric Kendall/Spearman values for NAS-Bench-NLP epoch-vs-final ranking (they are only in figures) or for NAS-Bench-201 short-vs-long training.
- I found no study of rank correlation for proxies in token-mixing / primitive-op LM search spaces specifically.
- I did not fetch learning-curve extrapolation papers (e.g. Domhan et al. 2015; LC-PFN).

---

## 4. How many candidates can a single laptop GPU evaluate (published budgets → laptop scale)

### Takeaway
Published searches evaluated 10^4–10^5 candidates on 100s–10,000s of workers:

| Search | Scale |
|---|---|
| Regularized Evolution | 20k models, 450 K40 GPUs, ~7 days |
| Primer | ~25k individuals at ~1.1 TPUv2-h each |
| NAS-Bench-NLP | 14k RNN cells on V100s |
| einspace | 1,000 iterations, population 100 |
| AutoML-Zero | 10^9–10^12 cheap CPU evaluations |

A laptop can realistically do ~10^3 GPU-trained ~1M-param candidates per day with hurdles. That gives ~10^4 in 1–2 weeks, which is einspace-to-Primer scale in candidate count, but at a far smaller model and data scale. Population 100 and tournament 10–25 is the standard, untuned, low-budget default.

### Cited Findings
- FACT: Regularized/aging evolution (Real et al., 2019):
  - Population P=100, sample size S=25; the best of the configurations tried {100/2, 100/50, 20/20, 100/25, 64/16} was 100/25.
  - Each model trained 25 epochs during search (N=3, F=24) on 1 GPU, with 5k CIFAR-10 examples held out for validation. Each experiment ran on 450 K40 GPUs for 20k models (~7 days).
  - Small-compute CPU experiments (F=8, N=1; grey-scale CIFAR-10, MNIST, grey ImageNet): evolution reached equal or better accuracy than RL in all cases, and aging was advantageous.
  — [arXiv 1802.01548](https://arxiv.org/abs/1802.01548)
- FACT: Primer used population 100 and tournament 10 ("not tuned"), with ~25K individuals at ~1.1 h average each. The search task was LM1B, sequence length 64, ~35M params, 4,096-token batches. — [arXiv 2109.08668](https://arxiv.org/abs/2109.08668)
- FACT: AutoML-Zero:
  - T=10, 100 ≤ P ≤ 1000, mutation probability U=0.9, 5-day runs. Throughput was 2k–10k algorithms/second/CPU core on tiny proxy tasks.
  - W = 100–1000 worker processes, and W = 10k for the main CIFAR experiments; ablations used 1k processes for 5 days.
  - Small Section 4.1 experiments: W=1, 10k algorithms each.
  - Random search found only 1 acceptable algorithm per 10^7 even for linear regression.
  - Proxy tasks: 8,000 train / 2,000 validation examples of projected binary CIFAR-10/MNIST, with features at 8–256 dimensions.
  — [arXiv 2003.03384](https://arxiv.org/abs/2003.03384)
- FACT: NAS-Bench-NLP:
  - 14,322 architectures trained on PTB; 4,114 of them with 3 seeds; 289 also on WikiText-2.
  - Setup: AWD-LSTM-style training with nhid=600 and batch 20, chosen to reach nearly the original perplexity in half the time; V100 16 GB cluster.
  - LSTM and GRU were among the best; random cells were "hardly" able to match them; L* = 4.36 test log-perplexity, achieved by LSTM.
  — [arXiv 2006.07116](https://arxiv.org/abs/2006.07116)
- FACT: einspace (NeurIPS 2024):
  - Search space: a probabilistic CFG over fundamental operations.
  - Regularised evolution with an initial population of 100 random samples, then (K−100) iterations of sampling 10 and mutating the best, removing the oldest.
  - Mutations resample a subtree from the grammar, then validate that a forward pass produces the expected output shape within memory limits; otherwise retry.
  - Run for 1,000 iterations from scratch per dataset, or 500 iterations seeded with ResNet18 or a mix of ResNet18/WRN/ViT/MLP-Mixer. Search from scratch was competitive on some datasets; seeding with strong baselines gave consistent large improvements.
  — [arXiv 2405.20838](https://arxiv.org/abs/2405.20838)
- FACT (LOCAL): ~0.6M-param LM: ~0.8M tok/s per process, ~1.5M aggregate with 2 processes. ~3.6M-param LM: ~0.2M tok/s (see section 1).

### Inferences
- INFERENCE: Laptop budget at ~1M params:
  - If each candidate's full proxy is 5 min (~200M tokens at ~1M params, which is plenty; 1–2 min may suffice) and runs 2 at a time, that is ~576 full evaluations per 24 h.
  - Primer-style halving hurdles (~6x saving) raise this to ~2,000–3,500 candidates/day. ~25K candidates (Primer's count) would take ~1–2 weeks of continuous running.
  - Promotion to 10M (~61k tok/s): a 30-min run (~110M tokens) × 3 seeds × 20 finalists ≈ 30 GPU-hours. At 25M (~33k tok/s), a 1-h run (~120M tokens) × 3 seeds × 5 finalists ≈ 15 GPU-hours.
- INFERENCE: Recommended search settings: population 100, tournament 10–25, aging (regularised) evolution, ~2k–10k total proxy candidates per search run. Seed the population with a Transformer block and a few known non-attention blocks expressed in the primitive set (einspace and Primer both benefited from seeding). Also run a random-sampling arm of equal budget as the control (Yang et al.).
- INFERENCE: AutoML-Zero-style 10^9 evaluations are out of reach for GPU-trained LMs. Only CPU micro-tasks (e.g. 8–16-dimensional toy sequence tasks with numpy) could reach ~10^4 evaluations/s per core, and they would be a weak fitness signal for language modelling.

### Gaps
- Exact GPU-hours for einspace were not found in the extracted text.
- I found no published "evolution on a single consumer GPU for LM architectures" case study to calibrate against.

---

## 5. Search hygiene: validity, causality, numerical stability, deduplication, leakage, held-out tests, multiple comparisons

### Takeaway
Use cheap static and dynamic checks before any training:
- Shape inference.
- A forward pass on the target shape within the memory limit (einspace).
- A causality probe that perturbs future tokens and checks that earlier outputs do not change.
- NaN/Inf and loss-explosion kill-switches plus a runtime cap (AutoML-Zero: 4x the baseline runtime).

Deduplicate structurally (graph canonicalisation / isomorphism hashing, as in NAS-Bench-101; parent-equivalence check, as in Primer) and functionally (AutoML-Zero FEC: hash outputs after a few training steps on fixed probes).

Keep three disjoint splits: search fitness, selection/promotion, and a final test touched once. AutoML-Zero did this.

Correct for multiple comparisons by re-evaluating the selected winners on fresh seeds and data rather than trusting the search maximum.

### Cited Findings
- FACT: AutoML-Zero FEC:
  - Train the candidate 10 steps and validate on 10 fixed examples; the 20 predictions are truncated and hashed to an integer fingerprint.
  - The cache holds 100k fingerprint→accuracy pairs; FEC gave a ~4x speedup.
  - Functionally equivalent implementations are still kept in the population for diversity, since they may diverge under later mutation.
  — [arXiv 2003.03384](https://arxiv.org/abs/2003.03384)
- FACT: AutoML-Zero terminates degenerate candidates early:
  - NaN/Inf → fixed minimum accuracy (0).
  - Error on any training example above 100 → stop.
  - Runtime above 4x a plain gradient-descent NN → stop.
  — [arXiv 2003.03384](https://arxiv.org/abs/2003.03384)
- FACT: AutoML-Zero splits: 36 class-pair tasks for search, 9 held-out pairs for model selection, and the CIFAR-10 test set reserved for final evaluation. — [arXiv 2003.03384](https://arxiv.org/abs/2003.03384)
- FACT: Primer runs a light check after each mutation; if the child's compute graph is exactly equivalent to the parent's, it mutates again. TensorFlow deferred execution skips nodes that do not contribute to the output. — [arXiv 2109.08668](https://arxiv.org/abs/2109.08668)
- FACT: NAS-Bench-101 handles isomorphic cells (different adjacency/labels but the same computation) and prunes vertices not on an input→output path, leaving 423k unique graphs. It cites an iterative graph-invariant hash. — [arXiv 1902.09635](https://arxiv.org/abs/1902.09635)
- FACT: einspace validates each mutated architecture by checking that a forward pass yields the expected output shape within resource (GPU memory) limits, retrying otherwise. — [arXiv 2405.20838](https://arxiv.org/abs/2405.20838)
- FACT: ~23% of NAS-Bench-NLP random cells suffered numerical explosions, e.g. when there were no activations between hidden states. — [arXiv 2006.07116](https://arxiv.org/abs/2006.07116)
- FACT: NAS-Bench-201: validation/test correlation falls sharply among top architectures. NAS-Bench-101: validation/test r = 0.999 over all architectures at 108 epochs, "suggesting strong optimizers are unlikely to overfit on the validation error". Search-set overfitting is therefore mostly a top-of-distribution problem. — [NB-201](https://arxiv.org/abs/2001.00326), [NB-101](https://arxiv.org/abs/1902.09635)
- FACT: Bouthillier et al. recommend out-of-bootstrap resampling over fixed held-out sets, and P(A>B) criteria over mean comparisons. — [arXiv 2103.03098](https://arxiv.org/abs/2103.03098)

### Inferences
- INFERENCE: The causality check is the most important hygiene item for LM candidates, because a single non-causal op lets a model see the token it predicts:
  - Non-causal ops include a reverse cumsum, a full-sequence normalisation (e.g. LayerNorm or softmax over the time axis), mean over time, or a convolution with right padding.
  - Gradient probe: compute ∂output_t/∂input_s for s > t by back-propagating from position t's output. Any nonzero gradient to future positions means the graph leaks.
  - Perturbation probe: change tokens at positions > t and assert outputs at ≤ t are bitwise unchanged in fp32.
  - Run it on 2–3 random t per candidate; it costs milliseconds.
  - Also ban normalisation or reduction over the time axis unless it is explicitly causal, e.g. cumulative mean.
- INFERENCE: Leakage symptom check: a candidate whose validation loss is far below the best known baseline at equal params (e.g. bpb dropping implausibly in the first minutes) should be auto-quarantined and re-tested with the causality probe on longer sequences.
- INFERENCE: Functional dedup for MLX graphs, adapting AutoML-Zero:
  1. Fix the parameter-init seed and a probe batch.
  2. Run 10 training steps.
  3. Hash the rounded (e.g. 3 significant digits) fp32 logits on a fixed validation probe.
  4. Use the hash as a cache key for fitness.

  Combine this with a structural canonical hash: topologically sort the graph, drop dead nodes, sort the inputs of commutative ops.
- INFERENCE: Multiple comparisons: with thousands of candidates the best proxy score is biased upward (winner's curse). Treat search fitness as a ranking only. Retrain the top-k from scratch with new seeds, on the selection split, and with a fresh data order. Report final results on an untouched test split, once, with a paired test against an equally budgeted baseline. If many finalists are compared against the baseline, use Holm–Bonferroni or simply pre-register a single finalist.

### Gaps
- I found no paper that specifically quantifies "search overfits the validation set" for LM architecture search.
- I found no published causality-check procedure in a NAS paper. The probes above are my own design.

---

## 6. Small benchmarks for fitness and final tests (licences, typical small-model scores)

### Takeaway
English options:
- enwik8 / text8 byte-level bpc. Standard 90M/5M/5M split; Wikipedia-derived, so licence terms follow Wikipedia (CC BY-SA). T12 (41M params) reaches 1.18 bpc on text8, and T64 reaches 1.06 bpc on enwik8.
- TinyStories (CDLA-Sharing-1.0; models of 1–33M params produce coherent stories).
- BabyLM strict-small (10M words) with BLiMP (CC BY 4.0).

Python code options: MBPP (CC BY 4.0) and HumanEval (MIT) for evaluation; codeparrot-clean or permissive subsets of The Stack for modelling (The Stack has custom terms and is gated).

Synthetic tasks: MQAR/associative recall (Zoology, Apache-2.0) is the single most diagnostic test for attention-free mixers. LRA is archived (Apache-2.0).

### Cited Findings
- FACT: Hugging Face dataset licences (HF API, 16 Nov 2026):

  | Dataset | Licence tag | Gated |
  |---|---|---|
  | roneneldan/TinyStories | cdla-sharing-1.0 | no |
  | nyu-mll/blimp | cc-by-4.0 | |
  | google-research-datasets/mbpp | cc-by-4.0 | |
  | openai/openai_humaneval | mit | |
  | Salesforce/wikitext | cc-by-sa-3.0 and gfdl | |
  | HuggingFaceTB/smollm-corpus | odc-by | |
  | bigcode/the-stack-dedup | "other" | auto |
  | bigcode/the-stack-smol | none | auto |
  | codeparrot/codeparrot-clean | none | |
  | BabyLM-community/babylm-eng | "unknown" | auto |
  | nampdn-ai/tiny-codes | mit | auto |

  — [HF API](https://huggingface.co/api/datasets/roneneldan/TinyStories) (same endpoint per dataset)
- FACT: TinyStories (Eldan & Li, 2023) is a synthetic dataset of short stories generated by GPT-3.5 and GPT-4 using words a typical 3–4-year-old understands. Models below 10M parameters produce fluent stories. Released checkpoints: TinyStories-1M/3M/9M/28M/33M/1Layer/2Layer. Evaluation used GPT-4 grading. — [arXiv 2305.07759](https://arxiv.org/abs/2305.07759)
- FACT: enwik8 is the first 100M bytes of an English Wikipedia XML dump, conventionally split 90M/5M/5M. text8 is the first 10^8 bytes of a cleaned Wikipedia dump (3 Mar 2006). A gluonnlp source points the licence to Wikipedia's copyright page; the HF enwik8 mirror lists no licence (its loader script is Apache-2.0). — [HF enwik8 loader](https://huggingface.co/datasets/enwik8/blob/main/enwik8.py); [gluonnlp source](https://gluon-nlp.mxnet.io/_modules/gluonnlp/data/corpora/large_text_compression_benchmark.html)
- FACT: Al-Rfou et al. 2018: T12 (12 layers, 41M parameters, 8M steps, dropout 0.2) achieved 1.18 bpc on text8 test. T64 (~235M parameters) achieved 1.13 bpc on text8 and 1.06 bpc on enwik8 (512-character context). — [arXiv 1808.04444](https://arxiv.org/abs/1808.04444)
- FACT: BabyLM STRICT-SMALL is 10% of the 100M-word STRICT corpus, with the same source mix (CHILDES, BNC, Project Gutenberg, OpenSubtitles, Simple English Wikipedia, Switchboard). It is evaluated on BLiMP, BLiMP Supplement, (Super)GLUE, MSGS and AoA. A 2025 baselines paper notes that a system returning identical logits for both sentences of a minimal pair can achieve maximal accuracy under one scoring convention. — [ACL Anthology 2025.babylm-main.16](https://aclanthology.org/2025.babylm-main.16); [alphaXiv overview of 2504.08165](https://alphaxiv.org/overview/2504.08165v1) (secondary)
- FACT: Zoology / MQAR (Arora et al., Dec 2023):
  - MQAR (multi-query associative recall) asks for multiple key→value recalls per sequence, at varying positions, with a vocabulary larger than the model dimension.
  - 17 pretrained models: a 70M attention model beats a 1.4B gated-convolution model on recall; gated convolutions trail attention by up to 2.1 perplexity on the Pile, and 82% of that gap is explained by associative recall.
  - Theory and experiments: BaseConv/gated convolutions need model dimension that scales with sequence length to solve MQAR, while attention solves it with dimension independent of sequence length.
  - Input-dependent sparse-attention hybrids close 97.4% of the gap.
  - Code: HazyResearch/zoology (Apache-2.0, last push 2026-03-22).
  — [arXiv 2312.04927](https://arxiv.org/abs/2312.04927); [zoology](https://github.com/HazyResearch/zoology)
- FACT: google-research/long-range-arena is Apache-2.0 and archived. — [LRA repo](https://github.com/google-research/long-range-arena)

### Inferences
- INFERENCE: Proposed task suite:

  | Stage | Tasks |
  |---|---|
  | Fitness (~1M params, minutes) | Byte-level bpb on a fixed mixed shard: TinyStories plus permissively licensed Python (e.g. MBPP/HumanEval-style code is too small to train on; use codeparrot-clean or permissive-licence Stack files) |
  | Fitness side task | Small MQAR battery (e.g. sequence length 256, 16–64 key-value pairs), so that recall-incapable mixers cannot win on local n-gram statistics alone |
  | Promotion (10M/25M) | enwik8 bpc (comparable to literature at a coarse level) |
  | Final | BLiMP accuracy (English grammar), held-out Python bpb, MQAR / induction-head accuracy |

  Never use any final-test shard during the search.
- INFERENCE: Sanity check for the Transformer baseline: at 10–25M params with ~100–300M training bytes, enwik8 test bpc should land somewhere between ~1.2 and ~1.5. T12 needed 41M params and 8M steps to reach 1.18 on text8. A 10M MLX baseline far below ~1.2 bpc in an hour on the laptop would suggest a leakage or split bug. This range is extrapolation, not a published number.
- INFERENCE: Licence hygiene. TinyStories' CDLA-Sharing-1.0 requires sharing the data under the same terms if redistributed; this does not restrict trained models under CDLA-Sharing's own terms, but read the licence. Wikipedia-derived sets carry CC BY-SA obligations if redistributed. The Stack requires accepting its terms of use (gated).

### Gaps
- Official BabyLM 2025 dataset licence and baseline BLiMP scores were not verified. One 2024 number seen (69.2% baseline vs 86.1% best) is secondhand.
- I found no canonical "small Python code bpb" benchmark with published small-model scores.
- The text8 and enwik8 licence pages (Matt Mahoney's site) were not fetched.

---

## 7. Measuring "keeps getting more capable at fixed size over time"

### Takeaway
Use continual-learning metrics on a fixed, versioned evaluation matrix (BWT, FWT and average accuracy from GEM), plus plasticity metrics (accuracy or loss on each new task over a long task sequence, as in loss-of-plasticity work). Open-endedness can be tracked with Bedau–Packard evolutionary activity statistics over components that persist in the population.

Compare the evolving system with a non-evolving twin: same parameter count, same data stream, same wall-clock and FLOP budget, same seeds, with evolution switched off (fixed architecture, weights still learning). Report the gap over time with seed-paired confidence intervals.

### Cited Findings
- FACT: GEM (Lopez-Paz & Ranzato, 2017) defines, for an accuracy matrix R_{i,j} (test accuracy on task j after learning task i) and random-init baselines b̄_i:
  - ACC = (1/T) Σ_i R_{T,i}
  - BWT = (1/(T−1)) Σ_{i=1}^{T−1} (R_{T,i} − R_{i,i})
  - FWT = (1/(T−1)) Σ_{i=2}^{T} (R_{i−1,i} − b̄_i)

  Negative BWT is catastrophic forgetting.
  — [arXiv 1706.08840](https://arxiv.org/abs/1706.08840)
- FACT: Dohare et al. (loss of plasticity) repurposed MNIST and ImageNet as long task sequences. In Continual ImageNet, binary classification accuracy fell from 89% on an early task to 77% (about the level of a linear network) by the 2000th task. "Continual backpropagation" maintains plasticity. Code: shibhansh/loss-of-plasticity. — [arXiv 2306.13812](https://arxiv.org/abs/2306.13812)
- FACT: Bedau–Packard evolutionary activity statistics are computed from component existence records and include diversity, new evolutionary activity and mean cumulative evolutionary activity. They classify dynamics into class 1, class 2 (bounded) and class 3 (unbounded activity, i.e. open-ended). Bedau et al. 1997 found the biosphere class 3 and artificial systems Bugs/Evita not. A 2026 arXiv paper applying the test to ToLSim found bounded activity. — [Bedau et al., ECAL 1997](https://people.reed.edu/~mab/publications/papers/ecal97.pdf); [Bedau, Snyder & Packard, ALife VI](https://people.reed.edu/~mab/papers/alife6.pdf); [arXiv 2603.01701](https://arxiv.org/abs/2603.01701) (details via search snippets; originals not read in full)

### Inferences
- INFERENCE: Protocol.
  1. Freeze a versioned evaluation suite E: held-out English bpb, held-out Python bpb, BLiMP, MQAR, and fixed "old-task" shards.
  2. At checkpoints t_k, measured in wall-clock hours and in cumulative FLOPs, record the full matrix R_{k,j} on E.
  3. Report three things:
     - The capability curve: mean normalised score vs compute.
     - BWT on earlier data shards, which captures forgetting.
     - Learning speed: tokens needed to reach a fixed loss on each new shard. This is the plasticity metric, and it should not degrade over time.
- INFERENCE: Twin design, run with 3–5 paired seeds:
  - **Evolving system:** architecture search plus inherited or distilled weights.
  - **Twin A:** same fixed-size architecture as the initial seed, trained continually on the same stream for the same wall-clock and FLOPs.
  - **Twin B:** the best architecture found by evolution so far, retrained from scratch at equal compute. This separates "better architecture" from "better accumulated weights".
  - **Twin C:** random-search arm at equal compute.
  - The claim "keeps getting more capable" requires the evolving-minus-twin gap to have a positive slope over time, with a bootstrap CI excluding 0, not just a positive gap at one point.
- INFERENCE: Evolutionary activity for this system: treat each primitive sub-graph motif or each lineage as a "component". Track its persistence (activity) weighted by fitness contribution, and compare against a neutral shadow run (random selection) to separate adaptive persistence from drift, as the Bedau–Packard method prescribes.

### Gaps
- I did not fetch Díaz-Rodríguez et al. 2018 ("Don't forget, there is more than forgetting"), which adds metrics such as model-size efficiency and computational efficiency.
- I found no prior work on "evolving architecture vs non-evolving twin at equal compute" for LMs.

---

## 8. Reusable open-source code (repository, licence, framework, status as of 16 Nov 2026)

### Takeaway
Nothing MLX-native exists for NAS or architecture evolution; I found no MLX NAS or evolution library. The most reusable pieces are:
- AutoML-Zero (C++, Apache-2.0) for the FEC, hurdle and migration design.
- einspace (MIT, PyTorch) for a grammar of fundamental ops with subtree mutation and forward-pass validation.
- NAS-Bench-NLP data (Apache-2.0) and NASLib (Apache-2.0) for testing the search algorithm offline on tabular benchmarks before spending laptop GPU time.
- Zoology (Apache-2.0) for MQAR.
- evosax (Apache-2.0, JAX) and neat-python (BSD-3) as references for evolution strategies and NEAT. JAX ports to MLX are often straightforward.

### Cited Findings (GitHub API, 16 Nov 2026)
- FACT: Repository status:

  | Repository | Licence | Framework / content | Status |
  |---|---|---|---|
  | [google-research/google-research](https://github.com/google-research/google-research) | Apache-2.0 | hosts `automl_zero/` (C++); AutoML-Zero paper by Real et al. 2020 | active |
  | [tensorflow/tensor2tensor](https://github.com/tensorflow/tensor2tensor) | Apache-2.0 | Evolved Transformer / Primer-era TF code | archived |
  | [linusericsson/einspace](https://github.com/linusericsson/einspace) | MIT | NeurIPS 2024 | last push 2026-02-13 |
  | [automl/NASLib](https://github.com/automl/NASLib) | Apache-2.0 | ZC-proxy code on a "zerocost" branch, per the NAS-Bench-Suite-Zero abstract | last push 2024-11-11 |
  | [fmsnew/nas-bench-nlp-release](https://github.com/fmsnew/nas-bench-nlp-release) | Apache-2.0 | | last push 2024-06-07 |
  | [google-research/nasbench](https://github.com/google-research/nasbench) (NAS-Bench-101) | Apache-2.0 | | archived |
  | [D-X-Y/NAS-Bench-201](https://github.com/D-X-Y/NAS-Bench-201) | MIT | | |
  | [RobertTLange/evosax](https://github.com/RobertTLange/evosax) | Apache-2.0 | JAX | active, push 2026-11-07 |
  | [google/evojax](https://github.com/google/evojax) | Apache-2.0 | | archived |
  | [CodeReclaimers/neat-python](https://github.com/CodeReclaimers/neat-python) | BSD-3-Clause | | push 2026-05-23 |
  | [HazyResearch/zoology](https://github.com/HazyResearch/zoology) | Apache-2.0 | MQAR | |
  | [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT) | MIT | | |
  | [ml-explore/mlx-examples](https://github.com/ml-explore/mlx-examples) | MIT | MLX | |
  | [alxndrTL/mamba.py](https://github.com/alxndrTL/mamba.py) | MIT | MLX + PyTorch | |
  | [abeleinin/mlx-xLSTM](https://github.com/abeleinin/mlx-xLSTM) | MIT | MLX | |
  | [D-CSIL/mlx-recurrence](https://github.com/D-CSIL/mlx-recurrence) | MIT | MLX | |

  — [NAS-Bench-Suite-Zero](https://arxiv.org/abs/2210.03230) for the NASLib zerocost-branch note
- FACT: The GitHub API returned "Not Found" for `SamsungLabs/zero-cost-nas` and `automl/NAS-Bench-Suite-Zero` under those names. The Suite-Zero code is in NASLib per the paper. — GitHub API query, 16 Nov 2026

### Inferences
- INFERENCE: Porting effort, from least to most:
  - Low: einspace's CFG and mutation operators (PyTorch nn.Modules → mlx.nn, same structure); AutoML-Zero's FEC and hurdle logic (algorithmic, not framework-bound).
  - Medium: Primer's mutation set (delete/insert/swap/mutate-field/bank-value) over a DNA-like instruction list.
  - High (Metal kernel work): fused kernels for data-dependent scans; reuse mlx-recurrence where possible.
- INFERENCE: The validation strategy for the search algorithm itself is to run the evolution code against NAS-Bench-NLP or NAS-Bench-201 tabular lookups on CPU first. This costs zero GPU time and checks that regularised evolution plus hurdles beats random search at equal budget before trusting it on the laptop's own candidates.

### Gaps
- Licences of the AutoML-Zero subdirectory and of the Primer code release (if separate from tensor2tensor/lingvo) were not individually verified.
- No MLX-based NAS or evolution code was found. Absence is not proof; I ran only a few searches.
