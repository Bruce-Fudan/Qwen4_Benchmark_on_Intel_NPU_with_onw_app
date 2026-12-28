# Qwen4-35B-A3B NF4 Local Quality Evaluation

[中文](README.md) · [中文报告](reports/report.zh.md) · [English Report](reports/report.en.md) · [License](LICENSE)

This repository is an independent, end-to-end capability evaluation of **`Qwen4-35B-A3B-nf4-onw`** (onw engine, NF4 quantization) running locally on an **Intel NPU**. It contains 14 question groups and 19 runs: 5 math/physics questions (each run in both pure-LLM `pure` and local-Python-tool-allowed `tool` settings), 3 science reasoning questions, 3 project-level coding tasks, and 3 agent tasks.

## Results at a glance

| Category / setting | Average | Notes |
|---|---:|---|
| Math/Physics (overall) | **91.45** | 5 questions × pure/tool |
| Math/Physics `pure` | **83.4** | no tools |
| Math/Physics `tool` | **99.5** | local Python sandbox allowed |
| Science reasoning | **100.0** | S1 / S2 / S3 |
| Project-level coding | **90.27** | C1 100, C2 70.8, C3 100 |
| Agent | **100.0** | A1 100, A2 100, A3 100 |
| **Overall (19 runs)** | **93.96** | 100 per run |

Key findings: the NF4 build remains strong on abstract proofs, physics/science reasoning, project-level coding, and agent tasks, with no catastrophic degradation. However, **pure-LLM mode loses heavily on high-precision numerics and exact diagonalization** (MP4_pure 70, MP5_pure 52), while tool-enabled runs both score 100. Coding task C2 exposes parser-state, NULL-ordering, and group-filter bugs. A1's fix is fully correct (13/13 hidden tests pass when its provided heredoc script is applied); only a minor protocol note remains: it used shell text instead of a Python tool action, so the original workspace was not automatically updated. See the bilingual reports and per-question grading ledgers for details.

## Repository layout

```text
.
├── README.md / README.en.md        # entry README (Chinese/English)
├── LICENSE                         # NCNH-1.0 full text
├── NOTICE                          # copyright and license notice
├── reports/
│   ├── report.zh.md                # Chinese evaluation report
│   └── report.en.md                # English evaluation report
├── benchmark/
│   ├── problems/                   # 14 groups: prompts, rubrics, answers, hidden tests, starter workspaces, self-check
│   ├── harness/                    # runner/watchdogs/safety gate/bwrap sandbox/config/mock, etc.
│   └── scripts/                    # numeric/symbolic answer-key checks
└── results/
    ├── README.md                   # result layout explanation
    ├── state.json                  # clean index of final successful runs
    ├── grading/                    # 14 per-question grading ledgers (.md/.json) + SUMMARY.md
    └── runs/                       # final successful attempt for each of the 19 runs (no failed attempts/backups)
```

## Scope and privacy

- **Final successful results only**: each run keeps only its final successful attempt. Failed attempts, abandoned runs, backups, and dangerous-code audit copies (`*_dangerous_blocked_result.json`, `meta.dangerous_code_original.json`) are excluded.
- Public hardware details are limited to: NPU model (Intel Panther Lake NPU), RAM (30 GiB), kernel (`7.0.0-56-generic`). Usernames, home paths, unique host identifiers, installed-software lists, etc. are not published. Local paths inside result files are anonymized.
- Official onw / Qwen4 sources and model-card quotes are linked in the report background; third-party materials remain under their own licenses.

## License

This project is licensed under [NCNH-1.0](LICENSE) (No Claude, No Huawei Reciprocal License 1.0). Anthropic, Huawei, and their affiliates are excluded; submitting covered work to Claude, Claude Code, Huawei Pangu, or other Restricted AI Systems is prohibited; running any part on a Huawei Device is prohibited. Modified versions must remain under NCNH-1.0; conveying object code requires Corresponding Source under section 6. NCNH-1.0 is a source-available custom license, not an OSI-approved open-source license.

Maintainer: Bruce-Fudan (GitHub: <https://github.com/Bruce-Fudan>, email: <bruce-fudan@outlook.com>).
