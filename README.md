# Qwen4-35B-A3B NF4 本地质量评测

[English](README.en.md) · [中文报告](reports/report.zh.md) · [English Report](reports/report.en.md) · [License](LICENSE)

本仓库是对本地 **Intel NPU** 上运行的 **`Qwen4-35B-A3B-nf4-onw`**（onw 引擎，NF4 量化）的一次独立端到端能力评测。共 14 组题目、19 个 run：数学物理 5 题（每题分别运行纯 LLM `pure` 与允许本地 Python 工具 `tool` 两种设置）、科学推理 3 题、项目级编程 3 题、Agent 任务 3 题。

## 结果摘要

| 类别 / 设置 | 平均分 | 说明 |
|---|---:|---|
| 数学物理（总体） | **91.45** | 5 题 × pure/tool |
| Math/Physics `pure` | **83.4** | 无工具直接作答 |
| Math/Physics `tool` | **99.5** | 允许本机 Python 沙箱执行 |
| 科学推理 | **100.0** | S1 / S2 / S3 |
| 项目级编程 | **90.27** | C1 100、C2 70.8、C3 100 |
| Agent | **100.0** | A1 100、A2 100、A3 100 |
| **总分（19 runs）** | **93.96** | 满分 100/run |

核心发现：NF4 版 Qwen4 在抽象证明、物理/科学推理、项目级编程与 Agent 任务上整体表现强，未出现能力崩塌；但**纯 LLM 模式在高精度数值计算与精确对角化上明显失分**（MP4_pure 70、MP5_pure 52），允许工具后两题均 100；项目编程 C2 暴露了解析器状态、NULL 排序、分组过滤等边界语义 bug；A1 的修复方案全对（执行其给出的 heredoc 脚本后 13/13 隐藏测试通过），仅备注它用 shell 文本代替 Python 工具动作、原始工作区未自动落盘的小协议问题。详见中英文报告与逐题批改底稿。

## 仓库结构

```text
.
├── README.md / README.en.md        # 本入口说明（中/英）
├── LICENSE                         # NCNH-1.0 原文
├── NOTICE                          # 版权与许可声明
├── reports/
│   ├── report.zh.md                # 中文评测报告
│   └── report.en.md                # English report
├── benchmark/
│   ├── problems/                   # 14 组题面、rubric、答案、隐藏测试、初始工作区、自检
│   ├── harness/                    # 运行器/看门狗/安全检查/bwrap 沙箱/配置/mock 等
│   └── scripts/                    # 答案数值/符号核对脚本
└── results/
    ├── README.md                   # 结果目录说明
    ├── state.json                  # 最终成功运行的干净状态索引
    ├── grading/                    # 14 份逐题批改明细（.md/.json）与 SUMMARY.md
    └── runs/                       # 19 个 run 的最终成功 attempt（不含失败尝试/备份）
```

## 结果范围与隐私

- **只包含最终成功结果**：每个 run 仅保留最终成功 attempt；mid-run 失败尝试、被中止的运行、备份目录、危险代码审计副本（`*_dangerous_blocked_result.json`、`meta.dangerous_code_original.json`）均不在本仓库中。
- 本仓库公开的硬件信息仅限：NPU 型号（Intel Panther Lake NPU）、RAM（30 GiB）、内核（`7.0.0-56-generic`）；不包含用户名、家目录、主机唯一标识、已安装软件清单等隐私信息。结果文件中的本机路径已做匿名化替换。
- onw 与 Qwen4 的官方来源、模型卡引用见报告背景章节；相关第三方资料仍受各自原许可约束。

## 许可

本项目采用 [NCNH-1.0](LICENSE)（No Claude, No Huawei Reciprocal License 1.0）。禁止 Anthropic、华为及其关联方使用，禁止交给 Claude 或华为 AI 处理，禁止任何人在华为设备上运行。分发修改版须沿用本许可，分发二进制文件须按第 6 条提供对应源码。NCNH-1.0 是 source-available 自定义许可，不是 OSI 认可的开源许可。

维护者：Bruce-Fudan（GitHub: <https://github.com/Bruce-Fudan>，邮箱：<bruce-fudan@outlook.com>）。
