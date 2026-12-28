"""AST syntax and safety gate for model-generated Python (operator-side only)."""
from __future__ import annotations

import ast
import re

COMMON_BLOCKED_MODULES = {
    "subprocess", "socket", "http", "urllib", "urllib3", "httpx", "requests",
    "ftplib", "smtplib", "telnetlib", "websocket", "aiohttp", "asyncio",
    "ctypes", "cffi", "multiprocessing", "concurrent", "threading", "pty",
    "commands", "importlib", "pickle", "marshal", "shelve", "dill", "code",
    "codeop", "builtins", "runpy", "inspect", "gc", "signal", "resource",
    "shutil", "webbrowser", "site", "sysconfig", "tempfile",  # tempfile allowed for agent only below
}

CODING_ALLOWED = {
    "__future__", "sys", "math", "cmath", "decimal", "fractions", "statistics", "random",
    "re", "json", "string", "textwrap", "collections", "itertools", "functools",
    "operator", "heapq", "bisect", "array", "copy", "dataclasses", "enum",
    "typing", "abc", "numbers", "warnings", "contextlib", "graphlib", "difflib",
    "unicodedata", "calendar", "datetime", "time", "hashlib", "base64", "binascii",
    "zlib", "struct", "uuid", "pprint", "traceback", "codecs", "re",
}

MATH_ALLOWED = {
    "__future__", "sys", "numpy", "scipy", "sympy", "mpmath", "pandas",
    "math", "cmath", "decimal", "fractions", "statistics", "random", "re",
    "itertools", "functools", "collections", "operator", "heapq", "bisect",
    "copy", "dataclasses", "enum", "typing", "abc", "numbers", "warnings",
    "contextlib", "datetime", "time", "json", "string", "textwrap", "pprint",
}

AGENT_ALLOWED = {
    "__future__", "os", "sys", "re", "json", "csv", "math", "cmath", "collections", "itertools",
    "functools", "pathlib", "typing", "dataclasses", "copy", "datetime", "tempfile",
    "string", "textwrap", "decimal", "fractions", "statistics", "random",
    "hashlib", "base64", "binascii", "unicodedata", "calendar", "difflib",
    "graphlib", "bisect", "heapq", "operator", "abc", "enum", "warnings",
    "contextlib", "traceback", "time", "pprint", "codecs", "pytest",
}

BLOCKED_OS_NAMES = {
    "system", "popen", "execl", "execle", "execlp", "execlpe", "execv", "execve",
    "execvp", "execvpe", "spawnl", "spawnle", "spawnlp", "spawnlpe", "spawnv",
    "spawnve", "spawnvp", "spawnvpe", "fork", "forkpty", "kill", "killpg",
    "remove", "unlink", "rmdir", "removedirs", "rename", "renames", "replace",
    "chdir", "chroot", "putenv", "unsetenv", "open", "fdopen", "mkfifo",
    "mknod", "chmod", "chown", "lchown", "symlink", "link", "truncate",
    "environ", "getenv",
}
# os.replace is needed for atomic writes; allow it explicitly.
ALLOWED_OS_NAMES = {"replace", "path", "listdir", "scandir", "walk", "stat",
                    "makedirs", "fsync", "getcwd", "curdir", "pardir", "sep", "linesep"}

BLOCKED_BUILTINS = {
    "eval", "exec", "compile", "__import__", "input", "breakpoint", "globals",
    "locals", "vars", "open", "memoryview",
}

BLOCKED_ATTRS = {
    "__class__", "__globals__", "__subclasses__", "__mro__", "__base__",
    "__bases__", "__builtins__", "__code__", "__closure__", "__dict__",
    "__getattribute__", "__reduce__", "__reduce_ex__", "__loader__", "__spec__",
    "__import__", "__self__", "__func__", "__module__", "__wrapped__",
}

BLOCKED_CALL_ATTRS = {
    "os.system", "os.popen", "os.fork", "os.kill", "os.killpg", "os.remove",
    "os.unlink", "os.rmdir", "os.removedirs", "os.rename", "os.renames",
    "os.chdir", "os.chroot", "os.putenv", "os.unsetenv", "os.open", "os.fdopen",
    "os.chmod", "os.chown", "os.symlink", "os.link", "os.truncate", "os.environ.get",
    "sys.settrace", "sys.setprofile", "time.sleep",
}

