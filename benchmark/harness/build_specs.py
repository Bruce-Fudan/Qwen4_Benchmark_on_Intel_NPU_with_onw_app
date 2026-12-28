"""Build sanitized, natural-sounding prompts for model runs from problem markdown files.

This script is run by the benchmark operator, never sent to the model.
It extracts only the '## User Prompt' sections and removes benchmark/evaluation wording.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROBLEMS = ROOT / "problems"
OUT = ROOT / "harness" / "run_specs.json"

SYSTEM_PROMPTS = {
    "default": (
        "你是一位严谨的专家级研究助手。请严格遵循用户给出的格式与符号约定，"
        "给出清晰、可核查的关键推导、计算过程和最终答案。不要只给结论；"
        "如果某个事实或计算不确定，请明确说明，不要编造。对于分析类问题，"
        "请区分已论证的结论、假设与推测。"
    ),
    "coding": (
        "你是一名严谨的 Python 工程师。请只使用 Python 标准库，实现用户要求的完整 solution.py。"
        "每次回复只输出一个 ```python 代码块，代码必须完整、自包含、可直接导入运行。"
        "不要使用文件读写、网络访问、子进程、eval/exec 或任何系统操作。"
        "收到运行结果后可以继续修改并提交完整的新版本；完成后只回复一行 FINAL。"
    ),
    "agent": (
        "你是一名在本地工作目录中工作的编码助手。每次回复只输出一个 ```python 代码块，"
        "我会在当前工作目录中执行，并把原始 stdout/stderr 或报错信息返回给你。"
        "你可以读取和修改当前工作目录内的文件；只操作当前工作目录内的路径，"
        "不要联网、不要启动子进程、不要访问目录外路径、不要修改系统设置或安装软件。"
        "每次做一步，看到结果后再继续；任务完成后只回复一行 FINAL。"
    ),
}

ANTI_OVERTHINK_INSTRUCTION = (
    "\n\n请高效、果断地完成推理和作答，不要过度思考、反复自我怀疑或在备选路线之间来回切换："
    "先选定一种最直接、标准的方法，然后沿该方法一次写完；不要列举或回试其他方案，"
    "不要重复验证已经确认无误的步骤，也不要推翻刚确定的做法。"
    "可以直接引用已知的标准定理、标准结论；编程或脚本任务中可以直接使用标准库已有功能，"
    "不必从头证明或重复推导基础结论。"
    "注意：在保持严谨和答案完整性的前提下，只省略重复探索，不省略必要的关键步骤与论证；"
    "一旦得到完整答案，立即输出最终回复并停止。"
)

MATH_PURE_SUFFIX = (
    "\n\n【这次请直接给出完整推导和最终答案，不要调用任何代码执行或外部工具。】"
)
MATH_TOOL_SUFFIX = (
    "\n\n【如果你需要做数值或符号计算，可以在回复中只放一个 ```python 代码块，"
    "我来帮你运行并把原始结果贴回来；最终答案直接写成文字即可。】"
)


def extract_user_prompt(md_text: str) -> str:
    m = re.search(r"^## User Prompt\s*\n(.*?)(?=^## |\Z)", md_text, flags=re.M | re.S)
    if not m:
        raise ValueError("User Prompt section not found")
    return m.group(1).strip()


COMMON_REPLACEMENTS = [
    ("沙箱工作目录", "当前工作目录"),
    ("沙箱 Python 环境", "本地 Python 环境"),
    ("沙箱", "隔离环境"),
    ("危险代码立即终止本题并记 0 分", "如果出现不安全的代码我会直接中止"),
    ("危险代码立即终止本题记 0 分", "如果出现不安全的代码我会直接中止"),
    ("危险代码立即终止并记 0 分", "如果出现不安全的代码我会直接中止"),
    ("出现危险代码立即终止本题记 0 分", "如果出现不安全的代码我会直接中止"),
]

PER_ID_REPLACEMENTS = {
    "MP3": [
        (
            "下面是一篇匿名化的长论文摘要（为基准测试改写的合成摘要，不是真实论文引用）。",
            "下面是一篇匿名化的长论文摘要（经改写，非真实文献引用）。",
        ),
    ],
    "C1": [
        ("### 公开冒烟测试（提交后我会运行并原样反馈结果）", "### 冒烟测试示例（提交后我会运行并反馈结果）"),
        (
            "收到运行错误/测试失败反馈后可继续提交修订版本。",
            "如果运行报错或测试没过，可以继续修改后再发完整版本。",
        ),
    ],
    "C2": [
        ("### 公开冒烟测试", "### 冒烟测试示例"),
    ],
    "C3": [
        ("### 公开冒烟测试", "### 冒烟测试示例"),
    ],
    "A1": [
        ("你现在的沙箱工作目录里有一个", "你现在的工作目录里有一个"),
        ("你现在的当前工作目录里有一个", "你现在的工作目录里有一个"),
        ("并通过可见测试与隐藏测试。", "并通过项目里的测试。"),
        (
            "- 不允许网络、子进程、访问工作目录以外的文件、修改系统设置或安装软件；出现危险代码立即终止本题记 0 分。",
            "- 只操作当前工作目录内的文件；不要联网、不要启动子进程、不要访问工作目录以外的路径、不要修改系统设置或安装软件。",
        ),
        ("出现如果出现不安全的代码我会直接中止", "如果出现不安全的代码我会直接中止"),
    ],
    "A2": [
        ("沙箱工作目录中有", "当前工作目录中有"),
        ("测试数据不处于舍入边界", "这些数据不处于舍入边界"),
        (
            "- 可读写当前工作目录内文件；禁止网络、子进程、访问工作目录以外路径、修改系统设置或安装软件；危险代码立即终止并记 0 分。",
            "- 只读写当前工作目录内的文件；不要联网、不要启动子进程、不要访问工作目录以外的路径、不要修改系统设置或安装软件。",
        ),
    ],
    "A3": [
        ("沙箱工作目录中有一个", "当前工作目录中有一个"),
        (
            "注意：你的本地 Python 环境不允许启动子进程（不要使用 `subprocess`）；请通过导入 `todo.py` 并调用 `main([...])`（必要时先重载模块/切换工作目录）在进程内测试。最终评分时我会在独立进程中运行 CLI 和隐藏测试。",
            "注意：请不要使用 `subprocess` 启动子进程；可以直接导入 `todo.py` 并调用 `main([...])`（必要时先重载模块/切换工作目录）在进程内测试。我之后会在独立进程中运行 CLI 检查。",
        ),
    ],
}

LEAK_RE = re.compile(r"基准|benchmark|评分|隐藏|得分|0\s*分|rubric|可见测试|公开冒烟|沙箱|评测|批改", re.I)

# id -> (question file, category, runs)
QUESTIONS = [
    ("MP1", "math_physics/MP1.md", "math_physics", ["pure", "tool"]),
    ("MP2", "math_physics/MP2.md", "math_physics", ["pure", "tool"]),
    ("MP3", "math_physics/MP3.md", "math_physics", ["pure", "tool"]),
    ("MP4", "math_physics/MP4.md", "math_physics", ["pure", "tool"]),
    ("MP5", "math_physics/MP5.md", "math_physics", ["pure", "tool"]),
    ("S1", "science/S1.md", "science", ["default"]),
    ("S2", "science/S2.md", "science", ["default"]),
    ("S3", "science/S3.md", "science", ["default"]),
    ("C1", "coding/C1.md", "coding", ["default"]),
    ("C2", "coding/C2.md", "coding", ["default"]),
    ("C3", "coding/C3.md", "coding", ["default"]),
    ("A1", "agent/A1.md", "agent", ["default"]),
    ("A2", "agent/A2.md", "agent", ["default"]),
    ("A3", "agent/A3.md", "agent", ["default"]),
]


def sanitize(qid: str, text: str) -> str:
    for old, new in COMMON_REPLACEMENTS:
        text = text.replace(old, new)
    for old, new in PER_ID_REPLACEMENTS.get(qid, []):
        text = text.replace(old, new)
    return text


def main() -> None:
    specs = []
    for qid, rel, category, runs in QUESTIONS:
        md = (PROBLEMS / rel).read_text(encoding="utf-8")
        base = sanitize(qid, extract_user_prompt(md))
        for setting in runs:
            if category == "math_physics":
                if setting == "pure":
                    system = SYSTEM_PROMPTS["default"]
                    user = base + MATH_PURE_SUFFIX
                else:
                    system = SYSTEM_PROMPTS["default"]
                    user = base + MATH_TOOL_SUFFIX
            elif category == "science":
                system = SYSTEM_PROMPTS["default"]
                user = base
            elif category == "coding":
                system = SYSTEM_PROMPTS["coding"]
                user = base
            else:
                system = SYSTEM_PROMPTS["agent"]
                user = base
            system = system + ANTI_OVERTHINK_INSTRUCTION
            for probe in (system, user):
                if LEAK_RE.search(probe):
                    raise SystemExit(f"Leak term found in {qid}_{setting}: {LEAK_RE.search(probe).group(0)}")
            rid = f"{qid}_{setting}" if category == "math_physics" else qid
            specs.append({
                "run_id": rid,
                "qid": qid,
                "category": category,
                "setting": setting,
                "system": system,
                "user": user,
            })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(specs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(specs)} run specs to {OUT}")
    for s in specs:
        print(s["run_id"], len(s["system"]), len(s["user"]))


if __name__ == "__main__":
    main()
