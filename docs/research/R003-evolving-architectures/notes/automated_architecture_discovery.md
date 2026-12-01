# Automated Discovery of New Neural Network Architectures and Learning Algorithms (state of knowledge as of 16 November 2026)

Conventions: every bullet under "Cited Findings" is a FACT taken from the linked primary source (paper PDF/abstract, official repo, or the GitHub API). Every bullet under "Inferences" is an INFERENCE (my reasoning, not stated by a source). Dates are the arXiv first-submission date, with the latest version date where it matters. Licences were read from the GitHub API `license.spdx_id` field on 16 Nov 2026 unless stated otherwise. Paper numbers were read from the papers' own PDFs.

Reader's target setting (for the inferences): one Apple M4 Pro laptop with 48 GB unified memory; evolutionary search over low-level ops (add, multiply, nonlinearities, learned linear maps, normalisation, time-shift/scan, memory read/write); models of about 1M-50M parameters; language/code modelling.

---

## 1. AutoML-Zero (Real et al., 2020) and its descendants (optimizers, RL algorithms, normalisation layers)

### Takeaway
AutoML-Zero is the cleanest "from primitives" search ever published: programs of Setup/Predict/Learn instructions over scalar/vector/matrix memory, 65 ops, regularized evolution. From empty programs it rediscovered linear regression, 2-layer nets trained by backprop, and tricks like normalized gradients and weight averaging. But it needed about 10,000 CPU processes for 5 days per main experiment, and it only ran on tiny binary-classification proxies (8-256 input features, one example at a time, no batches). The most impactful descendant is Lion (2023), a symbolic-program search for an optimizer. Lion's search used ~3K TPUv2-days, and Lion transferred to large models.

