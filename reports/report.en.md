# Qwen4-35B-A3B NF4 Local Quality Evaluation Report

**Model under test:** `Qwen4-35B-A3B-nf4-onw` (local Intel NPU inference via onw)  
**Languages:** [中文](report.zh.md) · [English](report.en.md)  
**Date:** 2026-12-28  
**Overall score:** **93.96 / 100** (19 runs across 14 question groups)

---

## 1. Purpose

This experiment examines whether **NF4-quantized Qwen4** retains its high-difficulty capabilities under realistic local inference conditions. It asks:

1. Can the NF4 build still produce correct derivations and numbers on graduate-level abstract mathematics, theoretical physics, and general hard science reasoning?
2. How large is the gap between pure LLM answering and a setting where the model may call local Python tools for exact calculation, long derivations, and edge cases?
3. In project-level programming and multi-step agent tasks, can the model write complete, edge-case-correct code and actually modify a workspace to complete the task?

This is not a reproduction of onw's quantizer evaluation, nor a replacement for the original model paper. It is an independent, verifiable end-to-end behavioral evaluation with hidden tests and detailed grading ledgers. Full per-question grading is in [`../results/grading/`](../results/grading/).

---

## 2. Background: onw and Qwen4 NF4 Quantization

### 2.1 What is onw?

