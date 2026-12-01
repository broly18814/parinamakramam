# Recent Novel Sequence-Model Architectures (2021 to Nov 2026) and Ideas That Raise Capability at a Fixed Parameter Count

State of knowledge: 16 November 2026. Each line says FACT (with a source URL) or INFERENCE. "UNVERIFIED" means it comes from prior knowledge and was not re-fetched this session. Check those before citing.
Scope: English and code language modelling. The reader is designing a 1M to 50M parameter, non-standard-Transformer model to train on one Apple M4 Pro laptop.

---

## Q1. State-space and recurrent revivals (S4, Mamba/Mamba-2/Mamba-3, xLSTM, RWKV-7, Hawk/Griffin, minGRU/minLSTM, TTT, linear attention): mechanism, cost per token, small-scale evidence

### Takeaway
Every family that has survived independent use replaces the quadratic token-mixing step with a recurrence that is (a) linear in the state, so training can use a parallel scan or chunked matrix multiplies, and (b) gated by the input, so the model chooses what to keep. Small-scale evidence against a well-tuned Transformer at equal compute is thin and mostly comes from the authors. The clearest small-scale comparison (minGRU, about 3 layers) is on a 1M-token character-level dataset. The 2025-2026 trend is toward "delta-rule" or "learned-update" states (RWKV-7, Gated DeltaNet, Titans, Mamba-3) that edit their memory instead of only decaying and adding to it.

