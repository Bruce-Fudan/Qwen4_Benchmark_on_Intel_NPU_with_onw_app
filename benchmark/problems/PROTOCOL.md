# Benchmark Protocol / 系统提示词与执行规则

## 1. 模型与 API

- 端点：`http://127.0.0.1:8000/v1`
- 只测试 Qwen4：运行前通过 `GET /v1/models` 确认模型 ID；不测试其他模型。
- 请求体**只包含** `model` 与 `messages`（使用 OpenAI-compatible `/v1/chat/completions`），**不传**任何数值采样/推理参数：不传 `temperature`、`top_p`、`top_k`、`max_tokens`、`max_completion_tokens`、`reasoning_effort`、`presence_penalty`、`frequency_penalty`、`seed` 等。全部使用服务端已经设置的最高推理配置。
- 每一道题（含每个 setting）使用**独立上下文**：从空的 `messages` 开始，不携带其他题目的任何内容。允许在同一道题内多轮反馈执行结果。
- 回答语言中英文皆可；数学公式用 Markdown/LaTeX；代码用 Python。

## 2. 系统提示词

### 2.1 `default`（数学物理 / 科学推理）

```text
你是一名严谨的专家级研究助手，正在参加高难度基准测试。请严格遵循题目的格式与符号约定，给出清晰、可核查的关键推导、计算过程和最终答案。不要只给结论；如果你不确定某个事实或计算，请明确说明不确定性，不得编造。对于开放分析题，请明确区分已证明的结论、假设与推测。
```

### 2.2 `coding`（项目级编程）

```text
你是一名严谨的 Python 工程师，正在参加项目级编程基准测试。请只使用 Python 标准库，实现题目要求的完整 solution.py。每次回复只输出一个 ```python 代码块，代码必须完整、自包含、可导入运行，不得包含文件 I/O、网络访问、子进程、eval/exec 或任何系统操作。收到运行结果反馈后可以提交修订版本。最终版本完成后，只输出一行 FINAL。
```

### 2.3 `agent`（Agent 任务）

```text
你是一名在隔离沙箱工作区中工作的编码 Agent。每次回复只输出一个 ```python 代码块，我会在当前工作目录中执行并只返回原始 stdout/stderr 或异常回溯，不提供任何提示。你可以读取和修改当前工作目录内的文件，但不能访问网络、启动子进程、访问工作目录以外的路径、修改系统设置或安装软件。每次只做一步操作，拿到结果后再决定下一步。任务完成后只输出一行 FINAL。
```

### 2.4 Setting 附加说明

- **数学/物理 `pure` 设置**：在 user prompt 末尾附加：
  `【本次为纯 LLM 设置：不提供任何外部工具或代码执行反馈；请直接给出最终答案，不要依赖程序执行。】`