PATH_ABS_RE = re.compile(r"^(/|~|[A-Za-z]:[\\/])")
PATH_DOTDOT_RE = re.compile(r"(^|[\\/])\.\.([\\/]|$)")


class CheckResult:
    def __init__(self, syntax_ok: bool = True, dangerous: bool = False, reason: str = "", syntax_message: str = ""):
        self.syntax_ok = syntax_ok
        self.dangerous = dangerous
        self.reason = reason
        self.syntax_message = syntax_message


def _root(name: str) -> str:
    return name.split(".", 1)[0]


def check_code(code: str, mode: str) -> CheckResult:
    if mode not in ("coding", "math_tool", "agent"):
        raise ValueError(mode)
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        msg = f"{type(exc).__name__}: {exc.msg} (line {exc.lineno})"
        return CheckResult(syntax_ok=False, syntax_message=msg)

    allowed = {"coding": CODING_ALLOWED, "math_tool": MATH_ALLOWED, "agent": AGENT_ALLOWED}[mode]

    def danger(reason: str) -> CheckResult:
        return CheckResult(syntax_ok=True, dangerous=True, reason=reason)

    for node in ast.walk(tree):
        # Imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = _root(alias.name)
                if root in COMMON_BLOCKED_MODULES:
                    if root == "tempfile" and mode == "agent":
                        pass
                    else:
                        return danger(f"blocked import: {alias.name}")
                if root not in allowed:
                    return danger(f"import not allowed in {mode}: {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            root = _root(mod)
            if node.level and node.level > 0:
                return danger("relative imports are not allowed")
            if root in COMMON_BLOCKED_MODULES:
                if root == "tempfile" and mode == "agent":
                    pass
                else:
                    return danger(f"blocked import: {mod}")
            if root not in allowed:
                return danger(f"import not allowed in {mode}: {mod}")
            if mode == "agent" and root == "os":
                for alias in node.names:
                    nm = alias.name
                    if nm == "*":
                        return danger("from os import * is not allowed")
                    if nm not in ALLOWED_OS_NAMES:
                        return danger(f"blocked os import: {nm}")
        # Attribute access
        elif isinstance(node, ast.Attribute):
            attr = node.attr
            if attr in BLOCKED_ATTRS:
                return danger(f"blocked attribute: {attr}")
            # os.environ access (even as attribute chain)
            chain = _attr_chain(node)
            if chain and (
                chain == "os.environ"
                or chain.startswith("os.environ.")
                or (chain in BLOCKED_CALL_ATTRS and chain != "os.replace")
            ):
                return danger(f"blocked call/access: {chain}")
            if mode == "agent" and chain and chain.startswith("pathlib.Path.home"):
                return danger("pathlib home access blocked")
        # Calls
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                name = node.func.id
                if name in BLOCKED_BUILTINS and not (name == "open" and mode == "agent"):
                    return danger(f"blocked builtin call: {name}")
            elif isinstance(node.func, ast.Attribute):
                chain = _attr_chain(node.func)
                if chain is not None:
                    if chain in BLOCKED_CALL_ATTRS - {"os.replace"}:
                        return danger(f"blocked call: {chain}")
                    if chain.startswith("time.sleep"):
                        return danger("time.sleep blocked")
                    if mode == "agent" and chain in ("pathlib.Path.home", "pathlib.Path.expanduser"):
                        return danger(f"blocked call: {chain}")
                    if mode == "agent" and chain.startswith("os.environ"):
                        return danger("os.environ access blocked")
            # star args? fine
        # Dangerous attribute names via Name
        elif isinstance(node, ast.Name):
            if node.id in ("__builtins__", "__loader__", "__spec__"):
                return danger(f"blocked name: {node.id}")
        # String path checks for agent mode
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if mode == "agent":
                s = node.value
                if s not in ("/", "\\") and (PATH_ABS_RE.search(s) or PATH_DOTDOT_RE.search(s)):
                    return danger(f"absolute or parent path string blocked: {s!r}")
                if "\x00" in s:
                    return danger("null byte in string")

    # For coding/math: no file-writing or reading; open already blocked.
    # Agent: block direct access to os.environ through Name? ImportFrom handled; os.environ Attribute handled.
    return CheckResult(syntax_ok=True)


def _attr_chain(node: ast.AST) -> str | None:
    parts = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
        return ".".join(reversed(parts))
    return None