### Cited Findings
**Mamba (selective SSM), Dec 2023**
- FACT: Gu and Dao, submitted 1 Dec 2023, revised 31 May 2024. Core claim: an input-dependent ("selective") state space model fixes "a key weakness" of earlier subquadratic models, their "inability to perform content-based reasoning". "Mamba-3B model outperforms Transformers of the same size" and "matches Transformers twice its size". About 5x higher inference throughput, linear in sequence length. — [arXiv 2312.00752](https://arxiv.org/abs/2312.00752)
- FACT (Mamba-2 / SSD, 31 May 2024, ICML 2024): SSMs and attention variants are both forms of structured semiseparable matrices ("state space duality"). The Mamba-2 core layer is "2-8X faster" than Mamba's. The abstract states SSMs "match or outperform Transformers at small to medium scale". — [arXiv 2405.21060](https://arxiv.org/abs/2405.21060)
- FACT (Mamba-3, submitted 16 Mar 2026, ICLR 2026; Lahoti, Li, Chen, Wang, Bick, Kolter, Dao, Gu): three changes justified from SSM principles: (1) a more expressive recurrence from exponential-trapezoidal discretization; (2) a complex-valued state update for state tracking; (3) a multi-input multi-output (MIMO) formulation that adds accuracy "without raising decode latency". At 1.5B, average downstream accuracy is +0.6 points over Gated DeltaNet, and +1.8 points with MIMO. "Mamba-3 achieves comparable perplexity to Mamba-2 despite using half of its predecessor's state size." The complex update solves synthetic state-tracking tasks that Mamba-2 cannot. — [arXiv 2603.15569](https://arxiv.org/abs/2603.15569); [ICLR 2026 oral](https://iclr.cc/virtual/2026/oral/10010353)
- Cost per token (FACT for the Mamba family): constant memory and constant time per generated token. Training is linear in length via scan or chunked SSD. — [arXiv 2312.00752](https://arxiv.org/abs/2312.00752), [arXiv 2405.21060](https://arxiv.org/abs/2405.21060)

**xLSTM, May 2024 (Beck, Pöppel, ..., Hochreiter)**
- FACT: Introduces "exponential gating with appropriate normalization and stabilization techniques". sLSTM has scalar memory, scalar update, and memory mixing across cells within a head. mLSTM has a matrix memory with a covariance (outer-product) update and no hidden-to-hidden recurrence, so it is fully parallelizable. The authors claim xLSTM performs "favorably" against Transformers and SSMs in performance and scaling. — [arXiv 2405.04517](https://arxiv.org/abs/2405.04517)
- FACT (motivation): The authors name three limits of the classic LSTM: it cannot revise storage decisions, it has limited storage capacity, and it cannot be parallelized because of memory mixing. Exponential gating targets the first, matrix memory the second, and removing recurrence in mLSTM the third. — [arXiv 2405.04517 (HTML)](https://arxiv.org/html/2405.04517)
- GAP: The 125M/350M/1.3B SlimPajama perplexity table was not in the fetched portion of the paper.

**Hawk / Griffin (Google DeepMind), 29 Feb 2024**
- FACT: Hawk is "an RNN with gated linear recurrences" (the RG-LRU). Griffin is a hybrid of gated linear recurrences and local (sliding-window) attention. "Hawk exceeds the reported performance of Mamba on downstream tasks". "Griffin matches the performance of Llama-2 despite being trained on over 6 times fewer tokens." — [arXiv 2402.19427](https://arxiv.org/abs/2402.19427)

**RWKV-7 "Goose", 18 Mar 2025**
- FACT: "constant memory usage and constant inference time per token". It introduces "a newly generalized formulation of the delta rule with vector-valued gating and in-context learning rates, as well as a relaxed value replacement rule". It "can perform state tracking and recognize all regular languages, while retaining parallelizability of training". The authors say this exceeds Transformers under standard complexity conjectures (TC^0). Four models from 0.19B to 2.9B were trained on a 3.1T-token corpus. Code and weights are Apache 2.0. — [arXiv 2503.14456](https://arxiv.org/abs/2503.14456)
- UNVERIFIED: RWKV v4 (arXiv 2305.13048, 2023) used a linear-attention-like "WKV" time mix with a learned per-channel exponential decay. v5/v6 ("Eagle/Finch", 2024) added matrix-valued states and data-dependent decay. These were not fetched this session.

**minGRU / minLSTM ("Were RNNs All We Needed?"), 2 Oct 2024 (Feng, Tung, Ahmed, Bengio, Hajimirsadeghi)**
- FACT: Equations. minGRU: h_t = (1−z_t)⊙h_{t−1} + z_t⊙h̃_t, with z_t = σ(Linear(x_t)) and h̃_t = Linear(x_t). minLSTM: h_t = f'_t⊙h_{t−1} + i'_t⊙h̃_t, with f', i' the forget and input gates normalized to sum to 1. All gates depend only on x_t, not on h_{t−1}, so the recurrence is linear and can be computed with a parallel scan. — [arXiv 2410.01201 (HTML)](https://arxiv.org/html/2410.01201)
- FACT: Parameter counts. minGRU is O(2·d_h·d_x) versus O(3·d_h(d_x+d_h)) for GRU, which is about 33% of GRU's parameters at expansion α=1 and 13% at α=4. minLSTM is about 38% of LSTM's parameters at α=1. — [arXiv 2410.01201 (HTML)](https://arxiv.org/html/2410.01201)
- FACT: Speed. At sequence length 512 on a T4 GPU, minGRU is about 175x faster per training step than GRU and minLSTM about 235x faster than LSTM. Absolute step times are minGRU 2.72 ms, minLSTM 2.97 ms, Mamba 2.71 ms. The min-variants use about 88% more memory than the classic RNNs. — [arXiv 2410.01201 (HTML)](https://arxiv.org/html/2410.01201)
- FACT (small-scale LM evidence, the most relevant for a 1M to 50M model): Shakespeare character-level data (1,003,854 training tokens), nanoGPT setup, 3 layers, embedding dimension 384, 5k steps. Test loss: minGRU 1.548, minLSTM 1.555, Mamba 1.575, Transformer 1.547. The Transformer needed about 2.5x more steps to reach comparable loss and then overfit. — [arXiv 2410.01201 (HTML)](https://arxiv.org/html/2410.01201)
- FACT (stated limitation): Experiments ran on 16 GB P100/T4-class GPUs. "These hardware constraints impacted our ability to perform large-scale experiments." — [arXiv 2410.01201 (HTML)](https://arxiv.org/html/2410.01201)

**Test-Time Training (TTT) layers, 5 Jul 2024 (Sun et al.)**
- FACT: Mechanism. The hidden state is the weight matrix W of an inner model f. For each token, take one gradient step on the self-supervised loss ℓ(W;x_t) = ‖f(θ_K x_t; W) − θ_V x_t‖². The output is z_t = f(θ_Q x_t; W_t). Mini-batch TTT uses a batch size of 16 tokens, and a "dual form" computes it with matrix multiplies. TTT-Linear uses a linear f. TTT-MLP uses a 2-layer MLP with 4x hidden size and GELU. — [arXiv 2407.04620 (HTML)](https://arxiv.org/html/2407.04620)
- FACT: Theorem 1 says that with a linear f, batch gradient descent, η=1/2 and W_0=0, a TTT layer equals (unnormalized) linear attention. In the 125M Pile ablation, the step from linear attention (perplexity 15.91) to TTT-Linear with a Mamba backbone (11.09) gets its biggest gain from moving from batch to mini-batch TTT. — [arXiv 2407.04620 (HTML)](https://arxiv.org/html/2407.04620)
- FACT: Experiments cover 125M to 1.3B parameters. At 2k context TTT-Linear is comparable to Mamba. At 8k to 32k both TTT variants beat Mamba, which "stops improving after 16k". Code is public in JAX and PyTorch. — [arXiv 2407.04620](https://arxiv.org/abs/2407.04620); [ttt-lm-pytorch](https://github.com/test-time-training/ttt-lm-pytorch); [ttt-lm-jax](https://github.com/test-time-training/ttt-lm-jax)

**Comparative baselines from the Titans paper (small to medium scale)**
- FACT: Wikitext perplexity at 340M params / 15B tokens: Transformer++ 31.52, Mamba 30.83, DeltaNet 28.65, TTT 27.44, Gated DeltaNet 27.01, Titans (MAL) 24.69, Titans (MAG) 25.07. At 760M / 30B: Transformer++ 25.21, Mamba 28.12, Gated DeltaNet 21.18, Titans (MAG) 18.61. — [arXiv 2501.00663 (HTML)](https://arxiv.org/html/2501.00663). Caveat: these are author-run baselines, not independent ones.

**Older or unfetched items**
- UNVERIFIED: S4 (Gu, Goel, Ré, arXiv 2111.00396, Nov 2021) introduced structured state space sequence layers with HiPPO initialization. It was strong on Long Range Arena but weaker than Transformers on language until data-dependent ("selective") parameters arrived in Mamba.
- UNVERIFIED: Hyena (Poli et al., arXiv 2302.10866, Feb 2023) replaces attention with implicit long convolutions interleaved with multiplicative gating.
- FACT (Gated DeltaNet, submitted 9 Dec 2024, revised 6 Mar 2025; Yang, Kautz, Hatamizadeh, NVIDIA): combines gating, which can quickly clear memory, with the delta rule, which makes "targeted updates" (precise memory edits). Comes with a hardware-efficient parallel training algorithm. The authors claim it beats Mamba2 and DeltaNet on LM, reasoning, in-context retrieval, length extrapolation and long context. Hybrids with sliding-window attention or Mamba2 layers improve further. It is the strongest non-Titans baseline in the Titans and Mamba-3 papers cited above. — [arXiv 2412.06464](https://arxiv.org/abs/2412.06464)

### Inferences
- INFERENCE: The field has converged on a single "linear recurrence" template: S_t = A_t ⊙ S_{t−1} + B_t(x_t), y_t = C_t(x_t)·S_t. The families differ mainly in three choices. (a) The structure of A_t: scalar, diagonal, complex (Mamba-3), or identity-minus-rank-1 as in the delta rule (RWKV-7, DeltaNet). (b) Whether A and B depend on the input (selectivity). (c) Whether the state is a vector or a matrix (outer-product memory). This gives a compact search space for a novel small model.
- INFERENCE: At 1M to 50M parameters on a laptop, minGRU/minLSTM-style input-only gating is the cheapest and simplest recurrence and was competitive with a Transformer on character-level LM. The evidence comes from one small dataset and is not independently confirmed.
- INFERENCE: Delta-rule updates (memory that edits a key's value rather than only adding to it) are the recurring 2025-2026 ingredient behind improvements in state tracking and recall (RWKV-7, Gated DeltaNet, Titans, and arguably TTT).

### Gaps
- No independent, equal-compute comparison of these recurrences against a modern Transformer++ at 10M to 50M parameters on English or code was found this session. Most small-scale numbers are author-run.
- The xLSTM 125M perplexity numbers and RWKV-7's smallest-model (0.19B) comparison numbers were not extracted.
- Apple-Silicon (MPS/MLX) speed for parallel scans was not researched. Custom CUDA kernels for Mamba and Gated DeltaNet do not run on Apple Silicon.

---

## Q2. Recursive and iterative-depth models (Universal Transformer, ALBERT, looped transformers, HRM, TRM, Huginn): what gives the gain, and does it apply to language modelling?

### Takeaway
For HRM and TRM, the independent evidence says most of the gain comes from deep supervision with an outer refinement loop: the answer and latent state are carried and re-refined across supervision steps, each with its own loss. Test-time augmentation and voting, plus per-puzzle identity embeddings, add more. The "hierarchical, brain-inspired" two-module design contributes little. These models are supervised, single-answer solvers for grid puzzles. Neither paper evaluates language modelling. For language, the relevant evidence is recurrent-depth LMs (Huginn, 3.5B), which scale test-time compute by iterating a shared block.

### Cited Findings
**HRM (Hierarchical Reasoning Model), 26 Jun 2025 (Wang et al., Sapient Intelligence)**
- FACT: "a novel recurrent architecture that attains significant computational depth". Two interdependent recurrent modules, a slow high-level planner and a fast low-level computation module, run "sequential reasoning tasks in a single forward pass". 27M parameters, about 1,000 training samples, "operates without pre-training or CoT data". The paper claims near-perfect Sudoku and maze results and that HRM outperforms much larger models on ARC. The latest arXiv revision is v4, dated 30 Sep 2026. — [arXiv 2506.21734](https://arxiv.org/abs/2506.21734)

**ARC Prize team's HRM analysis, 15 Aug 2025 (independent)**
- FACT: Verified semi-private scores are ARC-AGI-1 32% and ARC-AGI-2 2%. — [ARC Prize blog](https://arcprize.org/blog/hrm-analysis)
- FACT: "The 'hierarchical' architecture had minimal performance impact when compared to a similarly sized transformer." A same-size Transformer came within about 5 points without tuning. — [ARC Prize blog](https://arcprize.org/blog/hrm-analysis)
- FACT: "the refinement outer loop is an essential driver for HRM's performance." Going from 1 to 2 outer loops added about 13 points, and going from 1 to 8 loops roughly doubled public-eval performance. — [ARC Prize blog](https://arcprize.org/blog/hrm-analysis)
- FACT: "the large majority of the performance is driven by training on the tasks seen at evaluation time". Training only on the 400 evaluation tasks gave 31% pass@2, versus 41% in the paper. — [ARC Prize blog](https://arcprize.org/blog/hrm-analysis)
- FACT: Using 300 augmentations instead of 1,000 gives near-maximum performance. The `puzzle_id` embedding means "the model can only be applied on puzzles with `puzzle_id`s it has seen at training time." — [ARC Prize blog](https://arcprize.org/blog/hrm-analysis)

**TRM (Tiny Recursive Model), 6 Oct 2025 (Alexia Jolicoeur-Martineau, Samsung SAIL Montreal)**
- FACT: "With only 7M parameters, TRM obtains 45% test-accuracy on ARC-AGI-1 and 8% on ARC-AGI-2". A "single tiny network with only 2 layers" replaces HRM's two networks. — [arXiv 2510.04871](https://arxiv.org/abs/2510.04871)
- FACT: Algorithm. The state is an embedded input x, a current answer y, and a latent z. First, z is updated n=6 times from (x, y, z). Then y is updated from (y, z). This whole cycle runs T=3 times: T−1 times without gradients and once with full backpropagation through the cycle. Effective depth is T(n+1)·2 layers = 42. Up to N_sup=16 deep-supervision steps carry detached y and z forward. A simplified ACT learns only a halting probability, trained with BCE on whether the current answer is correct, which removes HRM's second forward pass. Weights use an EMA (decay 0.999). Hidden size 512. — [arXiv 2510.04871 (HTML)](https://arxiv.org/html/2510.04871)
- FACT: Sudoku-Extreme ablation (accuracy %). TRM 87.4 (5M) and HRM 55.0 (27M). Variants of TRM: with ACT 86.1; separate f_H/f_L networks 82.4 (10M); no EMA 79.9; 4 layers with n=3 79.5 (10M); self-attention instead of MLP 74.7; T=2, n=2 73.7; 1-step gradient (HRM's approximation) 56.5. Single z 71.9 and multi-scale z 77.6, versus the two-latent (y, z) design's 87.4. — [arXiv 2510.04871 (HTML)](https://arxiv.org/html/2510.04871)
- FACT: Final results. HRM (27M): Sudoku 55.0, Maze-Hard 74.5, ARC-1 40.3, ARC-2 5.0. TRM-Att (7M): 74.7 / 85.3 / 44.6 / 7.8. TRM-MLP (5M): Sudoku 87.4, but it fails on 30x30 grids. — [arXiv 2510.04871 (HTML)](https://arxiv.org/html/2510.04871)
- FACT: Design reasoning. Adding layers reduced generalization, which the author attributes to overfitting on scarce data, and the paper says it has no theory for this. "2 layers + more recursion" was best. MoE, weight tying, TorchDEQ fixed-point solving, and removing ACT did not help. TRM and HRM give one deterministic answer per input. Extending them to generative tasks is listed as future work. No language tasks are evaluated. — [arXiv 2510.04871 (HTML)](https://arxiv.org/html/2510.04871)
- FACT (as cited inside the TRM paper): deep supervision roughly doubled accuracy (19% to 39%), while recursive hierarchical reasoning added only 35.7% to 39.0%. — [arXiv 2510.04871 (HTML)](https://arxiv.org/html/2510.04871)

**Independent TRM analysis, Dec 2025 (revised Jan 2026)**
- FACT: A 1000-sample augmentation-voting pipeline adds about 11 points of Pass@1 over single-pass inference. Replacing the correct puzzle ID with a blank or random token makes accuracy collapse. "most of the final accuracy is achieved at the first recursion step". The authors conclude that TRM's ARC-AGI-1 results come from "efficiency, task-specific conditioning, and aggressive test-time compute, rather than from arbitrarily deep internal reasoning dynamics". — [arXiv 2512.11847](https://arxiv.org/abs/2512.11847v1)

**Recurrent-depth language model (Huginn), 7 Feb 2025 (Geiping et al.)**
- FACT: "Our model works by iterating a recurrent block, thereby unrolling to arbitrary depth at test-time." Trained at 3.5B parameters on 800B tokens, it reports reasoning gains "sometimes dramatically, up to a computation load equivalent to 50 billion parameters". It needs no CoT data and works with small context windows. — [arXiv 2502.05171](https://arxiv.org/abs/2502.05171)

**Older weight-sharing work**
- UNVERIFIED: The Universal Transformer (Dehghani et al., arXiv 1807.03819, 2018) shares one block across depth and adds per-position ACT halting. ALBERT (Lan et al., arXiv 1909.11942, 2019) shares all layer weights and factorizes embeddings to cut parameters. ALBERT's sharing reduces parameters but at equal compute generally does not beat an unshared model of the same size.

### Inferences
- INFERENCE: The transferable principle is "a small shared block, many iterations, a loss at every outer step, and state (answer plus latent) carried across steps". Recursion buys effective depth without parameters. Deep supervision makes that depth trainable and usable. For autoregressive LM, a per-iteration loss would mean predicting the next token after each outer iteration, as in early-exit or "loss at every loop" training. That idea is not directly validated for LM in these sources.
- INFERENCE: Stopping gradients through the early iterations and backpropagating only through the last full cycle (TRM's T−1 no-grad cycles) is a memory-saving trick. It suits a 24-48 GB unified-memory laptop.
- INFERENCE: Puzzle-ID conditioning and test-time augmentation make up much of the ARC gain and have no analogue in open-ended language modelling. Expect much smaller gains on LM.
- INFERENCE: TRM's finding that adding layers hurts on small data is consistent with an "iterate a tiny block" design at 1M to 50M parameters, but it was shown on about 1k-example supervised puzzle tasks, not on next-token prediction over large corpora.

### Gaps
- No primary source showed HRM- or TRM-style deep supervision improving language-model perplexity at small scale.
- The Universal Transformer and ALBERT equal-compute numbers were not fetched this session.
- (Resolved) FACT: official TRM code is at [SamsungSAILMontreal/TinyRecursiveModels](https://github.com/SamsungSAILMontreal/TinyRecursiveModels). It is MIT-licensed and the repository is now archived (read-only).

---

## Q3. Models that learn or remember at test time (Titans, Nested Learning / HOPE, TTT, memory layers, CTM, Hopfield, liquid networks)

### Takeaway
"Learning at test time" has become a concrete layer type. The recurrent state is the weights of a small inner model, updated by a gradient step on a key-to-value reconstruction loss (TTT, Titans, and the 2025 Nested Learning/HOPE generalization). The inner loop can be augmented with momentum, weight decay as forgetting, and multiple update frequencies. Separately, sparse key-value "memory layers" add parameters (not FLOPs) and help most on factual recall. Titans and HOPE have no official code. An independent reimplementation found Titans does not always beat baselines, though its memory module consistently helped attention-only models.

### Cited Findings
**Titans, 31 Dec 2024 (Behrouz, Zhong, Mirrokni, Google)**
- FACT: Mechanism. The memory M is an MLP (L_M ≥ 1 layers; the authors argue depth ≥ 2 is more expressive than linear memory). The loss is ℓ = ‖M_{t−1}(k_t) − v_t‖². "Surprise" is the gradient of that loss. Momentum is S_t = η_t S_{t−1} − θ_t ∇ℓ. Forgetting is M_t = (1−α_t) M_{t−1} + S_t, with data-dependent η, θ, α. Three ways of combining memory with attention are tested: MAC (memory as context), MAG (memory as gate, with sliding-window attention), and MAL (memory as layer). Learnable "persistent memory" tokens are also added. The paper claims context beyond 2M tokens. — [arXiv 2501.00663](https://arxiv.org/abs/2501.00663); [HTML](https://arxiv.org/html/2501.00663)
- FACT: The authors "intend to make the code ... available soon". No official code is confirmed in v1. Deeper memory improves perplexity but slows training. MAL (the common hybrid design) underperforms MAC and MAG. — [arXiv 2501.00663 (HTML)](https://arxiv.org/html/2501.00663)
- FACT (independent check, 10 Oct 2025, Sapienza University of Rome): "Titans Revisited" cites a lack of public code and ambiguous details. Its reimplementation was tested on masked LM, time series and recommendation. Titans does not always beat baselines, which the authors largely attribute to chunking, but "its Neural Memory component consistently improves performance compared to attention-only models". The original study never isolated the contribution of the test-time updates themselves. — [arXiv 2510.09551](https://arxiv.org/html/2510.09551v1)

**Nested Learning / HOPE, Google Research blog 7 Nov 2025, NeurIPS 2025 paper**
- FACT: Nested Learning views "models as a set of smaller, nested optimization problems". Architecture and optimizer are levels of one system, each with its own context flow and update rate. Backpropagation and attention are both modelled as associative memories. The stated aim is to reduce catastrophic forgetting. — [Google Research blog](https://research.google/blog/introducing-nested-learning-a-new-ml-paradigm-for-continual-learning/)
- FACT: HOPE "is a self-modifying recurrent architecture", a Titans variant that adds "continuum memory system" (CMS) blocks. CMS is a spectrum of MLP memories, each updated at a different frequency, generalizing "attention = short-term, FFN = long-term". The blog claims HOPE shows "lower perplexity and higher accuracy compared to modern recurrent models and standard transformers". Baselines include Titans, Samba, Transformer, TTT and Mamba2. The blog gives no parameter counts or numbers, and no code link. — [Google Research blog](https://research.google/blog/introducing-nested-learning-a-new-ml-paradigm-for-continual-learning/); paper PDF: [Nested Learning: The Illusion of Deep Learning Architectures](http://abehrouz.github.io/files/NL.pdf)

**TTT layers**: see Q1. FACT: official code exists. — [ttt-lm-pytorch](https://github.com/test-time-training/ttt-lm-pytorch)

**Memory Layers at Scale, 12 Dec 2024 (Berges, Oğuz, Haziza, Yih, Zettlemoyer, Ghosh, Meta FAIR)**
- FACT: A trainable sparse key-value lookup adds parameters without adding FLOPs. Scaled to 128B memory parameters, with base models up to 8B parameters trained on 1T tokens. Models with the memory layer "outperform dense models with more than twice the computation budget" and beat MoE at matched compute and parameters. Gains are largest on factual tasks. The implementation is fully parallelizable. — [arXiv 2412.09764](https://arxiv.org/abs/2412.09764)
- UNVERIFIED: The lookup uses product keys (Lample et al. 2019), and code is believed to be at github.com/facebookresearch/memory.

**Continuous Thought Machine (CTM), 8 May 2025 (Darlow, Regan, Risi, Seely, Llion Jones, Sakana AI), NeurIPS 2025 spotlight**
- FACT: Two core innovations. (1) Neuron-level temporal processing: each neuron has private weights that process its own recent activation history. (2) Neural synchronization (correlations between neurons over internal "ticks") is used as the latent representation. Tasks are mazes, ImageNet-1K, parity and others. The authors say the aim is to share ideas, not chase state-of-the-art results. The model supports adaptive compute (early stopping on easy inputs). — [arXiv 2505.05522](https://arxiv.org/abs/2505.05522); [project page](https://pub.sakana.ai/ctm/)
- GAP: Language modelling was not evaluated in the abstract. UNVERIFIED: code is believed to be at github.com/SakanaAI/continuous-thought-machines.

**Not fetched this session**
- UNVERIFIED: Hopfield layers ("Hopfield Networks is All You Need", Ramsauer et al., arXiv 2008.02217, 2020) show the modern continuous Hopfield update equals attention.
- UNVERIFIED: Liquid time-constant networks (Hasani et al., arXiv 2006.04439) are continuous-time RNNs with input-dependent time constants. Liquid AI's LFM models (2024-2025) are hybrid production models whose architecture details are only partly published. No small-scale LM evidence was found.
- UNVERIFIED: "Fast weights" (Schmidhuber 1992; Ba et al. 2016) are the conceptual root. Schlag, Irie and Schmidhuber (arXiv 2102.11174, 2021) showed linear Transformers are fast-weight programmers and proposed the delta-rule update that DeltaNet and RWKV-7 later used.

### Inferences
- INFERENCE: Test-time learning is the same "linear recurrence" as Q1, with a nonlinear inner model and an optimizer-shaped update. The ladder runs: linear attention (add k⊗v) → delta rule (correct the prediction for k) → TTT and Titans (a gradient step on an MLP memory, with momentum and decay) → HOPE/CMS (several memories at different update frequencies). Each step adds per-token compute, not parameters. That fits the goal of more capability at a fixed parameter count.
- INFERENCE: Multi-timescale memory (CMS) is a cheap primitive to test at small scale. Update some FFN-like memory blocks every token, others every k tokens, and keep others fixed after training.
- INFERENCE: Memory layers add parameters by design. At a hard 50M cap they trade dense capacity for lookup capacity. They may still help factual recall in a code or language model, but this is untested at that scale.

### Gaps
- HOPE parameter counts and numbers were not extracted (the NL.pdf was not fetched). No HOPE code was found.
- The CTM's language-modelling ability is unknown.
- No source isolated the value of test-time gradient updates themselves versus the extra architecture. "Titans Revisited" explicitly flags this gap.

---

## Q4. Other new families: KAN, energy-based transformers, diffusion LMs, nGPT, differential transformer, 2026 papers

### Takeaway
Of these, the claims with the most independent support are: (a) diffusion LMs extract more from repeated data (a data-efficiency gain, paid for with compute), and (b) differential attention and normalized-hypersphere ideas, whose independent reproductions show real but smaller gains than claimed. KAN loses to MLPs at matched parameters and FLOPs on almost everything except symbolic formula fitting. Energy-based transformers report better scaling rates, but the evidence is author-only.

### Cited Findings
- FACT (KAN criticism, 23 Jul 2024): "KAN or MLP: A Fairer Comparison" controls for parameters and FLOPs. MLPs generally beat KANs on ML, vision, audio and NLP tasks. KAN wins only on symbolic formula representation, an advantage the authors trace to the B-spline activation. "B-spline does not substantially enhance MLP's performance" on other tasks. — [arXiv 2407.16674](https://arxiv.org/abs/2407.16674)
- FACT (original KAN, submitted 30 Apr 2024, ICLR 2025; Liu, Wang, Vaidya, Ruehle, Halverson, Soljačić, Hou, Tegmark): "learnable activation functions on edges" parametrized as splines, with no linear weights. The paper claims smaller KANs match larger MLPs on data fitting and PDE solving, with faster scaling laws and better interpretability. These claims concern scientific and function-fitting tasks, not language modelling. — [arXiv 2404.19756](https://arxiv.org/abs/2404.19756)
- FACT (Energy-Based Transformers, 2 Jul 2025, Gladstone et al.): The model learns an energy over (context, candidate prediction) pairs and predicts by gradient descent on the energy until convergence ("System 2" thinking). The authors claim "up to 35% higher scaling rate" than Transformer++ across data, batch size, parameters, FLOPs and depth, and a 29% larger improvement than Transformer++ from extra inference compute on language tasks. Model sizes were not stated in the abstract, and the evidence is author-only. — [arXiv 2507.02092](https://arxiv.org/abs/2507.02092)
- FACT (nGPT, 1 Oct 2024, NVIDIA): All embeddings, weight matrices and hidden states are unit-normalized on a hypersphere. Each layer moves the representation along the sphere. The authors claim the same accuracy in "4 to 20 times fewer training steps". — [arXiv 2410.01131](https://arxiv.org/abs/2410.01131)
- FACT (nGPT reproductions): NVIDIA's own repository notes that switching from float32 to bf16 "greatly degrades performance of the baseline GPT", so the speedup factors may be "greater than they normally should be". — [github.com/NVIDIA/ngpt](https://github.com/NVIDIA/ngpt). An independent paper (anGPT) finds "still a gap to the reported speedup factors" and notes that adding QK-norm "increases the GPT baseline performance substantially". — [arXiv 2505.22014](https://arxiv.org/pdf/2505.22014). A 2026 paper reports that nGPT does not show learning-rate transfer. — [arXiv 2604.27077](https://www.emergentmind.com/papers/2604.27077)
- FACT (Differential Transformer, 7 Oct 2024, Microsoft/Tsinghua, ICLR 2025 oral): The attention map is the difference of two softmax maps (A1 − λ·A2), which cancels common-mode "attention noise" and gives sparser attention. Claimed gains include better LM quality across sizes and token counts, long-context retrieval, less hallucination, more robust in-context learning, and fewer activation outliers. — [arXiv 2410.05258](https://arxiv.org/abs/2410.05258)
- FACT (diffusion LMs): LLaDA (14 Feb 2025) is a masked-diffusion LM trained from scratch with pre-training and SFT. LLaDA 8B is "competitive with strong LLMs like LLaMA3 8B in in-context learning" and beats GPT-4o on a reversal poem task. — [arXiv 2502.09992](https://arxiv.org/abs/2502.09992)
- FACT (diffusion LMs, data efficiency): "Diffusion Beats Autoregressive in Data-Constrained Settings" estimates that AR models stop benefiting from repeated data at about 15 epochs, versus about 500 for diffusion models, and that the best data-constrained diffusion model beats the best AR model downstream. — [arXiv 2507.15857](https://arxiv.org/html/2507.15857v5). "Diffusion Language Models are Super Data Learners" (Ni et al., Nov 2025) reports a "Crossover" where diffusion LMs beat AR when unique data is limited. The crossover comes earlier for larger models and holds for dense and MoE models. — [arXiv 2511.03276](https://www.emergentmind.com/papers/2511.03276). A secondary summary says the cost is more than 100x the training FLOPs (UNVERIFIED figure).
- FACT (2026 architecture paper): Mamba-3 (ICLR 2026), see Q1. — [arXiv 2603.15569](https://arxiv.org/abs/2603.15569)

### Inferences
- INFERENCE: For a laptop model trained on a limited English or code corpus for many epochs, a masked-diffusion objective is one of the few changes with evidence of more capability from the same parameters and the same unique data. It costs much more compute per unit of learning, and code generation then needs iterative decoding.
- INFERENCE: Avoid KAN layers as an FFN replacement for LM. Spline activations are slower on GPUs and Apple Silicon and lost at matched parameters and FLOPs.
- INFERENCE: nGPT-style normalization shows gains mostly over weak (no-QK-norm, bf16-sensitive) baselines. Adopt QK-norm and careful normalization, but do not expect 4-20x.

### Gaps
- No independent replication of the Energy-Based Transformer scaling claims was found.
- No independent replication of differential attention at less than 100M parameters was found this session.
- 2026 architecture papers beyond Mamba-3 were not systematically surveyed. A search for other notable 2026 papers was not completed.

---

## Q5. Best evidence for quality per parameter or per FLOP at SMALL scale (modded-nanogpt, BabyLM, TinyStories)

### Takeaway
The best-controlled small-scale evidence is the modded-nanogpt speedrun. It is a public, timed, repeatedly re-verified competition to reach 3.28 FineWeb validation loss with a GPT-2-small-class (about 124M) model on 8xH100. Its record fell from 45 min (May 2024) to 0.665 min (30 Aug 2026). Most of the big early gains were architecture and optimizer changes that transfer to small models: Muon, rotary, QK-norm, ReLU², zero-init projections, untied head, value embeddings and skip/U-net connections, logit softcap, and sliding-window schedules. Later records mix in systems tricks and parameter-adding n-gram hash tables. BabyLM winners show that hybrid objectives (GPT-BERT) and diffusion objectives help in data-limited regimes.

### Cited Findings
- FACT (modded-nanogpt, track 1): The target is 3.28 cross-entropy on FineWeb validation with 8xH100. The record is 0.665 min (#92, 30 Aug 2026), down from the 45-min llm.c baseline (#1, 28 May 2024). — [KellerJordan/modded-nanogpt](https://github.com/KellerJordan/modded-nanogpt)
- FACT (record history entries for architecture and optimizer changes, with time and date): #2 tuned LR and rotary embeddings, 31.4 min (06/06/24). #3 Muon optimizer, 24.9 min (10/04/24). #5 padded embeddings, ReLU², zero-init projections, QK-norm, 15.2 min (10/14/24). #8 untied embedding and head, 10.8 min (11/03/24). #9 value and embedding skip connections, momentum warmup, logit softcap, 8.2 min (11/06/24). #11 U-net skips and doubled LR, 7.2 min (11/10/24). #12 FlexAttention with 64K context, 5.03 min. #13 attention window warmup, 4.66 min. #14 value embeddings, 4.41 min (12/04/24). #18 logit softcap 30→15, 3.4 min. #28 sparse attention gate, 2.812 min (08/23/25). #34 "smear" embeddings one position forward, 2.547 min. #41 NorMuon, 2.345 min (10/24/25). #43 cautious weight decay, 2.284 min. #53 multi-token prediction, 1.988 min (12/22/25). #55 gates on value embeddings and skip connection, 1.918 min. #58 paired head attention, 1.820 min (01/07/26). #62 bigram hash embedding, 1.655 min (01/19/26). #73 partitioned hyperconnections, 1.485 min. #81 MUDD skip connections, 1.363 min (04/22/26). #82 learnable XSA, 1.353 min. #85 Lightweight Dynamically Composable MHA, 1.271 min. #88 prefix token prediction auxiliary loss, 1.243 min (07/13/26). #92 sampled softmax, 84.6M-row n-gram table, the ANVIL optimizer, depth reduction, CUDA graphs, 0.665 min (08/30/26). — [KellerJordan/modded-nanogpt](https://github.com/KellerJordan/modded-nanogpt)
- FACT (current README technique list, abridged): rotary, QK-norm, ReLU², zero-init projections ("muP-like"), skip connections from the embedding to every block, extra value embeddings mixed into attention values, a smear module (one-token lookback), sparse attention gate, paired-head attention, a hashed bigram+trigram embedding table, multi-token prediction, gating on value embeddings and skips, exponential decay of the residual stream, asymmetric logit rescale and softcap, long-short sliding windows (Gemma 2 style) with window warmup and YaRN, Muon (Polar Express / NorMuon), cautious weight decay, batch-size and sequence-length schedules, and tail EMA of weights. — [KellerJordan/modded-nanogpt](https://github.com/KellerJordan/modded-nanogpt)
- FACT (track 2, GPT-2 medium): target 2.92 validation loss (350M baseline, 5.8 h). The record is 17.35 min (#18, 31 Dec 2025). — [KellerJordan/modded-nanogpt](https://github.com/KellerJordan/modded-nanogpt)
- FACT (TinyStories, 12 May 2023): Models with fewer than 10M parameters, or a single transformer block, trained on GPT-3.5/4-generated simple stories produce "fluent and consistent stories with several paragraphs" with near-perfect grammar and some reasoning. Coherent English does not need hundreds of millions of parameters when the data distribution is narrow. — [arXiv 2305.07759](https://arxiv.org/abs/2305.07759)
- FACT (BabyLM 2023): The winning architecture was LTG-BERT. — [arXiv 2504.08165](https://www.arxiv.org/pdf/2504.08165) (via search summary; the paper was not fetched in full)
- FACT (BabyLM 2024): GPT-BERT, which trains one model on both masked and causal objectives, was best in both the Strict (100M words) and Strict-Small (10M words) tracks. Its Strict-Small result beat the Strict-track runners-up. — [arXiv 2412.05149](https://arxiv.org/pdf/2412.05149) (via search summary)
- FACT (BabyLM 2025, findings in the Proceedings of the First BabyLM Workshop, Nov 2025): GPT-BERT was used as a baseline. Winners included a diffusion language model (Kosmopoulou et al., 2025), a mixture-of-experts model (Tapaninaho, 2025) and an RL-based interactive approach (Martins et al., 2025). — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28) (via search summary; the PDF fetch returned 404, so per-track winners were not confirmed)
- FACT (Muon, blog 8 Dec 2024, Keller Jordan): applies SGD-momentum to 2D hidden-layer weights, then approximately orthogonalizes the update with 5 Newton-Schulz iterations (the nearest semi-orthogonal matrix, without an SVD). Embeddings, the output head, and scalar or vector parameters use AdamW. Reported results: NanoGPT speedrun 1.35x faster; a 1.5B model reached GPT-2-XL-level HellaSwag in about 10 versus 13.3 8xH100-hours compared with AdamW. FLOP overhead is estimated (not measured) at under 1%. The author's caveat is that much of the evidence is community speedrun results, not a peer-reviewed study. — [kellerjordan.github.io/posts/muon](https://kellerjordan.github.io/posts/muon/)
- UNVERIFIED: Moonshot's "Muon is Scalable" (arXiv 2502.16982) reported about 2x compute efficiency over AdamW at larger scale. Not fetched this session.
- FACT (Value Residual Learning / ResFormer, submitted 23 Oct 2024, revised 8 Jun 2025; Zhou, Wu, Jiang, Obeid, Lan): adds value-residual connections (the first layer's values fed to later layers) alongside hidden-state residuals. The paper claims equal validation loss with about 16.11% fewer parameters and about 20.3% less training data, at similar memory and compute. Its SVFormer variant shares the first layer's values across all layers and nearly halves the KV cache. — [arXiv 2410.17897](https://arxiv.org/abs/2410.17897). INFERENCE: this is the most direct "same quality, fewer parameters" claim among the speedrun-style tricks, but it is author-reported and was tested on Transformers only.

### Inferences
- INFERENCE: The speedrun optimizes wall-clock time on H100s, not parameters. Tricks that add parameters (n-gram hash tables, 84.6M-row tables, value embeddings) or that are pure systems work (FP8, CUDA graphs, kernels) do not directly serve a fixed 1M to 50M parameter budget on an M4 Pro. Ranked by likely transfer: Muon or NorMuon for matrix weights; QK-norm; ReLU²; zero-init output projections; logit softcap; U-net and embedding-to-every-block skips with learned gates; value residuals (at small cost if shared); smear one-token lookback (a cheap local-mixing primitive); multi-token prediction auxiliary loss; tail weight EMA.
- INFERENCE: Many of these are not Transformer-specific (Muon, ReLU², zero-init, softcap, skip gates, multi-token prediction, EMA). They can be grafted onto a recurrent or recursive novel architecture.
- INFERENCE: BabyLM results suggest that in a data-limited regime, the training objective (hybrid masked/causal, diffusion) can matter as much as the token mixer.

### Gaps
- Exact per-trick deltas in validation loss at a fixed step count are scattered across the speedrun's PRs and logs and were not extracted.
- BabyLM 2025 per-track winners and their scores were not confirmed (the PDF fetch failed).
- No source tested the speedrun tricks at 1M to 50M parameters specifically.

---

## Q6. Common design principles across these inventions (seeds for a search space of primitives)

### Takeaway
The successful inventions of 2021-2026 reuse a small set of moves. (1) Replace all-pairs mixing with a gated linear recurrence that can be computed by a parallel scan. (2) Make the gates and update depend on the input. (3) Turn the state into a matrix or small-network "fast weight" updated by an error-correcting (delta or gradient) rule. (4) Separate fast and slow timescales. (5) Reuse one small block across many iterations and supervise every outer iteration. (6) Put normalization and gating everywhere to keep deep or recurrent computation stable. (7) Spend extra compute at inference (iterations, energy minimization, diffusion steps) rather than extra parameters.

### Cited Findings
- FACT: Input-dependent ("selective") recurrence parameters were what let SSMs do content-based reasoning. — [arXiv 2312.00752](https://arxiv.org/abs/2312.00752)
- FACT: Removing the hidden-state dependence from the gates (minGRU/minLSTM) makes the recurrence scan-parallelizable and cuts parameters by 62-87% versus GRU/LSTM. — [arXiv 2410.01201 (HTML)](https://arxiv.org/html/2410.01201)
- FACT: Delta-rule and in-context-learning-rate state updates give state tracking and recognition of all regular languages (RWKV-7). — [arXiv 2503.14456](https://arxiv.org/abs/2503.14456)
- FACT: The hidden state as an inner model trained by one gradient step per token (TTT) generalizes linear attention (Theorem 1). — [arXiv 2407.04620 (HTML)](https://arxiv.org/html/2407.04620)
- FACT: Momentum ("past surprise") and adaptive forgetting (weight decay) in the inner update (Titans). — [arXiv 2501.00663 (HTML)](https://arxiv.org/html/2501.00663)
- FACT: Multiple memory modules updated at different frequencies, the "continuum memory system" (HOPE). — [Google Research blog](https://research.google/blog/introducing-nested-learning-a-new-ml-paradigm-for-continual-learning/)
- FACT: Complex-valued (rotational) state transitions for state tracking, and MIMO for more compute per state byte (Mamba-3). — [arXiv 2603.15569](https://arxiv.org/abs/2603.15569)
- FACT: One 2-layer block recursed with deep supervision beat a 27M two-network model while using 5-7M parameters. More layers hurt on small data. — [arXiv 2510.04871 (HTML)](https://arxiv.org/html/2510.04871); deep supervision and outer refinement were the main drivers — [ARC Prize blog](https://arcprize.org/blog/hrm-analysis)
- FACT: Iterating a recurrent block at test time scales reasoning compute without more parameters (Huginn). — [arXiv 2502.05171](https://arxiv.org/abs/2502.05171)
- FACT: Sparse lookup memory adds capacity without FLOPs (Meta). — [arXiv 2412.09764](https://arxiv.org/abs/2412.09764)
- FACT: Noise-cancelling attention via the difference of two softmaxes. — [arXiv 2410.05258](https://arxiv.org/abs/2410.05258). Hypersphere normalization of all states. — [arXiv 2410.01131](https://arxiv.org/abs/2410.01131)
- FACT: Hybrids of recurrence and local attention (Griffin). — [arXiv 2402.19427](https://arxiv.org/abs/2402.19427). Titans' MAG (gate between sliding-window attention and neural memory) was its best variant at 760M. — [arXiv 2501.00663 (HTML)](https://arxiv.org/html/2501.00663)

### Inferences (candidate primitive search space for a 1M to 50M laptop model)
- INFERENCE: **Token mixer primitives.** (a) minGRU-style scalar or diagonal gated scan. (b) Matrix-state delta-rule update with input-dependent β (learning rate) and α (decay), as in Gated DeltaNet and RWKV-7. (c) A complex or rotational diagonal transition (a Mamba-3 idea, cheap to emulate with paired real channels, i.e. a RoPE-like rotation in the state). (d) A tiny MLP fast-weight memory updated by one gradient step per chunk (TTT/Titans), with momentum and decay. (e) Short sliding-window attention or "smear" one-token lookback for exact local copying. (f) A gate between (b-d) and (e), as in Titans' MAG and Griffin.
- INFERENCE: **Depth primitives.** A shared block iterated K times. Supervise the answer or the next-token logits after each outer iteration. Run no-grad warm-up iterations and backpropagate only through the last cycle. Carry two state streams (a "draft answer" y and a "scratch" latent z) as in TRM. Use a learned halting head for adaptive K at inference.
- INFERENCE: **Timescale primitives.** CMS-style FFN memories updated every 1, k and k² tokens. Gates and decays initialized across a spread of timescales.
- INFERENCE: **Stability and training primitives** (from the speedrun, architecture-agnostic): QK-norm or state-norm, ReLU², zero-init output projections, logit softcap, learned-gated skip connections from the embedding to every iteration, Muon/NorMuon for matrices with Adam for gains and embeddings, weight EMA, and a multi-token-prediction auxiliary loss.
- INFERENCE: **Objective primitives.** Next-token prediction; masked diffusion, which repeats data better; or the hybrid masked+causal GPT-BERT objective for data-limited corpora.
- INFERENCE: A defensible "novel but evidence-backed" small design: a weight-shared recursive stack (TRM-style, 2-4 unique layers iterated) whose mixer is a gated delta-rule matrix memory plus a 1-token smear or short local window. Train it with per-iteration losses, Muon, and speedrun stabilizers. Each piece has primary-source support. The combination is untested, so it needs an equal-compute ablation against a speedrun-tuned small Transformer baseline.

### Gaps
- No single source compares these primitives against each other at 1M to 50M parameters at equal FLOPs. That comparison is the main experiment the project would need to run itself.
- Apple-Silicon throughput for scans, delta-rule chunked kernels, and per-token inner gradient steps is unknown. FlashAttention, Triton and CUDA kernels used by the reference code do not run on MPS. MLX or pure-PyTorch chunked formulations would be needed.