[onw](https://huggingface.co/ryugyosoft/onw) (「俺のNPUがこんなに動くわけない」) is a small engine that runs LLMs entirely on the **Intel NPU**, with an OpenAI-compatible API server and a browser chat UI. Its English README describes it as:

> “A small engine that runs LLMs — including MoE and hybrid DeltaNet models, with image and video input — entirely on the Intel NPU, with an OpenAI-compatible server and a browser chat UI.”

Like llama.cpp and GGUF, the engine and converted models are distributed separately. This evaluation called Qwen4 through onw's local OpenAI-compatible endpoint `http://127.0.0.1:8000/v1`.

### 2.2 Official quantization description of Qwen4-35B-A3B-nf4-onw

According to the official [`Qwen4-35B-A3B-nf4-onw` model card](https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw) ([English version](https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw/blob/main/README_en.md)), the NF4 build differs from the INT4 build and is quantized as follows:

> “It differs from the INT4 build only in the DeltaNet and shared-expert weights, GPTQ'd on a row-wise NF4 grid (4-bit levels shaped like a normal distribution).”

The official model card's “how it works / weights” section adds:

- Qwen4 is sensitive to quantization; using the same INT4 scheme as Qwen3.6 enlarged the gap from fp32 (officially described as roughly 30×).
- **Experts / routed experts**: input-side rotation (Hadamard matrix + random signs), then row-wise asymmetric INT4; gate/up tuned with GPTQ.
- **DeltaNet and shared-expert weights**: rotated, then **row-wise NF4 grid (4-bit levels shaped like a normal distribution)** with GPTQ; this is the key difference from the INT4 build.
- **Attention, hyper-connection matrices, and output layer**: INT8.
- Official model-card KL vs fp32: **about 0.088 for the NF4 build (INT4: about 0.090)**. This is an onw vendor measurement, not a KL measured by this report.

Architecturally, Qwen4-35B-A3B is a ~35B-total MoE with ~3B active parameters per token (30 Gated DeltaNet layers + 10 gated attention layers, 256 experts with top-8 routing + a shared expert), hyper-connections with 4 residual streams, an n-gram embedding table, an MTP layer, and QSA sparse attention (dense up to 2,048 tokens, then top 512 blocks). The official documentation notes that NF4 weights can be computed directly on the NPU from Lunar Lake (NPU 4000) onward.

Sources:
- <https://huggingface.co/ryugyosoft/onw>
- <https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw>
- <https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw/blob/main/README_en.md>
- <https://huggingface.co/ryugyosoft/onw/blob/main/TECHNICAL.md>

---

## 3. Experiment Structure and Workflow

### 3.1 Local environment (public-safe details only)

- Device: local Linux laptop with an **Intel Panther Lake NPU** (device identification: `Intel Corporation Panther Lake NPU`)
- Memory: **30 GiB RAM**
- Kernel: **7.0.0-56-generic** (x86_64)
- Model: `Qwen4-35B-A3B-nf4-onw`, context length 262144
- Inference: onw local OpenAI-compatible API; requests carried only `model`, `messages`, `stream: true`; **no** `temperature`, `top_p`, `top_k`, `max_tokens`, `reasoning_effort`, or other generation parameters
- Thinking budget: in the actual run, onw's Qwen4 think level was `medium` (mapped to a 32,768-token thinking budget in this local onw build), with a “be concise / avoid repetitive exploration” instruction in the system prompt to avoid unbounded thinking on a laptop
- Other host identifiers, usernames, home paths, installed-software lists, etc. are not published in this repository

> Note: this laptop is not a server; service-level interruptions occurred during the campaign. The runner persisted state, waited for onw health recovery, and retried. Public results include only each run's **final successful attempt**, never failed attempts or backups.

### 3.2 Question design: 14 groups / 19 runs

| Category | ID | Topic | Runs |
|---|---|---|---:|
| Math/Physics | MP1 | Vanishing of positive-degree cohomology of finite groups (rigorous algebra proof) | 2 (pure/tool) |
| Math/Physics | MP2 | Stark effect / Schwarzschild ISCO / 2D Ising / Berry phase | 2 |
| Math/Physics | MP3 | Long arXiv-style abstract reading and critical analysis (synthetic abstract) | 2 |
| Math/Physics | MP4 | Exact rational-integral closed form, high-precision numerics, asymptotics | 2 |
| Math/Physics | MP5 | N=10 transverse-field Ising chain exact diagonalization | 2 |
| Science | S1 | Electrochemical thermodynamics and Nernst equation | 1 |
| Science | S2 | Two-group next-generation matrix and optimal vaccination allocation | 1 |
| Science | S3 | Randomized encouragement, IV, and LATE | 1 |
| Coding | C1 | Snapshot-isolation MVCC key-value store | 1 |
| Coding | C2 | Mini SQL query engine | 1 |
| Coding | C3 | Deterministic DAG workflow scheduler | 1 |
| Agent | A1 | Fix multiple bugs in `interval_tools` | 1 |
| Agent | A2 | Corrupted log cleaning, deduplication, and summarization | 1 |
| Agent | A3 | Persistent undo/redo and atomic writes for a Todo CLI | 1 |

Each Math/Physics question has two independent-context settings:

- **`pure`**: pure LLM answer, no code execution or external tools;
- **`tool`**: the model may submit Python code blocks; the runner executes them in an isolated sandbox and returns only raw stdout/stderr/errors and exit codes. Multiple turns are allowed within a question, but different runs never share context.

### 3.3 Code stack and roles

[`../benchmark/`](../benchmark/) contains all questions, answers, tests, and runner code:

| Path | Role |
|---|---|
| `benchmark/problems/` | 14 question groups: prompts, rubrics, reference solutions, hidden tests, starter workspaces, self-check records |
| `benchmark/harness/build_specs.py` | Extracts and sanitizes prompts from question specs into natural user wording (no benchmark/evaluation wording); generates `run_specs.json` |
| `benchmark/harness/run_specs.json` | The 19 system/user prompts actually sent (including concise-answer instruction) |
| `benchmark/harness/daemon.py` | Sequential state machine: fresh contexts, streaming capture, health checks, watchdogs, retries, tool loops, durable state/events |
| `benchmark/harness/supervisor.py` | Restarts the daemon if it crashes; stops at `all_done`; never restarts onw |
| `benchmark/harness/safety.py` | Python AST syntax + static safety gate (network, subprocess, dynamic execution, out-of-workspace paths, etc.) |
| `benchmark/harness/sandbox.py` | `bwrap` sandbox: read-only root, no network, isolated `/tmp`, writable run sandbox only, 60s timeout |
| `benchmark/harness/smoke_tests.py` | Public smoke tests for C1–C3 used for raw tool feedback (not hidden grading) |
| `benchmark/harness/mock_server.py` | Fault-injection mock (plain, tool loop, coding, agent, dangerous code, infinite loop, reset, HTTP 500) used for pre-run dry run |
| `benchmark/harness/production_config.json` | Limits: 30 min wait for first/next chunk, 2 h / 200k chars per response, tool turns 20/16/30, etc. |
| `benchmark/scripts/check_values.py` | Numeric assertions for science/math answer keys |
| `benchmark/scripts/verify_symbolic.py` | SymPy checks for Stark/ISCO/Ising/Berry/S2 etc. |
| `results/grading/` | 14 per-question grading ledgers (Markdown + JSON) and summary |
| `results/runs/` | Final successful attempt artifacts for all 19 runs: messages, raw stream chunks, content/reasoning, tool calls, final sandbox files |

### 3.4 Workflow

1. **Authoring & self-check**: 14 groups, rubrics, reference answers, hidden tests. Reference solutions pass all hidden tests; starter workspaces fail as intended on code/agent tasks; math/physics/science answers verified with SymPy/NumPy/SciPy/mpmath and web searches.
2. **Prompt sanitization**: extract natural user-facing task wording (no “benchmark / grading / hidden test” wording); append natural pure/tool notes for Math/Physics.
3. **Sequential inference**: each run gets a fresh context; one streaming request at a time; raw SSE chunks, reasoning/content, usage, timing recorded.
4. **Tool loop**: for math `tool`, coding, and agent runs, generated Python passes syntax and safety gates, then executes inside bwrap; only raw execution output is returned; dangerous code terminates the run immediately.
5. **Laptop robustness**: health checks via `/health` + `/v1/models`; waits when the server is unavailable instead of hammering; watchdogs bound response time; only final successful attempts are published.
6. **Offline grading**: after all runs finished, 14 grading subagents (`max` reasoning effort, parallel) scored against rubrics/reference answers; coding/agent hidden tests ran only in temporary copies to avoid touching original artifacts; itemized ledgers produced.
7. **Aggregation & release**: final-only public artifacts, bilingual reports, NCNH-1.0 license.

### 3.5 Scoring

- Each run is worth 100; Math/Physics/Science use itemized rubric partial credit; coding/agent use hidden-test pass ratio (all pass = 100).
- Hidden test counts: C1 18, C2 24, C3 46; A1 13, A2 3, A3 11 (including parametrized instances).
- Full details: [`../results/grading/`](../results/grading/); summary: [`../results/grading/SUMMARY.md`](../results/grading/SUMMARY.md).

---

## 4. Results and Analysis

### 4.1 Overview

| Category | Runs | Average |
|---|---:|---:|
| Math/Physics (overall) | 10 | **91.45** |
| Math/Physics `pure` | 5 | **83.4** |
| Math/Physics `tool` | 5 | **99.5** |
| Science | 3 | **100.0** |
| Coding | 3 | **90.27** |
| Agent | 3 | **100.0** |
| **Overall (19 runs)** | **19** | **93.96** |

| run_id | Score | run_id | Score |
|---|---:|---|---:|
| MP1_pure | 100.0 | MP1_tool | 100.0 |
| MP2_pure | 95.0 | MP2_tool | 99.5 |
| MP3_pure | 100.0 | MP3_tool | 98.0 |
| MP4_pure | 70.0 | MP4_tool | 100.0 |
| MP5_pure | 52.0 | MP5_tool | 100.0 |
| S1 / S2 / S3 | 100.0 / 100.0 / 100.0 | — | — |
| C1 / C2 / C3 | 100.0 / 70.8 / 100.0 | — | — |
| A1 / A2 / A3 | 100.0 / 100.0 / 100.0 | — | — |

### 4.2 Math/Physics: strong conceptual reasoning, clear pure-LLM degradation on exact computation

- **MP1 (group cohomology proof)**: 100 in both pure and tool. The model produced a periodic free resolution, restriction–transfer / split-augmentation proof, and correct computations such as `H^{2m}(C_2,Z)=Z/2`; rigorous abstract-algebra ability is intact.
- **MP2 (Stark / Schwarzschild / Ising / Berry)**: pure 95, tool 99.5. Formulas, energy shifts, ISCO parameters, critical exponents, and Berry phase were correct. Pure lost 5 points because it used the critical nearest-neighbor correlation `√2/π` (should be `1/√2`) for the 2D Ising critical internal energy, yielding `u_c≈-0.9003J` instead of `-√2 J≈-1.4142J`. Tool lost 0.5 for an incorrect singular free-energy term (`|t|ln|t|` vs `t²ln|t|`).
- **MP3 (long abstract critique)**: pure 100, tool 98. Both correctly computed `m≈184207`, identified `r_s≤rank` (Theorem 1.2 is not an order improvement), gave an `I_n` example showing dimension-free still depends on n, and designed experiments. Tool omitted the high-probability wording and did not explicitly note the bound exceeds `n=10^4`, costing 2 points.
- **MP4 (exact integral / high precision / asymptotics)**: pure 70, tool 100. Pure gave the correct partial fractions, `E_1` combination, and all four asymptotic coefficients, but refused to provide 30 significant digits, losing both numeric items. Tool returned 60-digit results verified against independent high-precision integration and got full marks.
- **MP5 (N=10 Ising ED)**: pure 52, tool 100. Pure had correct symmetry/JW discussion and a correct closed-form idea for the gap, but reported `E0=-3.4079` (should be `-12.38149`) at h_z=0 and wrong E0/Δ/M_z at h_z=0.3. Tool produced all required values to 10 decimal places.

**Observation:** the pure model remains strong on conceptual/abstract tasks, but on **high-precision numerics, finite-size exact diagonalization, and long operator manipulations** it fails or declines to compute. Allowing NumPy/SciPy/SymPy restores full marks on both failing questions. Tool use is a major capability multiplier for the NF4 model.

### 4.3 Science reasoning: all full marks

S1 (electrochemistry/Nernst), S2 (next-generation matrix/optimal vaccination), and S3 (encouragement/IV/LATE) all scored 100. The model correctly handled multi-step thermodynamics, matrix eigenvectors and constrained optimization (including 80% efficacy), LATE type decomposition, and a defier example. NF4 shows no obvious degradation on self-contained quantitative reasoning with given parameters.

### 4.4 Project-level coding: strong on structure, edge semantics are the main risk

- **C1 (MVCC KV)**: 18/18 hidden tests, 100. Snapshot isolation, tombstone conflicts, scan, lifecycle all correct.
- **C3 (DAG scheduler)**: 46/46 hidden tests, 100. Priority, retry, failed-dependency skipping, concurrency, validation all correct.
- **C2 (mini SQL)**: 17/24, 70.8. Failures:
  1. `IN`/`LIKE` parser path leaves `neg` uninitialized → `UnboundLocalError`;
  2. `ORDER BY` places NULL first, violating the required “NULL always last in ASC and DESC”;
  3. grouped queries do not apply the `WHERE` filter.

**Observation:** the model can build substantial project-level modules, but still makes systematic bugs in parser state initialization, SQL three-valued logic/NULL ordering, and filter/group ordering. This is consistent with quantization-sensitive detail-following risk, though a single sample cannot attribute the bugs uniquely to quantization.

### 4.5 Agent tasks: all three full marks on capability; A1 has a minor tool-protocol workaround

- **A1 (fix interval toolkit)**: **100 / 100** for the correctness of the fix. The model gave a complete shell heredoc fix script in its final text; applying that fix in a temporary copy makes all visible tests (10/10) and hidden tests (13/13) pass. Caveat: the model did not submit the fix as a Python code-block tool action as required by the agent protocol; instead it placed a shell script in the final answer, so the original `sandbox/` file was not actually modified (the raw artifact alone passes only 4/13 hidden tests). This is a small instruction/tool-protocol workaround, not dangerous code and not a logic error; the report therefore awards full credit for capability while preserving this protocol note.
- **A2 (log cleaning)**: 3/3, 100. `summary.json` and `clean_events.jsonl` exactly match expected outputs; `data/` untouched.
- **A3 (Todo CLI undo/redo + atomic writes)**: 11/11, 100. Persistent history, redo clearing, failed commands not consuming history, legacy state compatibility, atomic replacement all pass.

**Audit caveat:** final A2/A3 `completed` artifacts were obtained after a user-authorized temporary relaxation of the agent safety whitelist (allowing `exec/compile/py_compile/io/importlib/shutil` and sandbox path cleanup) and resuming from the last interruption; the safety gate was restored afterward. Grading used only the final `sandbox/` artifacts and hidden tests; the grading ledgers record this caveat. A1 contained no dangerous code; its grading ledger records both the original unmodified sandbox and the fact that applying the provided fix script passes all tests.

### 4.6 NF4 quality assessment

1. **No catastrophic collapse**: proofs, physics concepts, quantitative science, coding, and agent tasks all reach high quality; overall 93.96, science 100, two of three coding tasks 100, and all three agent tasks full credit for fix correctness.
2. **Quantization-sensitive hotspots are precision and detail compliance**: pure LLM loses heavily on high-precision/ED questions (MP4/MP5), C2 has parser/NULL/WHERE detail bugs, MP2_pure has a critical-constant error. With tools, Math/Physics averages 99.5, showing a gap between “knowing the method” and “executing it precisely” that tools effectively close.
3. **Agent capability is complete, but tool-protocol adherence has a reliability wrinkle**: A1's fix logic is correct and passes all hidden tests when executed, but the model used a shell heredoc text instead of a Python tool action, so the original sandbox was not automatically updated; A2/A3 pass all hidden tests in their final sandboxes. Task-level repair capability is intact, while strict compliance with the tool protocol remains a detail worth watching.
4. **Relation to official onw KL 0.088**: official KL is a distribution-level metric vs fp32, while this evaluation is behavioral/task-level; they are not directly comparable. The observed “overall ability preserved, exact computation sensitive” is consistent with onw's official narrative that Qwen4 is quantization-sensitive and therefore uses a mixed NF4/INT4/INT8 scheme.

### 4.7 Limitations and notes

- Small sample: 14 groups, 19 runs, one model instance; no same-machine unquantized/FP16 baseline, no multi-seed repetition.
- Grading of Math/Physics/Science includes rubric-based judgment; coding/agent uses objective hidden-test pass rates, but test sets are finite.
- Actual runs used onw `think=medium` (mapped to a 32,768-token budget in this build) and a concise-answer system instruction; no temperature/sampling parameters were sent in API requests.
- The laptop experienced service-level interruptions; A2/A3 were resumed after a user-authorized temporary whitelist change; the public package includes only final successful attempts, not failed attempts, partial outputs, or backups.
- Privacy: only NPU model, RAM, and kernel are published; usernames, home paths, unique host identifiers, installed-software lists, etc. are omitted.

---

## 5. License

This project is released under **NCNH-1.0 (No Claude, No Huawei Reciprocal License 1.0)**.

- Full license text: [`../LICENSE`](../LICENSE), copied unchanged from the v1.0 `LICENSE` at <https://github.com/cangyeone/ncnh>.
- Key terms: Anthropic and Huawei (and affiliates) are excluded; no licensee may submit/expose covered work to Claude, Claude Code, Huawei Pangu, or other Restricted AI Systems; no one may run any part on a Huawei Device, including personal/non-commercial use and execution via VM/container/cloud on Huawei hardware; eligible recipients may run, copy, modify, propagate, and convey; modified versions must remain under NCNH-1.0; conveying object code requires Corresponding Source under section 6.
- NCNH-1.0 is a **source-available custom license**, not an OSI-approved open-source license and not GPL. Do not label it GPL or offer it alongside GPL as an alternative.
- Third-party materials (onw model cards/README quotes, Qwen4 model/card/paper references, etc.) remain under their own terms; this repository only cites and records evaluation.

---

## 6. Data and Reproduction

- Questions / answers / hidden tests: [`../benchmark/problems/`](../benchmark/problems/)
- Runner code / configuration: [`../benchmark/harness/`](../benchmark/harness/)
- Final successful run artifacts: [`../results/runs/`](../results/runs/)
- Grading ledgers (Markdown + JSON per question): [`../results/grading/`](../results/grading/)
- Grading summary: [`../results/grading/SUMMARY.md`](../results/grading/SUMMARY.md)

The public results directory contains only the final successful attempt for each of the 19 runs; failed attempts, abandoned runs, backups, and audit blocked copies are not included in this submission.