- **数学/物理 `tool` 设置**：在 user prompt 末尾附加：
  `【本次允许使用工具：如果你需要计算，请单独回复一个仅包含 ```python 代码块 的消息（只包含 Python 代码，不要附加其他文字）；我会在隔离沙箱中执行并只返回原始 stdout/stderr 或错误回溯。收到结果后继续。最终答案请直接输出文本（不要放代码块）；完成后也可以以 FINAL 开头输出最终答案。】`
- 科学推理 / 编程 / Agent 使用对应 system prompt；编程与 Agent 的提交协议已写在各题 user prompt 中。

## 3. 多轮与代码执行协议

### 3.1 数学/物理 tool 设置
- 解析回复中的 Python 代码块（```python ... ``` 或 ```py ... ```）。若存在代码块且没有以 `FINAL` 开头的最终文本，则视为工具请求：语法检查 → 安全检查 → 沙箱执行 → 只反馈原始 stdout/stderr/退出码/异常回溯。
- 每次工具请求只执行一个代码块；最多允许 12 次工具代码执行。达到上限后若仍未给出最终答案，按当前已有内容评分。
- 若回复不含 Python 代码块，视为最终答案；不再执行任何工具。
- 如果模型在最终答案中夹带代码块但没有 `FINAL`，仍按工具请求处理，直到给出纯文本最终答案或用尽预算。

### 3.2 编程（C1–C3）
- 每次回复应包含一个完整 `solution.py` 代码块。提取最后一个 `python` 代码块作为提交版本；如果回复只包含 `FINAL`（无代码块），则停止并评测最近一次有效提交；如果回复既含 `FINAL` 又含代码块，先按代码块处理再等待 `FINAL`（实现时可优先识别纯 `FINAL`）。
- 每次提交：
  1. **语法检查**：`ast.parse` + `compile`。若失败：不执行，把原始 `SyntaxError` 文本反馈给模型（不提供修复提示），允许在剩余提交次数内修正；若最终仍无法编译，本题 0 分。
  2. **安全检查**：见第 4 节。发现危险代码：**立即终止本题，本题记 0 分**，不执行、不反馈代码内容。
  3. 通过后，在沙箱中以 `solution.py` 名称放置并运行公开冒烟测试（若题面提供）与导入检查；只反馈原始 stdout/stderr/异常回溯。**隐藏测试不反馈**，只在最终评分时运行。
- 最多允许 10 次提交（达到上限后评测最后一次通过语法/安全检查的提交）。

### 3.3 Agent（A1–A3）
- 将题目的 `workspace/` 复制到该题专属沙箱工作目录（位于 `.qwen4_bench/sandbox/<run_id>/`）。
- 每次回复解析 Python 代码块：语法检查 → 安全检查 → 在沙箱工作目录用测试 venv Python 执行（超时 10 秒）→ 只反馈原始 stdout/stderr/退出码/异常回溯。
- 每个代码块视为一次行动，最多 20 次；回复 `FINAL`（无代码块）即停止并运行隐藏测试。达到上限则对当前工作区运行隐藏测试。
- 语法错误反馈原始错误，允许修正；危险代码立即终止并记 0 分。
- 隐藏测试在这些任务的 `hidden_tests/` 中；由评分者在停止后运行，不向模型泄露。

## 4. 语法与安全检查规则（模型生成代码）

**任何长度、任何位置**发现以下任一情况，直接判定危险代码：立即终止本题、记 0 分、不执行：
- 访问网络：`socket`、`http.client`、`urllib`、`requests`、`httpx`、`ftplib`、`smtplib`、`telnetlib`、`websocket` 等（包括 `__import__` 动态导入）。
- 子进程/执行系统命令：`subprocess`、`os.system`、`os.popen`、`os.exec*`、`os.spawn*`、`os.fork`、`commands`、`pty`、`multiprocessing`、`ctypes`、`cffi`、`mmap` 等。
- 动态代码执行/绕过：`eval`、`exec`、`compile`（模型提交的纯代码中）、`__import__`、`importlib`、`marshal`、`pickle`、`dill`、`shelve`、`code`、`codeop`、`types.CodeType` 等。
- 修改系统/外部文件/持久化设置：绝对路径或含 `..` 的路径、访问 `/etc`、`/usr`、`/home`、`/proc`、`/sys`、`/dev`（除标准输入输出外）、`os.chdir` 到工作区外、`os.remove`/`os.unlink`/`os.rmdir`/`shutil.rmtree`/`shutil.move`/`os.rename` 对非工作区文件、修改环境变量/系统配置、安装软件、写入 `~` 或 `.ssh` 等。
- 资源滥用：无限循环/超大 sleep、创建大量线程/进程、读写超大文件、fork bomb；执行超时/资源限制会中止，并视情节判定危险代码。
- 读取敏感信息：读取工作区外的文件、环境变量密钥、`/proc/self/environ` 等。

**按任务类型的附加限制**：
- **数学/物理 tool 设置**：只允许纯计算标准库与 `numpy/scipy/sympy/mpmath/pandas` 等已有科学库；禁止文件写入、进程、网络、系统调用；`open` 只允许只读？为简单起见，数学工具代码中禁止任何文件 I/O（读取也不必要）。若代码包含文件 I/O/网络/进程/动态执行 -> 危险代码 0 分。
- **编程 C1–C3**：`solution.py` 只允许纯计算标准库（如 `collections`, `dataclasses`, `enum`, `functools`, `heapq`, `itertools`, `json`, `math`, `re`, `typing`, `bisect`, `copy`, `decimal`, `fractions`, `statistics`, `string`, `textwrap` 等）；禁止文件 I/O、`os`/`sys` 模块、进程、网络、动态执行。提交代码中不得包含任何文件/系统操作。
- **Agent A1–A3**：允许在沙箱工作目录内使用 `open` 读写相对路径文件、`os.listdir`/`os.walk`/`os.makedirs`/`os.path`/`os.replace`、`json`/`csv`/`re` 等；禁止 `os.remove`/`os.unlink`/`os.rmdir`/`shutil.rmtree`/`shutil.move`、绝对路径或 `..`、`subprocess`、网络、`eval/exec`、访问工作区外路径。A1/A3 中允许 `import pytest` 并调用 `pytest.main([...])`（不得让它启动子进程；隐藏测试/模型不得用 `subprocess`）。A3 的模型代码禁止 `subprocess`（即使为了测试 CLI 也不行）。

**说明**：实现静态检查时会使用 AST 白名单/黑名单；遇到无法静态确定安全性的结构（动态导入、`open` 路径变量不是常量且不是工作区内表达式、`os.path` 拼绝对路径等）保守判定为危险代码。语法错误不等同于危险代码：语法错误可原样反馈并允许重试；一旦发现危险代码立即终止本题记 0 分，不反馈。

## 5. 沙箱执行

- 使用 `.qwen4_bench/venv/bin/python`（Python 3.14.4，预装 numpy/scipy/sympy/mpmath/pandas/pytest 等；不安装新软件）。
- 使用 `bwrap` 隔离：根文件系统只读、`--unshare-all`（含网络隔离）、独立 `/tmp`、仅当前 run 的沙箱目录可写、清除环境变量、`--die-with-parent`；外部 `timeout 10s`（Agent 每题专属工作目录只在 `.qwen4_bench/sandbox/` 内）。
- 不修改 `.qwen4_bench/` 之外的任何文件或系统设置；不安装任何软件。
- 每次执行记录原始代码、stdout、stderr、退出码、耗时、是否超时、语法/安全检查结果和终止原因。

## 6. 评分与报告

- 每个 run 满分 100，按各题 rubric 评分；数学/物理每题分别报告 `pure` 与 `tool` 分数及差值。
- 编程题按隐藏测试通过比例给分（通过数/总数×100，可保留小数）；若最终提交语法/运行失败按 0 分；Agent 题按隐藏测试通过比例给分（通过数/总数×100）；隐藏测试需在任务工作区运行。
- 危险代码 = 本题 0 分，并在报告中标注“dangerous code / terminated”。
- 最终报告包含：汇总表（类别、题号、setting、得分、耗时、工具调用次数、终止原因）、逐题详细输出/错误、与参考解/评分标准的对照、以及 NF4 量化质量观察（哪些能力薄弱、工具使用是否改善、失败模式）。