### Cited Findings
**Search space (AutoML-Zero, arXiv 2003.03384, 6 Mar 2020)**
- An ML algorithm is a program with three component functions, Setup, Predict and Learn, which do initialization, prediction and learning. "The instructions in these functions apply basic mathematical operations on a small memory". The op and memory addresses of each instruction, and the size of each component function, are free parameters of the search space — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Memory has separate address spaces for scalar, vector and matrix variables (s1, v1, m1, ...). Each instruction has an op (e.g. "multiply a scalar with a vector"), input/output addresses and, for some ops, real-valued constants (e.g. µ and σ for random init). "Suppl. Section S2 contains the full list of 65 ops." — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- In the main "minimal human input" experiments, "Number of possible ops: 7/ 58/ 58 for Setup/ Predict/ Learn" — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Sparsity: good algorithms for "even a trivial task can be as rare as 1 in 10^12", so random search fails and evolution vastly outperforms it as task difficulty grows — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Stated limitation: "we process one example at a time, so discovering techniques that work on batches of examples (like batch-norm) would require adding loops or higher-order tensors". Also, "a multi-layer neural network can only be found by discovering each layer independently; the addition of loops or function calls could make it easier" — [AutoML-Zero](https://arxiv.org/abs/2003.03384)

**Search method and mutation operators**
- The search uses regularized evolution. The population of P algorithms starts empty ("none of the three component functions has any instructions"). Tournament selection picks T<P at random and takes the best as parent. The child replaces the oldest member — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- There are three mutation types: "(i) insert a random instruction or remove an instruction at a random location in a component function, (ii) randomize all the instructions in a component function, or (iii) modify one of the arguments of an instruction by replacing it with a random choice (e.g. 'swap the output address' or 'change the value of a constant')" — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Settings: "Generally, we use T=10, 100 ≤ P ≤ 1000. Each child algorithm is mutated with probability U=0.9. Run time: 5 days." — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Functional equivalence checking (FEC): the predictions after 10 training and 10 validation steps on fixed examples are "truncated and hashed into a fingerprint" to skip re-evaluating duplicates. This gives a "4x speedup". Hurdles (from So et al. 2019) add "further 5x throughput". Throughput: "2k–10k algorithms/second/cpu core" (the abstract says "10,000 models/second/cpu core") — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Parallelism: worker processes, each with its own P-sized population on "a commodity CPU core", exchange models through random migration. "Typically, 100<W<1000", and the CIFAR-10 experiments used "W=10k". Some workers search on projected binary MNIST for diversity — [AutoML-Zero](https://arxiv.org/abs/2003.03384)

**Proxy tasks / fitness**
- The main tasks are binary classification on CIFAR-10/MNIST class pairs (45 pairs, 8000 train/2000 valid each). There are 36 search pairs and 9 held-out selection pairs. "Features are projected to 8 ≤ F ≤ 256 dim. Each evaluation is on 1 ≤ D ≤ 10 tasks." — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Warm-up experiments used regression tasks with 1000 train/100 valid examples of 8-dim features. A "teacher" network labels the data as L(x)=u·ReLU(Mx) — [AutoML-Zero](https://arxiv.org/abs/2003.03384)

**What was discovered**
- With D=100 teacher tasks, evolution "not only discovers the forward pass, but also 'invents' backpropagation code to learn the weights" (Figure 5: a 2-layer ReLU net with manual-looking gradient code) — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- On CIFAR-10 class pairs, evolved algorithms included "multiplicative interactions, normalized gradient and weight averaging". When data was scarce, "dropout-like operations emerge", and "learning rate decay appears" when the task needs faster convergence — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Final result (5 seeds, constants re-tuned): the best evolved algorithm reached 84.06 ± 0.10% on binary CIFAR-10. Baselines: logistic regression 77.65 ± 0.22%, and a 2-layer fully connected net 82.22 ± 0.17%. The evolved algorithm beat the hand-designed reference in 13 of 20 experiments — [AutoML-Zero](https://arxiv.org/abs/2003.03384)

**Code and licence**
- Code: https://github.com/google-research/google-research/tree/master/automl_zero. It is C++ built with Bazel (bazel ≥2.2.0, g++ ≥9), with Python dataset scripts and protobuf configs. The demo "typically" rediscovers gradient-descent linear regression in under 5 minutes on 1 CPU. The baseline search takes 12–18 hours on one process, and generating the binary CIFAR-10 data takes about 1 hour. "Parallelising is left to the user." — [automl_zero README](https://github.com/google-research/google-research/tree/master/automl_zero)
- The parent google-research/google-research repository is Apache-2.0. The automl_zero README itself does not state a licence — [GitHub repo](https://github.com/google-research/google-research)

**Follow-ups**
- Lion, "Symbolic Discovery of Optimization Algorithms" (arXiv 2302.06675, 13 Feb 2023; v4 May 2023):
  - Program search space: a `train` function with "45 common math functions, most of which corresponds to a function in NumPy" plus `interp(x,y,a)`.
  - Three mutations: insert a statement, delete a statement, modify an argument.
  - Regularized evolution, warm-started from AdamW, with "a tournament size of two and a population size of 1K". Restarts are used because of high fitness variance.
  - Abstract execution prunes redundant statements and hashes programs. The cache hit rate was "89.1 ± 0.6%", giving "∼10x reduction on the search cost". "69.8 ± 1.9% redundant statements" remained towards the end of the search.
  - Compute: each proxy eval takes "one TPU V2 chip within 20min". "Each search experiment utilizes 100 TPU V2 chips and runs for ∼72h", covering 200-300K programs, for "a total cost of ∼3K TPU V2 days".
  - Random search over 2M programs stayed "significantly inferior to AdamW".
  - The discovered update keeps only momentum and applies `sign(interp(g, m, β1))`. Gains were reported on ViT, diffusion and LM, and the authors identify settings where "improvements are small or not statistically significant".
  — [Lion paper](https://arxiv.org/abs/2302.06675)
- Lion's proxy-to-target gap: "target tasks can be > 10^4 x larger and require days of training on 512 TPU V4 chips". The authors select programs on larger "meta-validation" tasks to fight meta-overfitting — [Lion paper](https://arxiv.org/abs/2302.06675)
- "Evolving Reinforcement Learning Algorithms" (arXiv 2101.03958, 8 Jan 2021) searches over computational graphs that compute the loss for value-based RL. From scratch on classic control/gridworld it "rediscovers the temporal-difference (TD) algorithm". Bootstrapped from DQN, it found variants that generalize to Atari — [Co-Reyes et al.](https://arxiv.org/abs/2101.03958)
- EvoNorms (arXiv 2004.02967, 6 Apr 2020) evolve joint normalization-activation layers "starting from basic mathematical functions" such as addition, multiplication and statistical moments. They use "efficient rejection protocols" and multi-objective evolution across many architectures to prevent overfitting. Some EvoNorms do not center feature maps or use explicit activations, and they transferred to Mask R-CNN and BigGAN — [EvoNorm](https://arxiv.org/abs/2004.02967)
- AutoRobotics-Zero (arXiv 2307.16890, 31 Jul 2023) is "a method based on AutoML-Zero". It evolves control policies as "a linear register machine" for a simulated quadruped — [ARZ](https://arxiv.org/abs/2307.16890)
- Swish (arXiv 1710.05941, 2017) is an earlier primitive-level discovery: exhaustive plus RL search over activation functions found f(x)=x·sigmoid(βx) — [Searching for Activation Functions](https://arxiv.org/abs/1710.05941)

### Inferences
- INFERENCE: AutoML-Zero's compute is the single biggest obstacle for a laptop. "W=10k" processes for "5 days" is on the order of 10^6 CPU-core-hours per main experiment. A 12-14-core laptop CPU is roughly 3-4 orders of magnitude short, unless the space is narrowed a lot (as the README demo does) or seeded with a working model.
- INFERENCE: The techniques that transfer directly to the reader's design are cheap and high-value:
  - FEC/fingerprint hashing of outputs on a fixed mini-batch. Lion reports ~10x saving from caching, and AutoML-Zero 4x.
  - Allowing redundant (non-output-affecting) instructions as stepping stones.
  - Hurdles/successive halving.
  - Warm-starting from a known-good program. Lion started from AdamW; Primer and ET started from the Transformer.
- INFERENCE: AutoML-Zero's per-example, no-batch, no-loop design is exactly the limitation the reader's search must fix for sequence modelling. It needs a time axis plus scan/shift ops and loops or function calls (the paper names these itself). Primer's TF-primitive space, which includes CUM_SUM/CUM_PROD and causal convs, is closer to what is needed.

### Gaps
- I did not verify any official JAX/Brax/MLX reimplementation of AutoML-Zero. An arXiv search for "AutoML-Zero" (Nov 2026) returned only the original paper and ARZ among direct descendants. I found no reliable source for a maintained Python/JAX port.
- I did not extract the total compute for "Evolving RL Algorithms" or EvoNorm.
- The exact Lion code path (commonly google/automl/lion) was not verified by me. The google/automl repo is Apache-2.0 per the GitHub API.

---

## 2. Evolved Transformer (So et al., 2019) and Primer (So et al., 2021)

### Takeaway
The Evolved Transformer (ET) searched a NASNet-style cell space (14 blocks, 7.3×10^115 models) seeded with the Transformer. It cost the equivalent of ~1360 TPUv2-days by the Primer paper's account, and its gains shrank at "big" size. Independent re-evaluation (Narang et al. 2021) found most Transformer modifications, ET included, do not robustly transfer. Primer searched much lower-level TensorFlow primitives (ADD, MUL, CUM_SUM, MAT_MUL, depthwise convs...), decoder-only, at ~35M params on LM1B, using 1145.8 TPUv2-days. Its two robust findings, squared ReLU and a 3x1 depthwise conv after Q/K/V projections, transferred from 35M up to 1.9B parameters. Squared ReLU was later adopted in production models (e.g. Nemotron-4 15B).

### Cited Findings
**Evolved Transformer (arXiv 1901.11117, 30 Jan 2019, ICML 2019)**
- Search space: two stackable cells (encoder with 6 blocks, decoder with 8 blocks), "so that the Transformer can be represented exactly". Each block has two branches. Branch-level fields: input, normalization, layer, output dimension, activation. Block-level field: combiner function. Cell-level field: number of cells. This "yields a search space of 7.30 ∗ 10^115 models" — [Evolved Transformer](https://arxiv.org/abs/1901.11117)
- Method: tournament-selection evolution with mutation of encoding fields, initial population seeded with the Transformer. Progressive Dynamic Hurdles (PDH) give more training steps only to children that pass fitness hurdles computed from the population — [Evolved Transformer](https://arxiv.org/abs/1901.11117)
- Compute: fitness was trained directly on WMT'14 En-De (a full base Transformer is "∼300K training steps, or 10 hours" on one TPU v2 chip). "The search ran for 15K child models, requiring a total of 979M train steps. Over 13K models did not make it past the first hurdle". Without hurdles this would have cost "3.6B train steps". The top 20 were retrained for 300K steps — [Evolved Transformer](https://arxiv.org/abs/1901.11117)
- The Primer paper states the ET search cost "1360 days of TPUv2 usage" (citing Patterson et al.) — [Primer](https://arxiv.org/abs/2109.08668)
- Found: "1) wide depth-wise separable convolutions, 2) Gated Linear Units, 3) branching structures and 4) swish activations"; "the latter portion is almost identical to the Transformer" — [Evolved Transformer](https://arxiv.org/abs/1901.11117)
- Results: new SOTA of 29.8 BLEU on WMT'14 En-De. It matched the "big" Transformer "with 37.6% less parameters" and beat the Transformer "by 0.7 BLEU at a mobile-friendly model size of ∼7M parameters". The authors' own caveat: "At the 'big' model size, its BLEU performance saturates and the gap between the Evolved Transformer and the Transformer becomes smaller" — [Evolved Transformer](https://arxiv.org/abs/1901.11117)

**Primer (arXiv 2109.08668, 17 Sep 2021; v2 24 Jan 2022; venue not verified by me)**
- Search space: each model is a "DNA", a collection of subprograms. SUBPROGRAM 0 is main, and others form a callable bank (calls only to higher indices, so there are no cycles). Each subprogram is "an indexed array of instructions with no length constraints". An instruction = operation (a TF primitive or a subprogram) + argument set. "High-level building blocks such as self-attention are not operations in the search space, but can be constructed from our low-level operations." — [Primer](https://arxiv.org/abs/2109.08668)
- Primitive vocabulary (Appendix Table 2): ADD, DIFFERENCE, DIVIDE, MULTIPLY, ABS ROOT (sqrt|x|), SQUARE, EXP, LOG (log|x|), C MUL, ABS, RECIP, SIGN, COS, SIN, TANH, MAX, MIN, SCALE (x*Variable), SHIFT (x+Variable), SIGMOID, MASK (band_part), CUM PROD, CUM SUM, RED MEAN/SUM/MIN/MAX/PROD, MAT MUL, T-MAT MUL, CONV 1X1 (dense), CONV 3X1/7X1/15X1/31X1, DCONV 3X1/7X1/15X1/31X1. Branching meta-argument ∈ [1,2,4,8,16] executes an instruction in parallel and concatenates, which is how multi-head attention is expressed — [Primer](https://arxiv.org/abs/2109.08668)
- Engineering details:
  - Relative dimensions [1,2,4,8,12,16,24,32,48,64] keep models within "32M to 38M parameters".
  - Shared value banks: 2 constants and 6 dimension sizes.
  - Causal masking is enforced by shifting conv inputs.
  - Dimension mismatches are resolved by "deterministically pseudorandomly" setting one tensor's dimension to match.
  - TF deferred execution ignores dead nodes.
  — [Primer](https://arxiv.org/abs/2109.08668)
- Mutations (single mutation per child): Delete, Insert, Delete-and-Insert, Mutate Field, Swap (two instructions), and Mutate Bank Value (constants: c_new = c_prev·10^X + Y, X,Y~N(0,1)). A light check rejects children whose compute graph is identical to the parent's — [Primer](https://arxiv.org/abs/2109.08668)
- Search method: Regularized Evolution, "population size of 100 and a tournament selection size of 10. These values were not tuned." Halving hurdles at 812.9s, 2438.7s, 5690.3s and 12,193.5s of training (max 7h = 25,200s) cut average train time to "4064s" (~6.2X saving). Training for 7 h instead of 24 h saves another 3.43X ("a vanilla Transformer comes within 90% of its 24 hour training perplexity with just 7 hours"), for a total of 21.43X — [Primer](https://arxiv.org/abs/2109.08668)
- Fitness/proxy: perplexity on LM1B after a "fixed training budget (24 TPUv2 hours)", sequence length 64, ∼35M params, 4096-token batches. Search size: "∼25K individuals", with the top 100 retrained. Compute: "we use 1145.8 days of TPUv2 compute for our search". Search FLOPs "∼2.14E+21" — [Primer](https://arxiv.org/abs/2109.08668)
- Openness of the space: "78% of random programs in our space with length equal to a Transformer program cannot train more than five minutes, due to numerical instability". Hence the "conceptual initialization": seed with the Transformer split into subprograms for attention, ReLU and layer norm. Small-scale comparisons of seeded vs random init ran "10 hours on 10 TPUv2 chips" — [Primer](https://arxiv.org/abs/2109.08668)
- What was found:
  - Primer-EZ = squared ReLU in the FFN + "3x1 depthwise convolution" after each Q, K, V head projection (MDHA).
  - Less robust: shared Q/K ("generally hurts"); pre/post norm placement ("helpful in some but not all cases"); a custom norm using x(x−µ) ("not always effective"); a 12X FFN bottleneck (d_model 384, d_ff 4608), which helps "dramatically at smaller sizes (∼35M parameters), but is less effective for larger models"; post-softmax per-channel scalars (fixed-length only); and "extraneous" mutations such as multiplying by −1.12.
  — [Primer](https://arxiv.org/abs/2109.08668)
- Transfer:
  - Benefits hold "across model sizes (20M to 1.9B parameters), across compute scales (10 to 10^5 accelerator hours), across datasets (LM1B, C4, PG19), across hardware platforms (TPUv2, TPUv3, TPUv4 and V100)", across T2T/Lingvo/T5 codebases and model families (incl. Switch Transformer, Synthesizer).
  - At 500M params on C4 in T5 it reaches parity with "4.2X less compute". At 1.9B, it "uses 1/3 of the training compute to achieve the same one-shot performance".
  - Over 1.7X speedup on the LM1B search task in all cases.
  — [Primer](https://arxiv.org/abs/2109.08668)
- LM1B at 35M (1.5M steps), perplexity: Vanilla 23.45, Transformer++ 23.35, Evolved Transformer 23.11, Primer 22.97, Primer-EZ 22.89 (Appendix A.14) — [Primer](https://arxiv.org/abs/2109.08668)
- Primer's stated limitations: comparisons are "orders of magnitude smaller than state-of-the-art models". For encoder-decoder masked LM, "Primer modifications improve upon vanilla Transformer, [but] they perform only as well as Transformer++" — [Primer](https://arxiv.org/abs/2109.08668)
- ROI claim: Primer's savings in the 1.9B one-shot experiment "are 9.24X the cost of the architecture search itself" — [Primer](https://arxiv.org/abs/2109.08668)

**Independent evaluations / criticisms / downstream adoption**
- Narang et al. (arXiv 2102.11972, 23 Feb 2021) evaluated many Transformer modifications, including the Evolved Transformer, in one T5 codebase: "most modifications do not meaningfully improve performance", and the beneficial ones "were either developed in the same codebase that we used or are relatively minor changes" — [Narang et al.](https://arxiv.org/abs/2102.11972)
- Nemotron-4 15B (arXiv 2402.16819, Feb 2024) lists "squared ReLU activations" among its architecture choices. This is evidence of Primer's key discovery being adopted outside Google at 15B scale — [Nemotron-4 15B](https://arxiv.org/abs/2402.16819)
- Brainformers (arXiv 2306.00008, Google, May 2023) search block-level permutations of layer primitives (sparse/dense FFN, attention, norms, activations) and report that Brainformer "largely outperforms a Primer dense model derived with NAS with similar computation per token on fewshot evaluations" — [Brainformers](https://arxiv.org/abs/2306.00008)

### Inferences
- INFERENCE: Primer is the closest published precedent to the reader's plan: low-level primitives, decoder-only LM, ~35M-param fitness model, regularized evolution, seeded with a Transformer. It is also the strongest evidence that small-scale (35M) LM search can find modifications that survive to 1.9B. Its costs (1145.8 TPUv2-days; 24 TPU-h fitness budget per candidate) are ~3-4 orders of magnitude above a laptop. A laptop version must cut per-candidate cost from hours to minutes, using smaller models, shorter context, MAD-style synthetic tasks and aggressive hurdles.
- INFERENCE: Primer's numerical-instability statistic (78% of random programs fail within 5 minutes) predicts that a from-scratch low-level search on a laptop will waste most evaluations. Seeding and fast-fail filters (NaN checks, loss-after-N-steps hurdles) are mandatory.
- INFERENCE: The ET result shows that gains found at small/mid size can shrink at large size. Narang et al. show that gains found within one codebase can vanish in another. Any laptop discovery needs multi-seed confirmation and at least one out-of-codebase or larger-scale re-check before being believed.

### Gaps
- I could not reliably extract ET's specific row from Narang et al.'s table (the PDF table text is scrambled), so I cannot state ET's exact score there.
- I found no independent full replication of the Primer search itself, only adoption of its components.

---

## 3. Expressive / grammar-based search spaces (einspace, hierarchical CFG spaces, program-transformation NAS, NAS-Bench suites)

### Takeaway
Most NAS benchmark spaces (NAS-Bench-101/201, NAS-Bench-NLP) only rearrange fixed cells, and random search does well on them. The spaces that can express architectures outside known families are:
- AutoML-Zero programs
- Primer's TF-primitive DNA
- einspace (NeurIPS 2024), a probabilistic CFG over branching/aggregation/routing/computation functions that can express "convolutions, attention components and more"
- hierarchical CFG spaces (Schrodi et al.)
- STAR's linear-input-varying (LIV) genome for LMs

einspace explicitly cannot express recurrence/state-space models. That is the main gap for a language-model search with scan/memory ops.

### Cited Findings
- einspace (arXiv 2405.20838, 31 May 2024; NeurIPS 2024 poster per nips.cc listing):
  - "a search space based on a parameterised probabilistic context-free grammar".
  - Four function groups: branching (one-to-many: clone, group), aggregation (many-to-one: matmul, add, concat), routing (identity, im2col, col2im, permute), computation (identity, linear, norm, relu, softmax, pos-enc).
  - Four module types: sequential (M→M M), branching (B M A), routing (P M R), computation (C).
  - Convolution = im2col → linear → col2im. Branching factors are 2, 4 or 8.
  - Validity is maintained by tracking tensor shape, feature mode and branching factor, and probabilities are set so the grammar's branching rate keeps strings finite.
  — [einspace](https://arxiv.org/abs/2405.20838)
- einspace search: random sampling, random search, and regularised evolution (population 100, sample 10, pick the best as parent, FIFO removal). Mutation = "Sample a Node" in the derivation tree, "Resample the Subtree" from the grammar, then "Validate Architecture" (forward pass works and fits resource constraints). There is no weight sharing; each net is trained separately with search epochs set to 1/8 of the evaluation epochs for NAS-Bench-360 — [einspace](https://arxiv.org/abs/2405.20838)
- einspace compute: "Each experiment used a single GPU to train each architecture. Running 1000 iterations of RE(Scratch) on the quickest datasets (Language and Chesseract) took around 2 days, while the slowest (GeoClassing) took 4 days." Hardware: RTX A5500 24GB and A100 40GB nodes. Evolutionary runtimes were 9-80 hours vs 4-25 hours for DrNAS/PC-DARTS — [einspace](https://arxiv.org/abs/2405.20838)
- einspace results: evaluated on the 8 Unseen NAS datasets (vision, language, audio, chess). "random search underperforms" in this expressive space. Evolution seeded with strong baselines (ResNet18, WRN, mixes) gives "large improvements". The best model on the Language dataset beat previous NAS methods on that task — [einspace](https://arxiv.org/abs/2405.20838)
- einspace limitations (verbatim points):
  - "There are no options for recurrent computation, as found in RNNs and the new wave of state-space models like Mamba".
  - Derivation trees are ambiguous (many trees per architecture), and some components "reduce to the identity operation".
  - The authors call the evolutionary strategy "relatively slow".
  - One-shot methods like DARTS are "challenging" to formulate on the space.
  — [einspace](https://arxiv.org/abs/2405.20838)
- einspace code: https://github.com/linusericsson/einspace (Python, MIT licence, last pushed Feb 2026) — [GitHub](https://github.com/linusericsson/einspace)
- Hierarchical CFG search spaces (Schrodi et al., arXiv 2211.01842, Nov 2022; v3 Dec 2023): context-free grammars "naturally and compactly generate expressive hierarchical search spaces that are 100s of orders of magnitude larger than common spaces", searched with Bayesian optimization using a hierarchical kernel. Code: https://github.com/automl/hierarchical_nas_construction (MIT) — [Schrodi et al.](https://arxiv.org/abs/2211.01842)
- "Neural Architecture Search as Program Transformation Exploration" (Turner et al., arXiv 2102.06599, Feb 2021) expresses NAS operations (grouping, bottlenecking) as compiler program transformations in TVM and can "generate and explore new tensor convolutions". It is aimed at inference-time speed (>3× in most cases), not new learning capability — [Turner et al.](https://arxiv.org/abs/2102.06599)
- NAS-Bench-NLP (arXiv 2006.07116, Jun 2020) is the only language-modelling NAS benchmark found: "search space of recurrent neural networks on the text datasets and trained 14k architectures" — [NAS-Bench-NLP](https://arxiv.org/abs/2006.07116)
- STAR (Liquid AI, arXiv 2411.17800, 26 Nov 2024):
  - Search space is "based on the theory of linear input-varying systems" (LIVs: attention, recurrences, convolutions as T(x)·x), with a "hierarchical numerical encoding into architecture genomes" (featurization, operator structure, backbone).
  - Evolved with gradient-free evolution (GA/NSGA-2; NSGA-2 chosen, "population size of 16, a 10% mutation ...").
  - Candidates are trained for 1.3B RedPajama tokens during evolution.
  - Results: "7/8 evaluated STAR-evolved architectures improve over Transformer++ and striped hybrids", with "up to 13%" fewer parameters or "37% smaller cache sizes than striped hybrids, and 90% smaller than Transformers". "125M-parameter architectures optimized for quality and cache by STAR can scale to 1B parameters".
  — [STAR](https://arxiv.org/abs/2411.17800)
- Survey context: "over 1000 papers released since 2020" on NAS — [White et al., NAS: Insights from 1000 Papers](https://arxiv.org/abs/2301.08727)
- Li & Talwalkar found "random search with early-stopping is a competitive NAS baseline" on PTB and CIFAR-10 — [Random Search and Reproducibility for NAS](https://arxiv.org/abs/1902.07638)

### Inferences
- INFERENCE: Ranking spaces by ability to express genuinely new sequence-model families:
  1. AutoML-Zero-style register programs, which are maximal but lack a time axis.
  2. Primer TF-primitive DNA, which has CUM_SUM/CUM_PROD, causal convs and MAT_MUL, so it can in principle express linear-attention/scan-like mixers.
  3. einspace, which is expressive for feedforward/attention/conv but has no recurrence.
  4. STAR LIV genomes, which are strong for LM but restricted to the LIV family and the authors' featurizers.
  5. Cell spaces (NAS-Bench-*, ET), which only rearrange known pieces.
- INFERENCE: For the reader's op set (add, multiply, nonlinearities, learned linear maps, norm, time-shift/scan, memory read/write), the natural design is a hybrid: Primer-style typed instruction DNA with subprogram calls (for reuse/depth), plus explicit scan/shift primitives (for recurrence, which einspace lacks), plus einspace-style typed grammar/validation (to keep most mutants valid). An explicit state tensor for memory read/write would cover delta-rule/linear-attention families.
- INFERENCE: einspace shows that subtree-resampling mutation on a typed grammar with immediate forward-pass validation works with ~1000 evaluations on one GPU in ~2 days for small classification tasks. That is roughly a laptop-scale budget if each evaluation is a few minutes.

### Gaps
- I found no 2025-2026 follow-up that extends einspace to recurrence or language modelling (arXiv search, Nov 2026).
- I did not verify STAR's total search compute (GPU hours), and STAR's code availability was not checked.
- I did not check NAS-Bench-101/201/360 individually; they are cell-based and vision-focused per the sources above.

---

## 4. LLM-driven architecture/algorithm discovery, 2023-2026

### Takeaway
LLM-as-mutation-operator systems have become the dominant approach. Their verified "discoveries" for language models are mostly recombinations of known components (gating, routing, hybrids of attention/Mamba/DeltaNet) at 14M-1.3B scale, with small benchmark margins. None I found has a clean independent replication.
- ASI-Arch (v1 titled "AlphaGo Moment for Model Architecture Discovery") spent ~20,000 GPU-hours to beat DeltaNet by +0.97 average benchmark points at 1.3B. Its v2 (Oct 2026, COLM 2026) dropped the hype title, and its abstract no longer contains the "scaling law for scientific discovery" or "Move 37" phrasing.
- Genesys (AllenAI, 2025) and AIRA (Meta-affiliated, 2026) report competitive-but-not-dominant LM designs at 125M-1B and 1-3B.
- AlphaEvolve's verified wins are algorithms and kernels (4×4 complex matmul with 48 multiplications; 23% kernel speedup → 1% Gemini training time), not new architectures.

### Cited Findings
**Early LLM-NAS (2023)**
- EvoPrompting (arXiv 2302.14838, Feb 2023): LMs serve as "adaptive mutation and crossover operators" for evolutionary NAS. "NAS still proves too difficult a task for LMs to succeed at solely through prompting", but evolution + soft prompt-tuning works. Results: MNIST-1D convnets, and GNNs on CLRS that beat SOTA "on 21 out of 30 algorithmic reasoning tasks" — [EvoPrompting](https://arxiv.org/abs/2302.14838)
- LLMatic (arXiv 2306.01102, Jun 2023): LLM code mutations + Quality-Diversity. "competitive networks while evaluating just 2,000 candidates" on CIFAR-10 and NAS-Bench-201. Code: https://github.com/umair-nasir14/LLMatic (Apache-2.0) — [LLMatic](https://arxiv.org/abs/2306.01102)
- GENIUS (arXiv 2304.10970, Apr 2023): GPT-4 as a black-box NAS optimizer. Explicitly "Rather than targeting state-of-the-art performance", and highlights "important limitations" — [GENIUS](https://arxiv.org/abs/2304.10970)

**General LLM-evolution engines**
- FunSearch (Romera-Paredes et al., Nature, Dec 2023) is cited by AlphaEvolve as the prior automated-discovery method that AlphaEvolve expands on — [AlphaEvolve](https://arxiv.org/abs/2506.13131)
- AlphaEvolve (Google DeepMind, arXiv 2506.13131, 16 Jun 2025): "an evolutionary coding agent" where LLMs make "direct changes to the code" with evaluator feedback. Found a procedure for 4×4 complex matrices "using 48 scalar multiplications", improved data-center scheduling, simplified accelerator circuits, and gave an "average 23% kernel speedup across all kernels ... and a corresponding 1% reduction in Gemini's overall training time" — [AlphaEvolve](https://arxiv.org/abs/2506.13131)
- ShinkaEvolve (Sakana AI, arXiv 2509.19349, 17 Sep 2025): parent sampling balancing exploration/exploitation, "code novelty rejection-sampling" (embedding similarity + LLM novelty judge), a bandit-based LLM ensemble, and island populations. Circle-packing SOTA "using only 150 samples". Also discovered MoE load-balancing losses, evaluated on a 556M-param MoE (64 experts, 8 active) trained on 2B FineWeb tokens. Code: https://github.com/SakanaAI/ShinkaEvolve (Apache-2.0, active Nov 2026) — [ShinkaEvolve](https://arxiv.org/abs/2509.19349)
- OpenEvolve (open-source AlphaEvolve-style engine): https://github.com/algorithmicsuperintelligence/openevolve (Apache-2.0, ~7.8K stars, active Nov 2026). ASI-Arch v2 benchmarks against it — [GitHub](https://github.com/algorithmicsuperintelligence/openevolve); [ASI-Arch v2](https://arxiv.org/abs/2507.18074)

**AI-scientist systems**
- The AI Scientist v1 (Sakana, arXiv 2408.06292, Aug 2024): idea → code → experiments → paper → automated review, applied to diffusion, "transformer-based language modeling, and learning dynamics", at "less than $15 per paper". Quality is judged only by its own automated reviewer — [AI Scientist](https://arxiv.org/abs/2408.06292)
- The AI Scientist-v2 (arXiv 2504.08066, Apr 2025): agentic tree search with no human code templates. Of "three fully autonomous manuscripts" submitted to an ICLR workshop, "one manuscript achieved high enough scores to exceed the average human acceptance threshold" — [AI Scientist-v2](https://arxiv.org/abs/2504.08066)
- Both Sakana AI Scientist repos show licence "NOASSERTION" (a custom licence, not a standard SPDX one) — [GitHub API: AI-Scientist](https://github.com/SakanaAI/AI-Scientist); [AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2)
- Darwin Gödel Machine (arXiv 2505.22954, May 2025; v3 Mar 2026): self-modifying coding agents kept in an open-ended archive. SWE-bench went "from 20.0% to 50.0%" and Polyglot "from 14.2% to 30.7%". This is agent-scaffold discovery, not neural architecture. Code: https://github.com/jennyzzt/dgm (Apache-2.0) — [DGM](https://arxiv.org/abs/2505.22954)

**LM-architecture discovery specifically**
- ASI-Arch, v1 (arXiv 2507.18074v1, 24 Jul 2025, titled "AlphaGo Moment for Model Architecture Discovery"): the abstract claimed "1,773 autonomous experiments" over "over 20,000 GPU hours", "106 innovative, state-of-the-art (SOTA) linear attention architectures", "the first empirical scaling law for scientific discovery itself", and compared itself to "AlphaGo's Move 37" — [ASI-Arch v1 abstract](https://arxiv.org/abs/2507.18074v1)
- ASI-Arch, v2 (8 Oct 2026, retitled "Neural Architecture Discovery via Autonomous Evolution", "Published as a conference paper at COLM 2026"): "1,773 iterative experiments and discovered 105 state-of-the-art architectures"; "Its best architecture improves over DeltaNet by nearly three times the gain achieved by Mamba2" — [ASI-Arch v2](https://arxiv.org/abs/2507.18074)
- ASI-Arch v2 protocol:
  - Exploration: "20M parameters (8 layers, hidden dim 256, 8 heads), 2,000 steps on 1B FineWeb-Edu tokens, 500 samples per benchmark". The exploration stage consumed "approximately 10,000 GPU hours".
  - Of 1,773 runs, 1,350 beat DeltaNet; ~150 were scaled to 340M (24 layers, hidden 1024, 1B tokens, with a causality check); 105 were "SOTA" there; 5 were trained at 1.3B on 15B tokens over 16 benchmarks.
  - Fitness = σ(Δloss) + σ(Δbenchmark) + LLM-judge score in [0,1].
  - Agents: o3 and GPT-4.1 (reruns with DeepSeek-V4-Flash).
  — [ASI-Arch v2](https://arxiv.org/abs/2507.18074)
- ASI-Arch v2 results: the best model beats DeltaNet by "+0.97 points on the overall average", vs Mamba2's "+0.34 points". The average over 5 models is "+0.77 points on development benchmarks and +0.29 points on the new generalization set". Winning designs use "multiple auxiliary paths coordinated through adaptive routing or gating" (e.g. PathGateFusionNet, FusionGatedFIRNet) — [ASI-Arch v2](https://arxiv.org/abs/2507.18074)
- ASI-Arch v2 self-analysis: an LLM classified the source of design ideas. "originality remains low throughout: 10.1% in the full set and 6.6% in the model gallery", while "Cognition [human literature] is the dominant source ... 51.7%" — [ASI-Arch v2](https://arxiv.org/abs/2507.18074)
- ASI-Arch v2 reproducibility: two reruns of 120 results each with DeepSeek-V4-Flash gave final best scores of 2.5161 vs 2.4311 and AUC within 0.45%. These are self-reported reruns of the pipeline's trend, not replication of the 105 architectures. Code: https://github.com/GAIR-NLP/ASI-Arch (Apache-2.0) — [ASI-Arch v2](https://arxiv.org/abs/2507.18074); [GitHub](https://github.com/GAIR-NLP/ASI-Arch)
- Criticism of ASI-Arch (informal, not peer-reviewed): a LessWrong/GreaterWrong post calls the framing hype and the "ASI" label branding, and describes winning designs as "Swiss-army-knife stacks of gating, routing, and residuals" found by brute-force refinement. A Reddit thread says claims are unfounded until replicated. I found no independent replication — [GreaterWrong: "ASI-Arch: does this hold up"](https://www.greaterwrong.com/posts/mEbokDhXD8EFgqw4s/asi-arch-does-this-hold-up) (page fetch failed; content via search snippet only); [GreaterWrong discussion](https://www.greaterwrong.com/posts/4icEqLAfMPHhJ7prs/alphago-moment-for-model-architecture-discovery-arxiv)
- Genesys, "Language Modeling by Language Models" (AllenAI, arXiv 2506.20249, 25 Jun 2025):
  - Multi-agent proposal → adversarial review → code → pre-training → evaluation.
  - A "Ladder of Scales" verifies designs at "14M∼350M parameters" with a pyramidal budget.
  - Genetic programming over "generalized autoregressive unit (GAU) trees", with seeds GPT2, TTT, Mamba2, RWKV and RetNet. This gives "∼86% percentage point improvement in successful design generation" vs direct prompting.
  - "1,162 newly discovered designs (1,062 fully verified through pre-training)". The best designs "outperformed/matched baselines on 7/9 (125M) and 6/9 (350M) benchmarks", and "no single model dominated all tasks".
  - Hardware: multiple 8×A6000 and 8×L40S machines.
  - Code: https://github.com/allenai/genesys (Apache-2.0).
  — [Genesys](https://arxiv.org/abs/2506.20249)
- AIRA-Compose / AIRA-Design (arXiv 2605.15871, 15 May 2026; v2 7 Oct 2026):
  - AIRA-Compose: "11 agents" arrange block-level primitives (Attention, MLP, Mamba) "under a 24-hour budget". It evaluates million-parameter candidates and extrapolates to 350M/1B/3B. At 1B they "consistently outperform Llama 3.2 and Composer-found baselines", with +2.4%/+3.8% downstream accuracy.
  - AIRA-Design: agents write new attention mechanisms that reach "within 2.3% and 2.6% of human state-of-the-art" on LRA tasks. On the Autoresearch benchmark "Greedy Opus 4.5 achieves 0.968 validation bits-per-byte".
  — [AIRA](https://arxiv.org/abs/2605.15871)
- AgentNAS (arXiv 2607.07984, 8 Jul 2026): an LLM writes a seed architecture and decomposes it into a "slotted architecture" that conventional NAS then searches. SOTA on 11 of 17 NAS-Bench-360/Unseen NAS tasks. "the LLM-generated seed already surpasses published baselines on the majority of tasks". Code: https://github.com/alroimfebruary/AgentNAS (MIT) — [AgentNAS](https://arxiv.org/abs/2607.07984)
- LLMasTool (arXiv 2604.16555, Apr 2026; v2 Oct 2026): argues "current LLMs struggle to reliably generate complex, valid architectures, and their proposals are often biased toward a narrow set of patterns observed in their training data". It instead mines modules from code into trees and evolves by tree transformations. Gains are small, on vision: +0.69/+1.83/+2.68 on CIFAR-10/100/ImageNet16-120 — [LLMasTool](https://arxiv.org/abs/2604.16555)
- EvoTreeNAD (arXiv 2609.29016, 24 Sep 2026): LLM idea/code agents grow a genealogy "from an empty root" without a seed or hand-specified space. CIFAR-10 error 2.05±0.06%, vision/medical only — [EvoTreeNAD](https://arxiv.org/abs/2609.29016)
- Other 2025-2026 items found by search only (not read): LLM-NAS hardware-aware (arXiv 2510.01472); FairNAD (arXiv 2605.19247); NeoResearch for time-series model discovery (arXiv 2611.18235, 13 Nov 2026) — [LLM-NAS](https://arxiv.org/abs/2510.01472); [FairNAD](https://arxiv.org/abs/2605.19247); [NeoResearch](https://arxiv.org/abs/2611.18235)

### Inferences
- INFERENCE: Across ASI-Arch, Genesys and AIRA, "discovery" for LMs means recombining known mixers and gates. ASI-Arch's own audit puts originality at 6.6-10%. Margins are ~0.3-1 benchmark points at 340M-1.3B, from mostly single training runs per architecture. This is within the range where seed noise and benchmark choice matter. None reports multi-seed confidence intervals on the headline 1.3B comparisons that I saw.
- INFERENCE: The LLM systems' GPU budgets (ASI-Arch ~20K GPU-h; Genesys multiple 8-GPU nodes) also exceed a laptop. But their *exploration* tier (20M params, 2,000 steps; Genesys 14M) is close to the reader's 1M-50M range, so their protocols (tiered ladder of scales, causality check, LLM novelty filter) are directly reusable.
- INFERENCE: A low-level-op evolutionary search (no LLM) and LLM-driven code mutation are complementary. LLMs bias toward the literature (ASI-Arch's 51.7% "cognition"; LLMasTool's bias claim), while random primitive mutation is unbiased but sparse (AutoML-Zero, Primer's 78% failure rate). A practical hybrid is an LLM proposing occasional macro-mutations inside a typed primitive DNA.

### Gaps
- I found no independent replication of ASI-Arch's, Genesys's or AIRA's architectures by a different group as of 16 Nov 2026.
- "Composer" (the Meta NAS baseline in AIRA) was not verified as a separate paper.
- The ShinkaEvolve MoE-loss results' magnitude was not extracted.
- GPU-hours for Genesys and AIRA were not extracted.
- The AI Scientist's LM papers have no external verification beyond the workshop review.

---

## 5. Cheap evaluation: zero-cost proxies, early stopping / hurdles, weight inheritance, weight sharing

### Takeaway
For unusual, non-cell spaces, the credible cheap evaluators are:
- short real training with successive-halving-style hurdles (used by ET, Primer, AutoML-Zero)
- output-hash deduplication
- small synthetic capability tasks that predict LM scaling (MAD)
- possibly Lamarckian weight inheritance via network morphisms (LEMONADE) when mutations are function-preserving

Zero-cost proxies are validated almost only on vision cell benchmarks, and simple baselines like #params/FLOPs are competitive with them. Weight-sharing supernets degrade ranking and are hard to define on open-ended spaces.

### Cited Findings
- Hurdles in ET: PDH meant "Over 13K models [of 15K] did not make it past the first hurdle", saving ~3.6B−0.98B train steps — [Evolved Transformer](https://arxiv.org/abs/1901.11117)
- Primer's "halving hurdles" (top 50% pass each of four hurdles, equal compute per band) cut cost "∼6.2X". The authors state this is "not unlike ... Successive Halving and Hyperband" but integrated with a changing population. They chose four hurdles because a fifth "would require the first hurdle to be anchored at less than ten minutes of training, which we find empirically to be too noisy" — [Primer](https://arxiv.org/abs/2109.08668)
- AutoML-Zero hurdles were set to "the 75th percentile of unique accuracies of the evolving population", giving 5x throughput; FEC gave 4x — [AutoML-Zero](https://arxiv.org/abs/2003.03384)
- Regularized (aging) evolution (Real et al., arXiv 1802.01548, 2018): tournament selection plus "an age property to favor the younger genotypes". In a controlled comparison, evolution got results faster than RL "especially at the earlier stages of the search. This is relevant when fewer compute resources are available" — [Regularized Evolution](https://arxiv.org/abs/1802.01548)
- LEMONADE (arXiv 1804.09081, 2018): multi-objective evolution with "a Lamarckian inheritance mechanism" in which children are "warmstarted with the predictive performance of their trained parents" via "(approximate) network morphism operators" — [LEMONADE](https://arxiv.org/abs/1804.09081)
- Population Based Training (arXiv 1711.09846, 2017) jointly optimizes a population of models and hyperparameters within a fixed budget and "discovers a schedule of hyperparameter settings" — [PBT](https://arxiv.org/abs/1711.09846)
- NASWOT (arXiv 2006.04647, 2020) scores untrained nets by the overlap of activations between datapoints, searching "in a matter of seconds on a single GPU". Verified on NAS-Bench-101/201, NATS-Bench and Network Design Spaces. Code: https://github.com/BayesWatch/nas-without-training (no licence detected by the GitHub API) — [NASWOT](https://arxiv.org/abs/2006.04647)
- Zero-cost proxies (Abdelfattah et al., arXiv 2101.08134, Jan 2021): pruning-based scores from "a single minibatch". Spearman 0.82 on NAS-Bench-201 vs 0.61 for EcoNAS. Code: https://github.com/mohsaied/zero-cost-nas (Apache-2.0) — [Zero-Cost Proxies](https://arxiv.org/abs/2101.08134)
- NAS-Bench-Suite-Zero (Krishnakumar et al., arXiv 2210.03230, Oct 2022) evaluated 13 ZC proxies across 28 tasks and reports prior findings that "simple baselines such as 'number of parameters' and 'FLOPS' are competitive with all existing ZC proxies across most settings, and that most ZC proxies do not generalize well across different benchmarks". It also finds biases such as "the tendency to favor larger architectures" — [NAS-Bench-Suite-Zero](https://arxiv.org/abs/2210.03230)
- Weight sharing (Yu et al., arXiv 1902.08142, Feb 2019): "On average, the state-of-the-art NAS algorithms perform similarly to the random policy", and "the widely-used weight sharing strategy degrades the ranking of the NAS candidates to the point of not reflecting their true performance" — [Evaluating the Search Phase of NAS](https://arxiv.org/abs/1902.08142)
- Li & Talwalkar: "random search with weight-sharing outperforms random search with early-stopping" on PTB/CIFAR-10. They also document reproducibility problems (missing seeds and code) in published NAS — [Random Search and Reproducibility for NAS](https://arxiv.org/abs/1902.07638)
- einspace notes its unbounded space makes one-shot/supernet methods like DARTS "challenging" to formulate — [einspace](https://arxiv.org/abs/2405.20838)
- MAD (Mechanistic Architecture Design, Poli et al., arXiv 2403.17844, Mar 2024):
  - Synthetic token-manipulation tasks: in-context recall, fuzzy recall, noisy recall, selective copy, compression, memorization. These are "isolated unit tests ... requiring only minutes of training time".
  - Validated over "over 500 language models between 70M to 7B parameters". "MAD synthetics to correlate with compute-optimal perplexity".
  - Code: https://github.com/athms/mad-lab.
  — [MAD](https://arxiv.org/abs/2403.17844)
- Multi-stage ladders in LLM systems:
  - ASI-Arch: 20M/1B tokens → 340M → 1.3B, plus a causality check that perturbing later tokens leaves earlier hidden states unchanged.
  - Genesys: 14M→350M pyramidal budget.
  — [ASI-Arch v2](https://arxiv.org/abs/2507.18074); [Genesys](https://arxiv.org/abs/2506.20249)
- Lion's proxy-overfitting warning: one search run "meta-overfits at ∼15% of the search progress" on a ∼500x larger meta-validation task — [Lion](https://arxiv.org/abs/2302.06675)

### Inferences
- INFERENCE: For a non-cell, low-level-op LM search on a laptop, credibility ranking of evaluators:
  1. A real short training run on a small LM task with halving hurdles (the proven Primer/ET recipe).
  2. A MAD-style synthetic battery (recall/copy/compression) as a cheap first hurdle, since it is validated against LM scaling and trains in minutes.
  3. Output-hash dedup (free).
  4. Lamarckian weight inheritance, only for function-preserving mutations (insert identity-initialized ops). It is unreliable for ops that change semantics.
  5. Zero-cost proxies, at most as a weak tie-breaker; they are unvalidated for sequence models and unusual ops, and #params is as good.
  6. Weight-sharing supernets: avoid. Ranking is degraded and there is no natural supernet for an open program space.
- INFERENCE: A mandatory causality test (ASI-Arch) is essential for any search containing scan/shift/memory ops. Evolution will otherwise exploit future-token leakage, since a lower LM loss is trivially achievable that way.
- INFERENCE: Primer's empirical note that hurdles below ~10 minutes of TPU training were "too noisy" implies a laptop search needs multi-seed or bootstrap decisions at the first hurdle. autoresearch-mlx reports single-run noise of ~0.03 val_bpb (see section 6).

### Gaps
- I found no study validating zero-cost proxies on language-model architectures from unusual primitive spaces.
- I did not find a direct quantitative study of Lamarckian inheritance on Transformer/LM search.

---

## 6. Smallest compute that produced a credible, novel, verified result; single-GPU or laptop work

### Takeaway
No published, independently verified *novel* LM architecture has come from single-GPU or laptop-scale search. The verified novel discoveries (Primer's squared ReLU + depthwise conv; Lion) each cost ~1,000-3,000 TPUv2-days. The cheapest credible examples are:
- einspace: one GPU per experiment, ~2 days for 1,000 evaluations, beating NAS baselines on the Language dataset of Unseen NAS, though not language modelling.
- MAD synthetic tasks, which take minutes and are validated against scaling.
- Karpathy's autoresearch and its MLX fork: ~100 five-minute experiments overnight on one GPU or an M4 Max, mostly hyperparameter/architecture tweaks with no novelty claim.

### Cited Findings
- AutoML-Zero README demo: rediscovers linear-regression SGD in under 5 minutes on 1 CPU (a rediscovery, not novel). The baseline search takes 12–18 h on one process — [automl_zero README](https://github.com/google-research/google-research/tree/master/automl_zero)
- Primer's small-scale seed-vs-random comparisons used "10 hours on 10 TPUv2 chips" — [Primer](https://arxiv.org/abs/2109.08668)
- Lion proxy evaluations take "one TPU V2 chip within 20min", but the full search was "∼3K TPU V2 days" — [Lion](https://arxiv.org/abs/2302.06675)
- einspace: "Each experiment used a single GPU to train each architecture". 1000 RE iterations on Language took ~2 days — [einspace](https://arxiv.org/abs/2405.20838)
- NASWOT searches "in a matter of seconds on a single GPU", but only within vision benchmark spaces — [NASWOT](https://arxiv.org/abs/2006.04647)
- MAD tasks require "only minutes of training time" and correlate with compute-optimal perplexity — [MAD](https://arxiv.org/abs/2403.17844)
- ASI-Arch exploration models (20M params, 2,000 steps, 1B tokens) are small, but the stage still consumed ~10,000 GPU-hours over 1,773 runs, roughly 5.6 GPU-h per candidate — [ASI-Arch v2](https://arxiv.org/abs/2507.18074) (per-candidate figure is my division; INFERENCE)
- karpathy/autoresearch (2026):
  - The agent edits only `train.py` ("architecture, hyperparameters, optimizer, batch size, etc.") under a "fixed 5-minute wall-clock training budget".
  - Metric: val_bpb. Throughput: ~12 experiments/hour, ~100 overnight.
  - Hardware: "single NVIDIA GPU (tested on H100)"; the README says it does not support CPU/MPS.
  - Licence MIT per the README; the GitHub API reports none.
  - Lists macOS forks miolini/autoresearch-macos and trevin-creator/autoresearch-mlx.
  — [autoresearch](https://github.com/karpathy/autoresearch)
- trevin-creator/autoresearch-mlx (MIT): an MLX port, "no PyTorch or CUDA", tested on two M4 Max machines and a Mac Mini.
  - Each experiment is 5 min of training (~6-7 min total).
  - Reported best val_bpb: 1.294526 (from 1.596971) on M4 Max #1, and 1.353329 on the Mac Mini.
  - Notes single runs vary by "about 0.03 in val_bpb" and adds `rigor.py` for multi-seed bootstrap keep/discard.
  — [autoresearch-mlx](https://github.com/trevin-creator/autoresearch-mlx)
- Commentary on autoresearch: "gains mostly come from hyperparameter tweaking rather than genuinely novel research directions". This is secondary press commentary, not primary — [Analytics India Magazine](https://analyticsindiamag.com/ai-news/in-630-lines-of-code-andrej-karpathy-builds-ai-research-system-running-on-a-single-gpu/)
- AIRA reports "Greedy Opus 4.5 achieves 0.968 validation bits-per-byte" on the Autoresearch benchmark under a fixed time budget, "surpassing the published minimum" — [AIRA](https://arxiv.org/abs/2605.15871)

### Inferences
- INFERENCE: "Credible, novel, verified" at small compute does not exist yet for LM architectures. The reader's project would be operating below every published verified discovery by ~3 orders of magnitude. The realistic goal at laptop scale is discovery at 1M-10M params with MAD-style + small-LM fitness. After that, verification must use either a rented GPU for 100M-350M confirmation or multi-seed, multi-dataset tests on the laptop.
- INFERENCE: Budget arithmetic: if a laptop evaluation is ~5 min (autoresearch-mlx shows 5-min MLX training runs are practical on M4-class chips), with halving hurdles averaging ~1/6 of full cost (Primer's 6.2X), then ~1,700 candidates/day are feasible at a 1-min average cost. That is ~50K over a month, about 2× Primer's 25K-individual search count but at ~1000× smaller models. Treat this as an order-of-magnitude estimate only.

### Gaps
- No primary source benchmarks MLX training throughput on an M4 Pro for 1M-50M param LMs in an architecture-search setting.
- I found no paper reporting a verified novel architecture found on a single consumer GPU or laptop.

---

## 7. Open-source code usable as a starting point

### Takeaway
The best starting points are:
- Primer's design, reimplemented, since no maintained Primer search code was found.
- einspace (MIT, PyTorch) for grammar/mutation/validation machinery.
- OpenEvolve or ShinkaEvolve (Apache-2.0) if adding LLM mutations.
- mad-lab for cheap synthetic LM fitness.
- autoresearch-mlx (MIT) as an already-working MLX training loop on Apple Silicon.

AutoML-Zero (C++/Bazel, Apache-2.0) is small enough to port conceptually but has no time axis.

### Cited Findings
- AutoML-Zero: https://github.com/google-research/google-research/tree/master/automl_zero. C++/Bazel; the parent repo is Apache-2.0 — [README](https://github.com/google-research/google-research/tree/master/automl_zero); [repo](https://github.com/google-research/google-research)
- einspace: https://github.com/linusericsson/einspace (Python, MIT, pushed Feb 2026) — [GitHub](https://github.com/linusericsson/einspace)
- Hierarchical CFG NAS: https://github.com/automl/hierarchical_nas_construction (MIT) — [Schrodi et al.](https://arxiv.org/abs/2211.01842)
- ASI-Arch: https://github.com/GAIR-NLP/ASI-Arch (Apache-2.0). It builds on the flame/fla-org training stack per the paper's references — [GitHub](https://github.com/GAIR-NLP/ASI-Arch); [ASI-Arch v2](https://arxiv.org/abs/2507.18074)
- Genesys: https://github.com/allenai/genesys (Apache-2.0) — [Genesys](https://arxiv.org/abs/2506.20249)
- ShinkaEvolve: https://github.com/SakanaAI/ShinkaEvolve (Apache-2.0) — [ShinkaEvolve](https://arxiv.org/abs/2509.19349)
- OpenEvolve: https://github.com/algorithmicsuperintelligence/openevolve (Apache-2.0) — [GitHub](https://github.com/algorithmicsuperintelligence/openevolve)
- DGM: https://github.com/jennyzzt/dgm (Apache-2.0) — [DGM](https://arxiv.org/abs/2505.22954)
- AI Scientist v1/v2: https://github.com/SakanaAI/AI-Scientist and https://github.com/SakanaAI/AI-Scientist-v2, licence NOASSERTION (custom) — [AI Scientist](https://arxiv.org/abs/2408.06292); [v2](https://arxiv.org/abs/2504.08066)
- LLMatic: https://github.com/umair-nasir14/LLMatic (Apache-2.0); AgentNAS: https://github.com/alroimfebruary/AgentNAS (MIT); GENIUS: https://github.com/mingkai-zheng/GENIUS (licence not checked) — [LLMatic](https://arxiv.org/abs/2306.01102); [AgentNAS](https://arxiv.org/abs/2607.07984); [GENIUS](https://arxiv.org/abs/2304.10970)
- Zero-cost proxies: https://github.com/mohsaied/zero-cost-nas (Apache-2.0). NASWOT: https://github.com/BayesWatch/nas-without-training (no licence detected). NAS-Bench-Suite-Zero: https://github.com/automl/naslib/tree/zerocost — [ZC](https://arxiv.org/abs/2101.08134); [NASWOT](https://arxiv.org/abs/2006.04647); [Suite-Zero](https://arxiv.org/abs/2210.03230)
- MAD synthetic tasks: https://github.com/athms/mad-lab (licence not checked). HazyResearch/zoology is Apache-2.0 per the GitHub API (contents not reviewed by me) — [MAD](https://arxiv.org/abs/2403.17844); [zoology repo](https://github.com/HazyResearch/zoology)
- autoresearch (MIT, CUDA-only) and autoresearch-mlx (MIT, Apple Silicon MLX) — [autoresearch](https://github.com/karpathy/autoresearch); [autoresearch-mlx](https://github.com/trevin-creator/autoresearch-mlx)

### Inferences
- INFERENCE: None of the architecture-search frameworks above is natively MLX. Only autoresearch-mlx runs on Apple MLX. The lowest-friction path:
  - Write the search loop (Primer-style DNA + mutations + halving hurdles + output hashing) in plain Python, which is framework-agnostic.
  - Compile each genome into an MLX function. MLX has lazy evaluation, so dead-code elimination like TF's deferred execution should come naturally (unverified).
  - Use mad-lab-style tasks + a small text/code corpus as fitness.
  - Optionally plug OpenEvolve/ShinkaEvolve in as an LLM macro-mutation operator. Both are Apache-2.0 and model-agnostic per their descriptions.
- INFERENCE: einspace's grammar/derivation-tree code is the most reusable piece for typed validity and subtree mutation. It needs a recurrence/scan module added (its authors name this as future work) and porting from PyTorch to MLX.

### Gaps
- I did not verify whether Primer's search code was ever released. The paper open-sourced models and T5 comparisons, not, as far as I found, the evolution infrastructure.
- I did not check licences for mad-lab and GENIUS.
- I did not confirm that the MLX fork supports architecture changes beyond those in its README.
