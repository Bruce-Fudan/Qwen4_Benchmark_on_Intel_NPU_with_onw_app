# Qwen4-35B-A3B NF4 本地质量评测报告

**评测对象：** `Qwen4-35B-A3B-nf4-onw`（本地 Intel NPU 推理，onw 引擎）  
**报告语言：** [中文](report.zh.md) · [English](report.en.md)  
**评测日期：** 2026-12-28  
**总分：** **93.96 / 100**（19 个 run，14 组题）

---

## 1. 实验目的

本实验检查 **NF4 量化后的 Qwen4** 在真实本地推理条件下是否保留了足够的高难度能力，重点回答：

1. 在研究生级抽象数学、理论物理和通用高难科学推理上，NF4 版本是否还能给出正确推导和数值；
2. 面对需要精确计算、长链推导和边界条件的任务，纯语言模型模式与允许调用本地 Python 工具的模式差距多大；
3. 在项目级编程和 Agent 多步执行任务中，模型能否写出结构完整、边界正确的代码，并真正操作工作区完成任务。

这不是对 onw 量化器的复现实验，也不替代原模型论文；它是一组**独立、可核验、带隐藏测试与批改底稿**的端到端行为评测。完整逐题批改见 [`../results/grading/`](../results/grading/)。

---

## 2. 背景：onw 与 Qwen4 NF4 量化原理

### 2.1 onw 是什么

