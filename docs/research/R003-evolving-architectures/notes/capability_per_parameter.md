# Capability per parameter in small language models (about 1M-150M parameters): evidence, techniques, hard limits

State of knowledge as of 16 November 2026. Scope: English text and Python code, models at or below about 150M parameters unless marked as a CONTRAST. Each bullet is labelled FACT (with source URL and item date) or INFERENCE. "Not re-fetched" means the item is well known but its primary page was not opened in this session, so treat its exact wording or numbers as unverified.

## 1. Measured capability of very small language models (what a 10M-150M model can do, with numbers)

### Takeaway
At 100M-150M parameters, a well-trained model writes fluent English, does simple commonsense multiple-choice well above chance, follows simple instructions, and solves about 6-13% of HumanEval Python problems on the first try. It knows almost no trivia (TriviaQA about 4%) and cannot do grade-school maths (GSM8K about 1%). Under 10M parameters, fluent English only works in a narrow domain such as children's stories.

### Cited Findings
- FACT (12 May 2023): TinyStories showed that models "below 10 million total parameters", or with "only one transformer block", trained on a synthetic dataset of simple children's stories, produce fluent, consistent multi-paragraph stories with almost perfect grammar. The paper also proposes grading outputs with GPT-4 acting as a teacher, scoring grammar, creativity and consistency. Eldan & Li. — [arXiv 2305.07759](https://arxiv.org/abs/2305.07759)
- FACT (4 Feb 2025): the SmolLM2 paper describes the 1.7B flagship, trained on about 11T tokens with multi-stage mixing. It introduces the FineMath, Stack-Edu and SmolTalk datasets and claims to beat Qwen2.5-1.5B and Llama3.2-1B. The abstract does not discuss the 135M or 360M variants. — [arXiv 2502.02737](https://arxiv.org/abs/2502.02737)
- FACT (model card; paper dated 4 Feb 2025): SmolLM2-135M base was trained on 2T tokens (FineWeb-Edu, DCLM, The Stack plus curated sets) on 64 H100s. Zero-shot results: HellaSwag 42.1, ARC (avg) 43.9, PIQA 68.4, MMLU (cloze) 31.5, CommonsenseQA 33.9, TriviaQA 4.1, Winogrande 51.3, OpenBookQA 34.6, GSM8K (5-shot) 1.4. SmolLM-135M (v1) on the same benchmarks: 41.2 / 42.4 / 68.4 / 30.2 / 32.7 / 4.3 / 51.3 / 34.0 / 1.0. — [HF model card SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M); paper [arXiv 2502.02737](https://arxiv.org/abs/2502.02737)
- FACT (same card): SmolLM2-135M-Instruct (SFT on smol-smoltalk, then DPO on UltraFeedback): IFEval 29.9 (v1 instruct 17.2), MT-Bench 1.98 (v1 1.68), BBH 3-shot 28.2 (v1 25.2), GSM8K 1.4. — [HF model card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M)
- FACT (22 Feb 2024; ICML 2024): MobileLLM-125M (30 layers, embedding dim 576, 9 heads, 3 KV heads, 124.6M parameters, 1T training tokens) averages 46.3 on zero-shot commonsense reasoning (MobileLLM-LS-125M: 47.0). Comparisons: OPT-125M 42.6, GPT-neo-125M 42.9, Pythia-160M 42.5, RWKV-169M 43.6. MobileLLM-350M scores 51.3 (LS: 52.1), against Pythia-410M 46.6 and RWKV-430M 47.0. TriviaQA F1 (1/5/64-shot): 125M 13.9/14.3/12.5; 350M 22.0/23.9/24.2. — [arXiv 2402.14905](https://arxiv.org/abs/2402.14905), tables in [HTML v2](https://arxiv.org/html/2402.14905v2)
- FACT (same paper): on an API-calling task, MobileLLM-350M scored exact-match intent 65.3 and structure 48.8, against LLaMA-v2-7B's 62.8 and 50.9. On ROUGE the 350M model trails clearly (R1 46.8 vs 56.5). — [arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2)
- FACT (Aug 2025, secondary coverage of the official Google blog): Gemma 3 270M has about 170M embedding parameters (from a 256k-token vocabulary) and about 100M transformer-block parameters. The instruction-tuned model scores 51.2% on IFEval. Google's internal test found the INT4 model used 0.75% of a Pixel 9 Pro's battery over 25 conversations. The Register notes the comparisons with similarly sized models rest on Google's internal benchmarking. — [VentureBeat](https://venturebeat.com/ai/google-unveils-ultra-small-and-efficient-open-source-ai-model-gemma-3-270m-that-can-run-on-smartphones); [The Register](https://www.theregister.com/2025/08/15/little_llm_on_the_ram/); official blog (Japanese edition) [developers.googleblog.com/ja](https://developers.googleblog.com/ja/introducing-gemma-3-270m/); [HF card](https://huggingface.co/google/gemma-3-270m) (not opened)
- FACT (Oct 2024): TinyCodeLM (Piterbarg, Pinto & Fergus, NYU) pretrained 150M and 400M models on 72B tokens (FineWeb 10BT sample plus 61.8B tokens of Python from The Stack, two epochs). HumanEval / MBPP(+) results at 150M or smaller:
  - TinyCodeLM-LintSeqInstruct 150M: HumanEval pass@1 12.8, pass@10 20.6; MBPP(+) 13.6 and 24.4
  - TinyCodeLM-Instruct 150M: 9.1 / 13.2; 11.5 / 16.4
  - SmolLM-Instruct 135M: 7.6 / 14.4; 10.1 / 14.6
  - Codex 85M: 8.2 / 12.8
  - AlphaCode 89M: 4.3 / 12.2
  - PolyCoder 160M: 2.1 / 3.4

  At 220M-400M: TinyCodeLM-LintSeqInstruct 400M 13.4 / 20.9 (MBPP 19.4 / 29.9); CodeGen-Mono 350M 12.8 / 23.1; Codex 300M 13.2 / 20.4; CodeT5+ 220M 12.0 / 20.7; AlphaCode 302M 11.6 / 18.8; SmolLM-Instruct 360M 11.3 / 19.3. — [arXiv 2410.02749 (HTML v1)](https://arxiv.org/html/2410.02749v1); [HF TinyCodeLM-150M](https://huggingface.co/upiter/TinyCodeLM-150M)
- FACT (model card, undated): CodeParrot-small is a 110M GPT-2 trained on the cleaned CodeParrot (Python) dataset, about 29B tokens over 150,000 steps. HumanEval pass@1 3.80%, pass@10 6.57%, pass@100 12.78%. — [HF codeparrot-small](https://huggingface.co/codeparrot/codeparrot-small)
- FACT (CONTRAST, 20 Jun 2023): phi-1 has 1.3B parameters and was trained on 6B tokens of "textbook-quality" filtered web data plus 1B tokens of GPT-3.5-generated synthetic textbooks and exercises. It scores HumanEval pass@1 50.6% and MBPP 55.5%. phi-1-small (350M) scores 45% on HumanEval. — [arXiv 2306.11644](https://arxiv.org/abs/2306.11644)
- FACT (model card, as reported by search; not opened directly): the pretrained-only TinyCodeLM baseline scores HumanEval pass@1 6.1 and MBPP(+) 5.4 at temperature 0. The search summary attributes these figures to the 400M card, so it is unclear which model size they describe. — [HF TinyCodeLM-400M](https://huggingface.co/upiter/TinyCodeLM-400M)
- FACT (8 Nov 2025): the BabyLM 2025 baseline GPT-BERT models have about 120M parameters (Strict track: 12 layers, 12 heads, 100M words) and about 31M parameters (Strict-Small track: 12 layers, 6 heads, 10M words). Both were trained for 10 epochs. The report's Figure 4 caption says "some models in the Strict and Interaction tracks are comparable to a Llama 70B parameter model on the BLiMP task", but that models "still fall short of skylines and human scores for GLUE". — [Findings of the Third BabyLM Challenge, ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)

### Inferences
- INFERENCE: At about 135M parameters, the reasoning-flavoured multiple-choice scores (HellaSwag 42, ARC 44, PIQA 68) sit well above chance. The knowledge and multi-step scores sit near the floor: TriviaQA 4.1, GSM8K 1.4, Winogrande 51.3 (chance is 50). A 135M model "does many things" only at the level of fluent surface language plus shallow pattern matching.
- INFERENCE: For Python, roughly 1 in 8 HumanEval problems solved on the first try (pass@1) at 150M is the best measured result found in this session. Data quality moved this a lot: CodeParrot-small (110M, plain scraped code) gets 3.8%, while TinyCodeLM-150M gets 12.8%. The phi-1-small CONTRAST (350M, textbook-quality and synthetic data, 45%) suggests the gap between 150M and 350M is dominated by data, not size. This is not proven, because no sub-150M phi-style model was found.
- INFERENCE: Gemma 3 270M has only about 100M non-embedding parameters, so it is the closest official "big lab" data point to a 150M budget. Its huge vocabulary spends most of the parameters on embeddings, which costs memory but little compute per token.
- INFERENCE: TinyStories proves fluency in a narrow domain, not general English ability. The GPT-4-as-grader evaluation is not comparable to standard benchmarks.

### Gaps
- No HumanEval result for any sub-50M code model was found in this session.
- No official SmolLM3 numbers were collected. SmolLM3 is about 3B parameters, so it is a CONTRAST only.
- No verified Qwen3-0.6B benchmark table was collected.
- The official English Gemma 3 270M blog and HF card benchmark tables were not opened. Its IFEval figure comes from secondary reports.

## 2. Scaling laws and capacity at the small end (how much fits in N parameters)

### Takeaway
Controlled studies put stored knowledge at about 2 bits per parameter (Allen-Zhu & Li) to about 3.6 bits per parameter (Morris et al.). So a 100M-parameter model can hold only about 25-45 MB of memorised information. That is the hard ceiling on factual breadth. Within a fixed size, shape matters a little: deep-and-thin beats shallow-and-wide by about 1-1.5 points. Data can be repeated up to about 4 epochs with little loss.

### Cited Findings
- FACT (8 Apr 2024): "Physics of Language Models: Part 3.3" (Allen-Zhu & Li) finds that language models "can and only can store 2 bits of knowledge per parameter", even when quantised to int8. On that estimate a 7B model would store about 14B bits, which the authors say exceeds English Wikipedia plus textbooks. GPT-2 with rotary embeddings matches or beats LLaMA/Mistral (GatedMLP) at knowledge storage, especially with shorter training. Prepending a domain name (for example wikipedia.org) to training data significantly increases capacity. The paper reports 12 results in total. — [arXiv 2404.05405](https://arxiv.org/abs/2404.05405)
- FACT (30 May 2025, v3 18 Jun 2025): Morris et al., "How much do language models memorize?", trained hundreds of transformers from 500K to 1.5B parameters. GPT-style models have a capacity of "approximately 3.6 bits per parameter". Models memorise until capacity fills, after which "grokking" begins and generalisation takes over. — [arXiv 2505.24832](https://arxiv.org/abs/2505.24832)
- FACT (22 Feb 2024): depth versus width sweeps at about 125M-160M parameters (zero-shot commonsense average / TriviaQA 5-shot F1):

  | Layers | Zero-shot average | TriviaQA F1 |
  |---|---|---|
  | 4 | 43.3 | 3.9 |
  | 6 | 42.3 | 4.9 |
  | 12 | 43.9 | 6.1 |
  | 24 | 44.8 | 7.2 |
  | 30 | 44.8 | 6.8 |
  | 42 | 44.5 | 7.2 |
  | 62 | 44.7 | 7.0 |

  At about 350M parameters the average rises from 47.1 (5 layers) to 49.8 (32 layers), then plateaus (49.5 at 66 layers). — [MobileLLM, arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2)
- FACT (same paper, 125M scale), component gains:
  - SwiGLU: +1.3 (42.6 to 43.9)
  - Deep-thin shape: +0.9
  - Sharing input and output embeddings: −0.2, while cutting parameters from 135.0M to 118.6M (about 12% fewer)
  - Grouped-query attention: +0.4
  - Overall, the abstract claims +2.7 points over the previous best 125M model and +4.3 over the previous best 350M model.
  - — [arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2)
- FACT (25 May 2023; NeurIPS 2023): Muennighoff et al. ran 400 training runs, up to 9B parameters and 900B tokens. Under a fixed compute budget, "training with up to 4 epochs of repeated data yields negligible changes to loss" compared with unique data. With more repetition, the value of extra compute decays to zero. — [arXiv 2305.16264](https://arxiv.org/abs/2305.16264)
- FACT (29 Mar 2022): Chinchilla (Hoffmann et al.) trained over 400 models from 70M to over 16B parameters on 5-500B tokens. For compute-optimal training, "for every doubling of model size the number of training tokens should also be doubled." The commonly quoted ratio of about 20 tokens per parameter comes from the paper body, not the abstract, and was not checked here. — [arXiv 2203.15556](https://arxiv.org/abs/2203.15556)
- FACT (18 Jul 2024; NeurIPS 2024): "Scaling Laws with Vocabulary" (Tao et al.) trained models from 33M to 3B parameters on up to 500B characters. Optimal vocabulary grows with compute ("larger models deserve larger vocabularies"). The authors predict Llama2-70B should have used at least 216K tokens instead of 32K. At the same 2.3e21 FLOPs, going from a 32K to a 43K vocabulary raised ARC-Challenge from 29.1 to 32.0. — [arXiv 2407.13623](https://arxiv.org/abs/2407.13623)
- FACT (Dec 2023): Zoology (Arora et al.) found that 82% of the perplexity gap between attention and gated-convolution models (up to 2.1 perplexity points on the Pile) is explained by in-context associative recall. A 70M attention model beats a 1.4B gated-convolution model on associative recall. — [arXiv 2312.04927](https://arxiv.org/abs/2312.04927)

### Inferences
- INFERENCE (arithmetic): 100M parameters × 2 to 3.6 bits ≈ 200 to 360 Mbit ≈ 25 to 45 MB of memorised content. Trivia, API details and library knowledge all compete for this space. Broad factual knowledge therefore cannot fit inside a 100M model and must come from outside (retrieval or tools; see section 4).
- INFERENCE: Because SmolLM2-135M saw 2T tokens (about 15,000 tokens per parameter, far beyond Chinchilla's roughly 20), small models in practice are trained far past "compute-optimal". The limit at this size is capacity, not data.
- INFERENCE: The vocabulary law implies small models deserve small vocabularies. Gemma 3 270M's 256k vocabulary (about 170M of 270M parameters in embeddings) is a deliberate choice for multilingual coverage and fine-tuning, not a per-parameter optimum. For English plus Python alone, a 32K-50K vocabulary with tied embeddings is the cheaper option (MobileLLM: tying saves 12% of parameters for a 0.2-point cost). This is reasoning, not a measured result for this exact setting.
- INFERENCE: The depth sweep shows shape gains of about 1-1.5 points: real but small. Going from 30 to 60 layers buys nothing.
- INFERENCE: Zoology suggests that at small size, being able to look back precisely at earlier text (attention or something equivalent) is worth more than raw parameter count for in-context tasks such as copying variable names in code.

### Gaps
- Tao et al. report no explicit optimal vocabulary for about 100M models in the abstract.
- I recall the remaining Physics 3.3 results (1000 versus 100 exposures per fact; int4 lowering capacity to about 0.7 bits per parameter; MoE efficiency), but they were not visible on the abstract page. They are UNVERIFIED.

## 3. Getting more from the same parameters (sharing, recurrence, test-time compute, quantisation, data, distillation)

### Takeaway
Measured parameter-free gains are mostly small on general language benchmarks:
- Layer sharing: about +0.7 points
- Better training objectives (BabyLM): a few points
- Synthetic data restructuring (LintSeq): +3.7 HumanEval pass@1 at 150M

The big wins are narrow:
- Recursion plus deep supervision (TRM) on puzzle tasks
- Repeated sampling plus a verifier for code, which can roughly triple the number of problems solved

### Cited Findings
- FACT (22 Feb 2024): MobileLLM-LS, which runs each block twice in a row ("immediate block-wise repeat"), adds +0.7 (125M) and +0.8 (350M) zero-shot points with no extra parameters. Execution time on an iPhone 13 barely changes (15.6 ms to 16.0 ms). A 60-layer model without sharing took 29.0 ms. — [arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2)
- FACT (Oct 2025; ARC Prize 2025 paper award, 1st place): Tiny Recursive Model (TRM, Jolicoeur-Martineau, Samsung). One 2-layer network recurses n=6 latent steps for each of T=3 updates (42 recursions), with up to 16 deep-supervision steps. Results:

  | Model | Params | Sudoku-Extreme | Maze-Hard | ARC-AGI-1 | ARC-AGI-2 |
  |---|---|---|---|---|---|
  | TRM-Att | 7M | 74.7 | 85.3 | 44.6 | 7.8 |
  | TRM-MLP | 5M | 87.4 | — | — | — |
  | HRM | 27M | 55.0 | 74.5 | 40.3 | 5.0 |
  | Direct prediction | 27M | 0.0 | 0.0 | 21.0 | 0.0 |

  — [arXiv 2510.04871](https://arxiv.org/html/2510.04871v1)
- FACT (same paper, ablations on Sudoku-Extreme):
  - Full TRM: 87.4
  - Separate networks: 82.4
  - No EMA: 79.9
  - 4 layers: 79.5 (fewer layers generalised better)
  - Self-attention instead of MLP: 74.7
  - 1-step gradient: 56.5
  - Mixture-of-experts, weight tying and TorchDEQ fixed-point iteration all hurt.

  Training used about 1,000 examples with 1,000 augmentations each. ARC needed 4 H100s for about 3 days and voting over 1,000 augmentations at test time. Stated limits: TRM is supervised, not generative (one deterministic answer), and the MLP variant fails on 30x30 grids. — [arXiv 2510.04871](https://arxiv.org/html/2510.04871v1)
- FACT (15 Aug 2025): the ARC Prize analysis of HRM verified 32% on ARC-AGI-1 and 2% on ARC-AGI-2, below the paper's claim. Its findings:
  - A similarly sized (about 27M) plain transformer came within about 5 points, so the "hierarchical" architecture gave little benefit.
  - The outer refinement loop drove the gains: going from 1 to 2 loops added about 13 points, and 1 to 8 loops roughly doubled the score.
  - Training with refinement improved single-pass inference by more than 15 points.
  - 300 augmentations reach near-maximum performance.
  - HRM is "purely transductive": a puzzle_id embedding means it can only handle puzzles it saw during training.

  — [ARC Prize blog: The Hidden Drivers of HRM's Performance](https://arcprize.org/blog/hrm-analysis)
- FACT (31 Jul 2024): "Large Language Monkeys" found that coverage (the share of problems solved by at least one sample) grows roughly log-linearly with the number of samples, across four orders of magnitude. On SWE-bench Lite, DeepSeek-Coder-V2 went from 15.9% (one sample) to 56% (250 samples). Without an automatic verifier, majority voting and reward models plateau beyond several hundred samples. — [arXiv 2407.21787](https://arxiv.org/abs/2407.21787)
- FACT (Oct 2024): small-model repeated sampling (temperature 1). TinyCodeLM-LintSeqInstruct 150M goes from HumanEval pass@1 6.4 to pass@10 17.7 and pass@50 22.6. Its MBPP pass@50 is 34.5. The 400M model reaches HumanEval pass@50 26.8 and MBPP pass@50 39.6. Restructuring the same instruction data into linter-guided edit sequences (LintSeq) raises 150M pass@1 from 9.1 to 12.8 and pass@10 from 13.2 to 20.6 (temperature-tuned). — [arXiv 2410.02749](https://arxiv.org/html/2410.02749v1)
- FACT (27 Feb 2024): BitNet b1.58 uses ternary weights {-1, 0, 1}. The abstract claims it matches a full-precision Transformer of the same size and training tokens on perplexity and end tasks, while being cheaper in latency, memory, throughput and energy. The abstract gives no model sizes or numbers. — [arXiv 2402.17764](https://arxiv.org/abs/2402.17764)
- FACT (MobileLLM): W8A8 post-training quantisation costs only 0.0-0.4 zero-shot points at 125M-350M. — [arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2). Allen-Zhu & Li find knowledge capacity is kept at int8. — [arXiv 2404.05405](https://arxiv.org/abs/2404.05405)
- FACT (8 Nov 2025): BabyLM 2025 winners:
  - Strict, NLP score: Simple-Diffusion, a diffusion masked LM
  - Strict, human-likeness: CLASS-IT, instruction-tuning
  - Strict-Small, NLP score: AMLM-Hard-Decay, which masks the tokens hardest to predict
  - Strict-Small, human-likeness: MoEP, modular mixture of experts
  - Interaction: BLM, where a Llama teacher scores a student's story completions for coherence, readability and creativity, fed back as an RL signal

  The organisers conclude that curriculum learning "remains popular" but the best approaches modified the pretraining objective or architecture. Simple steps such as better preprocessing and hyperparameter tuning also helped. — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)
- FACT (same report, Table 3): in the Strict (100M-word) track, no submission beat last year's GPT-BERT baselines on NLP score. Best submission: 58.4. Baselines: 57.8 to 63.0. Only the Strict-Small and Interaction tracks had submissions that beat the baselines. In Strict-Small, AMLM-Hard-Decay scored 58.3 against the best baseline's 57.3. Interaction: BLM 54.4 against the SimPO baseline's 54.1. — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)
- FACT (6 Dec 2024): in BabyLM 2024, a hybrid causal-masked architecture (GPT-BERT) won, and there was a strong relationship between training FLOPs and average performance. — [arXiv 2412.05149](https://arxiv.org/abs/2412.05149). In 2025, after capping total word exposure (100M Strict-Small, 1B others), the organisers found "not a complete correlation" between FLOPs and performance, with a positive correlation only in the Interaction track. — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)
- FACT (2023 edition, per search summary of the findings paper): LTG-BERT-based winners outperformed models trained on trillions of words on the challenge evaluation. Curriculum learning attempts were "largely unsuccessful". — [arXiv 2504.08165](https://arxiv.org/abs/2504.08165) (abstract not opened directly)
- FACT (Morris et al. 2025): grokking-like generalisation appears once memorisation capacity saturates. — [arXiv 2505.24832](https://arxiv.org/abs/2505.24832)

### Inferences
- INFERENCE: In the open-ended language and code studies found here, the gain from extra computation (looping, sharing) is about 1 point, not a step change. The order-of-magnitude recurrence results (TRM/HRM) are on fixed-format puzzles trained with heavy augmentation, and the ARC Prize analysis attributes much of the effect to iterative refinement and deep supervision rather than to the architecture itself.
- INFERENCE: For Python, the strongest parameter-free lever measured is "sample many, check with tests": about 6% to about 23% HumanEval at 150M from 1 to 50 samples. This needs a real verifier (unit tests or an interpreter). Without one, voting plateaus.
- INFERENCE: Quantisation does not add capability, but it shrinks memory traffic. It lets you run more parameters or more samples per second in the same RAM and bandwidth budget.
- INFERENCE: The BabyLM evidence fits "objective and data matter, curriculum ordering rarely does". When compute and data are capped, clever objectives (diffusion MLM, hard-token masking, teacher feedback) give gains of a few points.

### Gaps
- Universal Transformer, ALBERT, looped transformers and adaptive computation time were not re-fetched in this session, so I have no verified numbers for them here.
- No verified numbers for distillation into sub-150M models (for example MiniLLM, DistilGPT-2), Cosmopedia, or MoE at under 150M.
- No verified BitNet b1.58 result at 150M or below. I recall that the paper's parity claim starts around 3B parameters, but this is UNVERIFIED.
- Self-consistency results for sub-150M models were not found.

## 4. Compensating with external resources (retrieval, tools, verifiers, agent components)

### Takeaway
External help is the only route to breadth for a small model: knowledge must live outside the weights. The best-evidenced forms are:
- A verifier loop for code (tests or execution)
- Narrow tool or function calling after fine-tuning: MobileLLM-350M roughly matched LLaMA-2-7B on API intent exact-match

The influential NVIDIA "SLMs are the future of agentic AI" paper is a position paper with no experiments in its abstract.

### Cited Findings
- FACT (2 Jun 2025; v2 15 Sep 2025; the arXiv page also lists a v3 dated 22 Sep 2026): Belcak et al. (NVIDIA), "Small Language Models are the Future of Agentic AI", is explicitly a position paper and "a value statement". It argues SLMs are sufficiently powerful, more suitable and more economical for many agent calls, and outlines an LLM-to-SLM agent conversion algorithm. The abstract has no benchmark numbers and no formal SLM size threshold. — [arXiv 2506.02153](https://arxiv.org/abs/2506.02153)
- FACT (MobileLLM, 2024): API-calling exact-match intent 65.3 (350M) against 62.8 (LLaMA-v2 7B). — [arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2)
- FACT (15 Jan 2026): the ARC Prize 2025 technical report calls the "refinement loop" the defining theme of 2025: per-task iterative optimisation guided by feedback, including test-time training, zero-pretraining models, evolutionary program synthesis, and chain-of-thought with a verifier. Results:
  - Kaggle 1st place: NVARC, 24.03% on the ARC-AGI-2 private set, using test-time training and heavy synthetic data, at about $0.20 per task
  - 2nd: ARChitects, 16.53%, a masked-diffusion LM with recursive self-refinement
  - CompressARC (paper award, 3rd): 76K parameters, no pretraining, about 20% on ARC-AGI-1 evaluation and 4% on ARC-AGI-2, about 20 minutes per puzzle on an RTX 4070
  - Frontier CONTRAST: Gemini 3 Pro with a refinement harness, 54% at about $31 per task. The report notes such harnesses still depend on the base model's knowledge coverage.

  — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- FACT (1 Nov 2019; ICLR 2020): kNN-LM (Khandelwal et al.) interpolates an LM with nearest-neighbour lookup over a datastore of cached hidden states. It reached a then state-of-the-art WikiText-103 perplexity of 15.79, 2.9 points better than the base LM, with no additional training. Domain adaptation works by swapping the datastore. The base model was a large (about 247M) WikiText-103 model; that size comes from the paper body and was not checked here. — [arXiv 1911.00172](https://arxiv.org/abs/1911.00172)
- FACT: on verifiers, see Large Language Monkeys: coverage only turns into accuracy when an automatic verifier exists. — [arXiv 2407.21787](https://arxiv.org/abs/2407.21787)
- FACT (2025): BabyLM's Interaction track showed teacher-model feedback can produce competitive small models: BLM won both metrics (NLP 54.4). — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)

### Inferences
- INFERENCE: With a 25-45 MB knowledge ceiling (section 2), a small model should act as a language and reasoning "controller" that looks things up, through retrieval over local docs or Python documentation, and runs code to check itself. It should not act as an encyclopaedia.
- INFERENCE: The agentic-SLM case rests mostly on cost and latency, plus fine-tuned narrow skills. Measured evidence at 150M or below is thin; most cited "SLM" agents are 1B-9B.

### Gaps
- RETRO and other retrieval-augmented LMs were not re-fetched. No verified retrieval gains specifically for sub-150M models were collected; kNN-LM's 2.9-point gain is at a larger base model.
- FunctionGemma 270M: the reported "58% to 85%" Mobile Actions accuracy could NOT be verified. Google's tutorial page gave no numbers in the excerpts seen. A community fine-tune reports 99.67% token-level accuracy, a different metric. — [Google AI docs](https://ai.google.dev/gemma/docs/mobile-actions); [Featherless listing](https://featherless.ai/models/litert-community/FunctionGemma_270M_Mobile_Actions)
- No measured head-to-head of a sub-150M model with and without retrieval on open-domain QA was found.

## 5. Cheap benchmarks that are meaningful below about 50M parameters

### Takeaway
Below 50M parameters, the benchmarks that still separate models are:
- Grammar minimal pairs: BLiMP, but it saturates (BabyLM models reach Llama-70B levels)
- EWoK world-knowledge minimal pairs
- WUG morphology tests
- Entity tracking
- Synthetic recall tests (MQAR)
- TinyStories-style generation graded by a strong model

Standard knowledge and maths benchmarks (TriviaQA, GSM8K, MMLU) sit at or near the floor even at 135M.

### Cited Findings
- FACT (2025): the BabyLM 2025 evaluation suite includes BLiMP, EWoK (Elements of World Knowledge), a GLUE subset, entity tracking, WUG (adjective and past-tense) tests, reading-time prediction and age-of-acquisition fit. On training dynamics:
  - BLiMP rises steadily with training words.
  - WUG past-tense shows no change for the first 10-50M words, then a phase shift.
  - Entity tracking is U-shaped for Strict models.
  - Reading-time predictions are variable.

  — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)
- FACT (2025): some BabyLM models are comparable to Llama-70B on BLiMP, but fall short of humans on GLUE. — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)
- FACT (2025): an outstanding-paper result (Askari et al.) found that pragmatic sensitivity to Gricean maxims improves with scale, but models trained on 100M words "fall well short of children's abilities". — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28)
- FACT (2023): Zoology's MQAR (multi-query associative recall) is a synthetic task that predicts most of the attention versus convolution quality gap. — [arXiv 2312.04927](https://arxiv.org/abs/2312.04927)
- FACT: SmolLM2-135M floor effects: TriviaQA 4.1, GSM8K 1.4, Winogrande 51.3 (near the 50% chance level). — [HF card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M)
- FACT: HumanEval at 85M-160M ranges from 2.1 (PolyCoder 160M) to 12.8 pass@1 (TinyCodeLM). — [arXiv 2410.02749](https://arxiv.org/html/2410.02749v1)

### Inferences
- INFERENCE: HumanEval has 164 problems, so one problem is about 0.6 points. At 150M, differences of 1-2 points are noise. Pass@10 or pass@50 with fixed sampling settings, plus MBPP(+), give a more stable signal.
- INFERENCE: For a cheap general-ability dashboard below 50M parameters, a sensible set is BLiMP, EWoK, entity tracking, MQAR, held-out bits-per-byte on the target data (English plus Python), and a small HumanEval/MBPP pass@k. MMLU, GSM8K and TriviaQA would mostly read near zero or chance.

### Gaps
- No verified enwik8/text8 bits-per-character numbers for current small models were collected.
- No Long Range Arena results at small scale were collected.
- No EWoK absolute scores were extracted from the BabyLM report (they are in figures).
- No verified ARC-AGI results for small generative LMs were found. The tiny ARC results are all purpose-built supervised or test-time-trained solvers.

## 6. Fundamental limits, negative results, and counter-examples

### Takeaway
Small models reliably fail at factual breadth (capacity of about 2-3.6 bits per parameter) and multi-step maths (GSM8K about 1%). Architecture tweaks for general language buy about 1-4 points, and compute (FLOPs) explained BabyLM 2024 results well.

Real order-of-magnitude parameter savings appear only where the task has strong structure:
- Associative recall (attention versus convolution)
- ARC and Sudoku solvers built for the task and trained per dataset, with heavy augmentation and refinement loops

### Cited Findings
- FACT: TriviaQA 4.1 and GSM8K 1.4 for SmolLM2-135M (trained on 2T tokens). — [HF card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M). TriviaQA F1 about 14 for MobileLLM-125M. — [arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2)
- FACT: knowledge capacity limits of 2 bits per parameter ([arXiv 2404.05405](https://arxiv.org/abs/2404.05405)) and about 3.6 bits per parameter ([arXiv 2505.24832](https://arxiv.org/abs/2505.24832)).
- FACT (negative result): the ARC Prize found HRM's hierarchical architecture had "minimal performance impact" against a similarly sized transformer. The gains came from the outer refinement loop and augmentation, and the model is transductive (puzzle_id embedding). — [arcprize.org/blog/hrm-analysis](https://arcprize.org/blog/hrm-analysis)
- FACT (negative result): in BabyLM 2025's Strict track, no submission beat the previous year's baseline on NLP score. — [ACL Anthology 2025.babylm-main.28](https://aclanthology.org/2025.babylm-main.28). In 2024, performance tracked training FLOPs. — [arXiv 2412.05149](https://arxiv.org/abs/2412.05149)
- FACT (counter-example): TRM at 7M parameters scores 44.6% on ARC-AGI-1, against DeepSeek R1 (671B) 15.8%, o3-mini-high 34.5% and Gemini 2.5 Pro 37.0%. On ARC-AGI-2 it scores 7.8% against Gemini 2.5 Pro's 4.9%. Grok-4-thinking (66.7 / 16.0) remains far ahead. — [arXiv 2510.04871](https://arxiv.org/html/2510.04871v1). CompressARC reaches about 20% on ARC-AGI-1 with 76K parameters and no pretraining. — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- FACT (counter-example limits): TRM is not generative, gives one deterministic answer, needs task-family-specific choices (MLP works on Sudoku but fails on large grids), and its authors have no theory for why recursion beats depth. — [arXiv 2510.04871](https://arxiv.org/html/2510.04871v1)
- FACT (inductive-bias counter-example): a 70M attention model beats a 1.4B gated-convolution model on associative recall, a roughly 20x parameter gap from the architecture choice. — [arXiv 2312.04927](https://arxiv.org/abs/2312.04927)

### Inferences
- INFERENCE: TRM/HRM-style wins do not transfer to "a small model that does many things": they are narrow, supervised, per-task solvers. They show that iterative refinement with feedback is powerful. They do not show that a 7M general LM can reason broadly.
- INFERENCE: For general English and Python, the honest expectation at 100M-150M is about SmolLM2-135M or TinyCodeLM-150M level. Realistic gains from better data, objectives, sharing and quantisation are a few points. Big jumps in breadth must come from retrieval, tools and verification, not from architecture.
- INFERENCE: The "no free lunch" picture is not uniform. For in-context recall, architecture matters by about 20x. For stored knowledge, almost nothing beats parameters.

### Gaps
- No equal-compute Transformer versus Mamba versus RWKV study at under 150M was fetched. RWKV-169M's zero-shot 43.6 against Pythia-160M's 42.5 (from the MobileLLM table) is the only incidental data point.
- AlphaFold-style or equivariant-network parameter-saving evidence was not collected; it is out of scope for English and Python.
- Robustness and long-horizon failure rates for sub-150M models were not quantified in this session.

## 7. Speed on Apple Silicon (MLX), architecture and quantisation effects

### Takeaway
On M4-class Macs, sub-1B 4-bit models decode at hundreds of tokens per second. Qwen3-0.6B runs at about 356 tok/s in mlx-lm and about 525 tok/s in vllm-mlx on an M4 Max. A 100M-150M model will be limited by per-layer overhead rather than memory bandwidth, so very deep-thin designs cost speed. Layer sharing is nearly free.

### Cited Findings
- FACT (27 Jan 2026): vllm-mlx paper (Barrios), M4 Max with 128 GB, all models 4-bit. Decode throughput (tok/s):

  | Model | vllm-mlx | mlx-lm | llama.cpp |
  |---|---|---|---|
  | Qwen3-0.6B | 525.5 | 356.2 | 281.5 |
  | Llama-3.2-1B | 461.9 | 347.1 | 331.3 |
  | Qwen3-4B | 159.0 | 128.9 | 118.2 |

  vllm-metal gave 365.8 on Qwen3-0.6B. Continuous batching gives 4.3x aggregate throughput at 16 concurrent requests. — [arXiv 2601.19139 (HTML v2)](https://arxiv.org/html/2601.19139v2)
- FACT (9 Oct 2025): a comparison on an M2 Ultra (192 GB) with Qwen-2.5 models found MLX gives the highest sustained generation throughput, while MLC-LLM gives lower time-to-first-token for moderate prompts. The abstract page gives no numbers. — [arXiv 2511.05502](https://arxiv.org/abs/2511.05502)
- FACT (2024): MobileLLM on an iPhone 13 (FP16) measured execute times of 15.6 ms (125M, 30 layers), 16.0 ms (with layer sharing) and 29.0 ms (60-layer non-shared). The introduction claims about 50 tok/s for 125M. — [arXiv HTML 2402.14905v2](https://arxiv.org/html/2402.14905v2)
- FACT (secondary, Medium; not verified against Apple specs): the M4 Pro has 273 GB/s memory bandwidth. In MLX it ran a 30B-class MoE (Nemotron 3 Nano, about 3B active) at about 83 tok/s, against 52 tok/s in llama.cpp. — [Medium post](https://medium.com/@andreask_75652/apples-m4-pro-is-faster-than-an-m2-max-for-nemotron-3-nano-with-mlx-2f19efbc5e50)
- FACT (Aug 2025): INT4 Gemma 3 270M used 0.75% of a phone battery over 25 conversations (Google internal). — [VentureBeat](https://venturebeat.com/ai/google-unveils-ultra-small-and-efficient-open-source-ai-model-gemma-3-270m-that-can-run-on-smartphones)

### Inferences
- INFERENCE (arithmetic): a 150M model at 4-bit is about 75 MB, and at bf16 about 300 MB. At 273 GB/s, streaming the weights alone would allow thousands of tokens per second. Measured 0.6B throughput (hundreds of tok/s) shows small models are bound by kernel launches, per-layer overhead and the Python or sampling loop, not by bandwidth. For example, each layer adds sequential kernels, so a 30-layer deep-thin model is slower per token than a 12-layer one of equal size (consistent with MobileLLM's 60-layer timing).
- INFERENCE: For "sample many plus verify" on a laptop, batched decoding (continuous batching, 4.3x at 16 requests) matters more than per-stream speed. Throughput of thousands of candidate programs per minute is plausible for a 150M model, but was not measured here.
- INFERENCE: Attention versus scan (Mamba-style) speed differences matter mainly at long context, where the KV cache grows. At short code-completion contexts on Apple Silicon there is no measured evidence here that scans are faster.

### Gaps
- No primary measurement of a 100M-150M model's tok/s on an M4 Pro specifically was found.
- No MLX benchmark comparing Mamba or RWKV with Transformers at small size was found.
- Apple's official M4 Pro bandwidth spec was not fetched.
- Apple's MLX-on-M5 research post ([machinelearning.apple.com](https://machinelearning.apple.com/research/exploring-llms-mlx-m5)) was seen in search but not opened.