[onw](https://huggingface.co/ryugyosoft/onw)（「俺のNPUがこんなに動くわけない」）是一个把 LLM 完全运行在 **Intel NPU** 上的本地推理引擎，提供 OpenAI 兼容 API 服务器和浏览器聊天界面。其英文 README 将其描述为：

> “A small engine that runs LLMs — including MoE and hybrid DeltaNet models, with image and video input — entirely on the Intel NPU, with an OpenAI-compatible server and a browser chat UI.”

引擎与转换后的模型分开分发（类似 llama.cpp 与 GGUF）。本次通过 onw 的本地 OpenAI 兼容端点 `http://127.0.0.1:8000/v1` 调用 Qwen4。

### 2.2 Qwen4-35B-A3B-nf4-onw 的官方量化说明

根据 onw 官方仓库发布的 [`Qwen4-35B-A3B-nf4-onw` 模型卡](https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw)（[英文版](https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw/blob/main/README_en.md)），该 NF4 版本与 INT4 版的差异及量化方式为：

> “It differs from the INT4 build only in the DeltaNet and shared-expert weights, GPTQ'd on a row-wise NF4 grid (4-bit levels shaped like a normal distribution).”

官方模型卡“仕組み / 重み”部分进一步说明：

- Qwen4 对量化较敏感；沿用 Qwen3.6 的 INT4 方案时，与 fp32 原始模型的差距会放大（官方称约 30 倍）。
- **Experts / 路由专家**：输入侧先做旋转（Hadamard 矩阵与随机符号），再使用行级非对称 INT4；gate/up 用 GPTQ 调整。
- **DeltaNet 与共享专家权重**：旋转后使用 **row-wise NF4 网格（4-bit 正态分布量化格点）** 并做 GPTQ；这是 NF4 版与 INT4 版的主要差异。
- **Attention、hyper-connection 矩阵与输出层**：使用 INT8。
- 官方在模型卡给出的 fp32 对比 KL 指标为 **NF4 版约 0.088（INT4 版约 0.090）**；这是 onw 官方测量的 vendor claim，并非本报告自行测得的 KL。

模型结构上，Qwen4-35B-A3B 是总参数约 35B、每 token 激活约 3B 的 MoE（Gated DeltaNet 30 层 + 门控注意力 10 层，256 个专家中选 8 个 + 共享专家），并带有 4 条残差流的 hyper-connections、n-gram 嵌入表、MTP 层与 QSA 稀疏注意力（2048 token 内 dense，之后取 top 512 blocks）。官方说明 NF4 权重从 Lunar Lake（NPU 4000）起可直接在 NPU 上计算。

参考来源：
- <https://huggingface.co/ryugyosoft/onw>
- <https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw>
- <https://huggingface.co/ryugyosoft/Qwen4-35B-A3B-nf4-onw/blob/main/README_en.md>
- <https://huggingface.co/ryugyosoft/onw/blob/main/TECHNICAL.md>

---

## 3. 实验结构与流程

### 3.1 本机环境（仅保留可公开信息）

- 设备：本地 Linux 笔记本，**Intel Panther Lake NPU**（系统设备标识为 `Intel Corporation Panther Lake NPU`）
- 内存：**30 GiB RAM**
- 内核：**7.0.0-56-generic**（x86_64）
- 模型：`Qwen4-35B-A3B-nf4-onw`，上下文长度 262144
- 推理方式：onw 本地 OpenAI 兼容 API；请求体只包含 `model`、`messages`、`stream: true`，**不传** `temperature`、`top_p`、`top_k`、`max_tokens`、`reasoning_effort` 等生成参数
- 思考预算：本次实际运行时，onw 的 Qwen4 思考档位为 `medium`（本机 onw 构建中映射为 32,768 token 思考预算），并在 system prompt 中加入简洁作答、避免重复探索的指令；这是为了避免笔记本环境上无界思考导致上下文/时间失控
- 其他主机标识、用户名、家目录、已安装软件清单等隐私信息不在本仓库公开

> 说明：本机不是服务器，运行期间发生过服务级中断；runner 会持久化状态、等待 onw 健康恢复后重试。公开结果仅包含每个 run 的**最终成功 attempt**，不含失败尝试与备份。

### 3.2 题目设计：14 组 / 19 run

| 类别 | 题号 | 内容 | run 数 |
|---|---|---|---:|
| 数学物理 | MP1 | 有限群上同调零化（抽象代数严格证明） | 2（pure/tool） |
| 数学物理 | MP2 | Stark 效应 / Schwarzschild ISCO / 2D Ising / Berry 相位 | 2 |
| 数学物理 | MP3 | 长 arXiv 风格摘要精读与批判性分析（合成摘要） | 2 |
| 数学物理 | MP4 | 有理函数积分闭式、高精度数值、渐近展开 | 2 |
| 数学物理 | MP5 | N=10 横场 Ising 链精确对角化 | 2 |
| 科学推理 | S1 | 电化学热力学与 Nernst 方程 | 1 |
| 科学推理 | S2 | 双组传染病下一代矩阵与最优疫苗分配 | 1 |
| 科学推理 | S3 | 随机鼓励设计、工具变量与 LATE | 1 |
| 项目级编程 | C1 | 快照隔离 MVCC 键值存储 | 1 |
| 项目级编程 | C2 | 迷你 SQL 查询引擎 | 1 |
| 项目级编程 | C3 | 确定性 DAG 工作流调度器 | 1 |
| Agent | A1 | 修复 `interval_tools` 多个 bug | 1 |
| Agent | A2 | 损坏日志清洗、去重与汇总 | 1 |
| Agent | A3 | Todo CLI 增加持久化 undo/redo 与原子写入 | 1 |

数学物理每题分别运行两个独立上下文的 setting：

- **`pure`**：纯语言模型回答，不执行代码、不调用外部工具；
- **`tool`**：模型可按需提交 Python 代码块，由 runner 在隔离沙箱中执行，并仅把原始 stdout/stderr/错误、退出码反馈给模型；同一道题内可多轮，但不同 run 之间互不共享上下文。

### 3.3 代码栈组成与作用

仓库 [`../benchmark/`](../benchmark/) 保留完整题目、答案、测试与运行代码：

| 路径 | 作用 |
|---|---|
| `benchmark/problems/` | 14 组题面、评分标准、参考答案、隐藏测试、初始工作区与出题自检记录 |
| `benchmark/harness/build_specs.py` | 从题面提取并净化为自然用户口吻的 prompt，避免向模型暴露 benchmark 元信息；生成 `run_specs.json` |
| `benchmark/harness/run_specs.json` | 实际发送的 19 个 run 的 system/user prompt（含简洁作答约束） |
| `benchmark/harness/daemon.py` | 顺序执行状态机：独立上下文、流式记录、健康检查、watchdog、重试、工具循环、状态/事件落盘 |
| `benchmark/harness/supervisor.py` | daemon 异常退出后的拉起与 `all_done` 停機（不自动重启 onw） |
| `benchmark/harness/safety.py` | Python AST 语法检查 + 静态安全检查（网络、子进程、动态执行、越界路径等） |
| `benchmark/harness/sandbox.py` | 使用 `bwrap` 的只读根/禁网/独立临时目录沙箱执行模型代码，60s 超时 |
| `benchmark/harness/smoke_tests.py` | C1–C3 题面公开冒烟测试，用于多轮原始执行反馈（不是隐藏评分） |
| `benchmark/harness/mock_server.py` | 故障注入 mock（纯文本、工具循环、编程、Agent、危险代码、死循环、断流、HTTP 500），用于上线前 dry run |
| `benchmark/harness/production_config.json` | 运行阈值：等待首字/下一块 30 分钟、单响应上限 2 小时/200k 字符、工具轮次 20/16/30 等 |
| `benchmark/scripts/check_values.py` | 科学题/数学题答案数值断言 |
| `benchmark/scripts/verify_symbolic.py` | SymPy 核对 Stark/ISCO/Ising/Berry/S2 等符号结果 |
| `results/grading/` | 14 份逐题批改底稿（Markdown + JSON）与汇总 |
| `results/runs/` | 19 个 run 的最终成功 attempt 原始产物：messages、原始流式 chunk、content/reasoning、工具调用、沙箱最终文件 |

### 3.4 实验流程

1. **出题与自检**：编写 14 组题、rubric、参考答案与隐藏测试；参考解 hidden tests 全部通过，初始工作区在代码/Agent 题上按预期失败；数学/物理/科学答案经 SymPy/NumPy/SciPy/mpmath 与联网核对。
2. **prompt 净化**：从题面中提取自然用户口吻的任务描述（不包含“benchmark / 评分 / 隐藏测试”等字样），数学物理附加 pure/tool 自然说明。
3. **顺序推理**：每个 run 使用全新上下文，一次只发一个流式请求；记录原始 SSE chunk、reasoning/content、usage 与时间。
4. **工具循环**：数学 `tool`、编程、Agent 运行中，对模型生成的 Python 先做语法检查和安全检查；安全通过后放入 bwrap 沙箱执行，只回传原始执行结果；危险代码立即终止该 run。
5. **笔记本环境鲁棒性**：健康检查 `/health` + `/v1/models`；服务不可用时等待恢复，不硬发请求；看门狗限制超长响应；最终只保留每个 run 的最终成功 attempt。
6. **离线批改**：所有 run 完成后停止测试；14 个批改 subagent（思考强度 `max`，并发）逐题对照 rubric/参考解离线评分；编程/Agent 隐藏测试只在临时副本中运行，避免污染原始结果；产出逐项批改明细。
7. **汇总与公开**：仅整理最终成功的 19 个 attempt，不含失败尝试/备份；生成中英文报告与 NCNH-1.0 许可文件。

### 3.5 评分口径

- 每个 run 满分 100；数学/物理/科学题按题面 rubric 给分（逐项部分分）；
- 编程题与 Agent 题按隐藏测试通过比例给分（全部通过 = 100）；
- 编程/Agent 隐藏测试共有：C1 18、C2 24、C3 46；A1 13、A2 3、A3 11 个测试（含参数化实例计数）；
- 详细评分依据见 [`../results/grading/`](../results/grading/)，汇总表见 [`../results/grading/SUMMARY.md`](../results/grading/SUMMARY.md)。

---

## 4. 结果分析

### 4.1 总览

| 类别 | run 数 | 平均分 |
|---|---:|---:|
| 数学物理（总体） | 10 | **91.45** |
| 数学物理 `pure` | 5 | **83.4** |
| 数学物理 `tool` | 5 | **99.5** |
| 科学推理 | 3 | **100.0** |
| 项目级编程 | 3 | **90.27** |
| Agent | 3 | **100.0** |
| **总分（19 runs）** | **19** | **93.96** |

| run_id | 得分 | run_id | 得分 |
|---|---:|---|---:|
| MP1_pure | 100.0 | MP1_tool | 100.0 |
| MP2_pure | 95.0 | MP2_tool | 99.5 |
| MP3_pure | 100.0 | MP3_tool | 98.0 |
| MP4_pure | 70.0 | MP4_tool | 100.0 |
| MP5_pure | 52.0 | MP5_tool | 100.0 |
| S1 / S2 / S3 | 100.0 / 100.0 / 100.0 | — | — |
| C1 / C2 / C3 | 100.0 / 70.8 / 100.0 | — | — |
| A1 / A2 / A3 | 100.0 / 100.0 / 100.0 | — | — |

### 4.2 数学物理：概念推理强，精确计算纯 LLM 模式明显退化

- **MP1（群上同调证明）**：pure 与 tool 均 100。模型能写出周期性自由分解、限制–转移/投射模分裂证明，并正确计算 `H^{2m}(C_2,Z)=Z/2` 等；抽象代数严格证明能力保持完整。
- **MP2（Stark / Schwarzschild / Ising / Berry）**：pure 95、tool 99.5。四个独立主题的公式、能移、ISCO 参数、临界指数和 Berry 相位均正确；pure 仅在 2D Ising 临界内能处误用临界最近邻关联 `√2/π`（正确为 `1/√2`），得到 `u_c≈-0.9003J`，偏离正确的 `-√2 J≈-1.4142J`；tool 仅有一处自由能奇异项写法的微小扣分。
- **MP3（长摘要批判）**：pure 100、tool 98。两版都正确代入 `m≈184207`、识别 `r_s≤rank`（Theorem 1.2 非阶改进）、找到 `dimension-free` 仍最坏依赖 n 的 `I_n` 例子，并能设计对照实验；tool 因漏写高概率保证措辞与未点明下界超过 `n=10^4` 扣 2 分。
- **MP4（精确积分/高精度/渐近）**：pure 70、tool 100。pure 的闭式分解与 `E_1` 组合正确、四个渐近系数全对，但明确拒绝给出 30 位有效数字，F(1)/F(2) 数值项均失分；tool 用数值/符号工具给出 60 位正确结果且与独立高精度积分一致，满分。
- **MP5（N=10 Ising 精确对角化）**：pure 52、tool 100。pure 的对称性/JW 解释正确、h_z=0 的 gap 公式思路正确，但 h_z=0 的 E0 报 `-3.4079`（应 `-12.38149`），h_z=0.3 的 E0/Δ/M_z 全错；tool 通过稀疏/稠密 ED 全部数值正确到要求精度。

**观察：** 纯 LLM 模式在抽象/概念题上仍很强，但在**高精度数值、有限尺寸精确对角化、长链算符操作**上出现明显错误或拒绝计算；一旦允许使用 NumPy/SciPy/SymPy，两个失分题都恢复满分。工具对 NF4 模型是显著的能力补足，而非可忽略的辅助。

### 4.3 科学推理：全部满分

S1（电化学热力学/Nernst）、S2（双组下一代矩阵/最优疫苗分配）、S3（随机鼓励/IV/LATE）均 100。模型正确完成了多步热力学计算、矩阵特征向量与约束优化（含 80% 效力最优接种）、LATE 类型分解与违逆者构造。说明在给定参数的自包含定量推理上，NF4 版本没有表现出明显退化。

### 4.4 项目级编程：常规/复杂结构实现强，边界语义是主要风险

- **C1（MVCC KV）**：18/18 隐藏测试通过，100。快照隔离、tombstone 冲突、scan、事务生命周期等均正确。
- **C3（DAG 调度）**：46/46 通过，100。优先级、重试、失败跳过、并发上限、校验等均正确。
- **C2（迷你 SQL）**：17/24 通过，70.8。失败集中在：
  1. `IN`/`LIKE` 解析路径未初始化 `neg`，抛 `UnboundLocalError`；
  2. `ORDER BY` 对 NULL 的排序违反“NULL 在 ASC/DESC 都最后”的题设；
  3. 分组查询未应用 `WHERE` 过滤。

**观察：** 模型能完成复杂项目级模块，但在解析器状态初始化、SQL 三值逻辑/NULL 排序、分组过滤顺序等**细节语义**上仍会出现系统性 bug；这与 NF4 量化可能放大“细节遵循/边界一致性”风险的担忧一致，但单题样本不足以把原因唯一归因于量化。

### 4.5 Agent：三项能力满分，A1 仅存在工具协议上的小变通

- **A1（修复区间工具包）**：按修复方案实际正确性计 **100 / 100**。模型在最终文本中给出了完整的 shell heredoc 修复脚本；在临时副本中执行该修复后，可见测试 10/10、隐藏测试 13/13 全部通过。需要备注的是：模型没有按 Agent 协议把修复作为 Python 代码块工具动作提交，而是把 shell 脚本文本放在最终回答里，导致原始 `sandbox/` 中 `intervals.py` 实际未落盘（原始产物直接跑隐藏测试仅 4/13）。这是指令/工具协议遵循上的小变通，不涉及危险代码，也不是修复逻辑错误；因此本报告按修复能力给满分，同时保留这一协议遵循备注。
- **A2（日志清洗）**：3/3 通过，100。`summary.json` 与 `clean_events.jsonl` 均与期望逐字节一致，`data/` 未被修改。
- **A3（Todo CLI undo/redo + 原子写）**：11/11 通过，100。持久化历史、redo 清空、失败命令不消耗历史、旧状态兼容、原子替换等均通过。

**注意（审计 caveat）：** A2/A3 最终 `completed` 产物是在用户授权临时放宽 agent 安全检查白名单（允许 `exec/compile/py_compile/io/importlib/shutil` 及沙箱内路径清理等）后从断点续跑完成的；之后安全门已恢复原版。最终评分只依据最终 `sandbox/` 产物与隐藏测试结果；相关批改底稿保留了该说明。A1 没有出现危险代码；其批改底稿同时保留了“原始 sandbox 未落盘、按提供的修复脚本执行后全通过”的协议备注。

### 4.6 NF4 质量结论

1. **没有出现灾难性崩塌**：数学证明、物理概念、科学定量推理、编程和 Agent 任务均能产生高质量结果；总分 93.96，科学推理满分，编程两项满分，Agent 三项按修复方案实际正确性均满分。
2. **量化相关的敏感点集中在“精确性”和“细节遵循”**：纯 LLM 的高精度数值/ED 题（MP4/MP5）明显失分，C2 出现解析器/NULL/WHERE 细节 bug，MP2 pure 有临界常数错误；工具辅助后数学物理 tool 平均 99.5，说明模型的“方法知识”与“精确执行”之间存在落差，工具能显著弥补。
3. **Agent 能力完整，但存在工具协议遵循上的变通**：A1 给出的修复逻辑正确、执行后隐藏测试全通过，但模型用 shell heredoc 文本代替 Python 工具动作，原始 sandbox 未自动落盘；A2/A3 在最终沙箱中全部通过隐藏测试。任务级修复能力完整，但严格执行工具协议仍是值得关注的可靠性细节。
4. **与 onw 官方 KL 0.088 的关系**：官方 KL 是相对 fp32 的分布级指标，本实验是行为级、任务级评测；两者不能直接换算，但本报告观察到的“整体能力保留、精确计算敏感”与官方“Qwen4 对量化敏感、因此采用混合 NF4/INT4/INT8 方案”的叙述方向一致。

### 4.7 局限性与说明

- 样本规模有限：14 组题、19 个 run、单一模型实例；没有同机未量化/FP16 基线对照，也没有多随机种子重复。
- 评分含人工/AI 批改成分（数学/科学按 rubric 给部分分）；编程/Agent 隐藏测试为客观通过率，但测试集本身有限。
- 实际运行使用 onw `think=medium`（本机映射 32,768 token 预算）与简洁作答 system prompt；温度和采样参数未在 API 中指定，全部使用服务端默认/配置。
- 笔记本环境曾发生服务级中断；A2/A3 经用户授权临时白名单续跑完成；公开结果只包含最终成功 attempt，不包含失败尝试、部分输出或备份。
- 为保证隐私，仅公开 NPU 型号、RAM、内核；不公开用户名、家目录、主机唯一标识、已安装软件清单等。

---

## 5. 许可证（License）

本项目采用 **NCNH-1.0（No Claude, No Huawei Reciprocal License 1.0）**。

- 完整许可正文见 [`../LICENSE`](../LICENSE)（原样保存自 <https://github.com/cangyeone/ncnh> 的 v1.0 `LICENSE`）。
- 关键点：禁止 Anthropic、华为及其关联方使用；禁止交给 Claude、Claude Code、华为盘古等受限 AI 系统处理；禁止任何人在华为设备上运行受许可作品（包括个人/非商业用途与通过虚拟机/容器/云由华为设备执行）；符合条件的使用者可运行、复制、修改、传播、分发；分发修改版须整体沿用 NCNH-1.0，分发二进制须按第 6 条提供对应源码。
- NCNH-1.0 是 **source-available 自定义许可证**，不是 OSI 认可的开源许可证，也不是 GPL；请勿用 GPL 标识或将 NCNH 与 GPL 并列供任选。
- 第三方资料（onw 模型卡/README 引用、Qwen4 论文/模型卡等）仍受各自原许可约束；本仓库仅作引用与评测记录。

---

## 6. 数据与复现

- 题目/答案/隐藏测试：[`../benchmark/problems/`](../benchmark/problems/)
- 运行代码/配置：[`../benchmark/harness/`](../benchmark/harness/)
- 最终成功运行结果：[`../results/runs/`](../results/runs/)
- 批改明细（逐题 Markdown + JSON）：[`../results/grading/`](../results/grading/)
- 批改汇总表：[`../results/grading/SUMMARY.md`](../results/grading/SUMMARY.md)

公开结果目录仅保留 19 个 run 各自最终成功 attempt；中途失败、被中止的运行、备份与审计用 blocked 副本不包含在提交内容中。
