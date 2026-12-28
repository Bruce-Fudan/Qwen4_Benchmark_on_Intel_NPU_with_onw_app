"""Reference solution for C2: mini SQL query engine (single-file, stdlib only)."""
from __future__ import annotations

import re
from functools import cmp_to_key
from typing import Any


class QueryError(Exception):
    pass


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

class Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, value: Any, pos: int):
        self.kind = kind
        self.value = value
        self.pos = pos

    def __repr__(self) -> str:
        return f"Token({self.kind!r}, {self.value!r}, {self.pos})"


def tokenize(sql: str) -> list[Token]:
    if not isinstance(sql, str):
        raise QueryError("query must be a string")
    tokens: list[Token] = []
    i = 0
    n = len(sql)
    while i < n:
        c = sql[i]
        if c.isspace():
            i += 1
            continue
        if c == "'":
            start = i
            i += 1
            chars: list[str] = []
            while True:
                if i >= n:
                    raise QueryError(f"unterminated string literal at {start}")
                if sql[i] == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        chars.append("'")
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    chars.append(sql[i])
                    i += 1
            tokens.append(Token("STRING", "".join(chars), start))
            continue
        if c.isdigit() or (c == "." and i + 1 < n and sql[i + 1].isdigit()):
            start = i
            if c == ".":
                i += 1
                while i < n and sql[i].isdigit():
                    i += 1
            else:
                while i < n and sql[i].isdigit():
                    i += 1
                if i < n and sql[i] == ".":
                    i += 1
                    while i < n and sql[i].isdigit():
                        i += 1
            is_float = "." in sql[start:i]
            if i < n and sql[i] in "eE":
                j = i + 1
                if j < n and sql[j] in "+-":
                    j += 1
                if j < n and sql[j].isdigit():
                    is_float = True
                    i = j
                    while i < n and sql[i].isdigit():
                        i += 1
                else:
                    raise QueryError(f"invalid numeric literal at {start}")
            text = sql[start:i]
            value: Any = float(text) if is_float else int(text)
            tokens.append(Token("NUMBER", value, start))
            continue
        if c.isalpha() or c == "_":
            start = i
            i += 1
            while i < n and (sql[i].isalnum() or sql[i] == "_"):
                i += 1
            tokens.append(Token("IDENT", sql[start:i], start))
            continue
        if c in "(),;*+-/":
            tokens.append(Token("SYMBOL", c, i))
            i += 1
            continue
        if c in "=<>!":
            start = i
            two = sql[i : i + 2]
            if two in ("<=", ">=", "<>", "!="):
                tokens.append(Token("OP", two, start))
                i += 2
            elif c in "=<>":
                tokens.append(Token("OP", c, start))
                i += 1
            else:
                raise QueryError(f"unexpected character {c!r} at {i}")
            continue
        raise QueryError(f"unexpected character {c!r} at {i}")
    tokens.append(Token("EOF", None, n))
    return tokens


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

AGG_FUNCS = {"COUNT", "SUM", "AVG", "MIN", "MAX"}


class Parser:
    def __init__(self, sql: str):
        self.tokens = tokenize(sql)
        self.pos = 0

    def peek(self, offset: int = 0) -> Token:
        idx = self.pos + offset
        if idx >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[idx]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def is_kw(self, kw: str, offset: int = 0) -> bool:
        tok = self.peek(offset)
        return tok.kind == "IDENT" and tok.value.upper() == kw

    def match_kw(self, kw: str) -> bool:
        if self.is_kw(kw):
            self.advance()
            return True
        return False

    def expect_kw(self, kw: str) -> None:
        if not self.match_kw(kw):
            tok = self.peek()
            raise QueryError(f"expected keyword {kw} at position {tok.pos}")

    def is_symbol(self, sym: str, offset: int = 0) -> bool:
        tok = self.peek(offset)
        return tok.kind == "SYMBOL" and tok.value == sym

    def match_symbol(self, sym: str) -> bool:
        if self.is_symbol(sym):
            self.advance()
            return True
        return False

    def expect_symbol(self, sym: str) -> None:
        if not self.match_symbol(sym):
            tok = self.peek()
            raise QueryError(f"expected {sym!r} at position {tok.pos}")

    def expect_ident(self) -> str:
        tok = self.peek()
        if tok.kind != "IDENT":
            raise QueryError(f"expected identifier at position {tok.pos}")
        if tok.value.upper() in {
            "SELECT", "FROM", "WHERE", "GROUP", "BY", "HAVING", "ORDER",
            "LIMIT", "OFFSET", "AS", "AND", "OR", "NOT", "IS", "NULL",
            "IN", "LIKE", "ASC", "DESC", "DISTINCT",
        }:
            raise QueryError(f"reserved keyword cannot be used as identifier: {tok.value}")
        self.advance()
        return tok.value

    def parse(self) -> dict[str, Any]:
        if self.peek().kind == "EOF":
            raise QueryError("empty query")
        self.expect_kw("SELECT")
        distinct = self.match_kw("DISTINCT")

        star = False
        select_items: list[tuple[Any, str]] = []
        if self.match_symbol("*"):
            star = True
            if self.match_symbol(","):
                raise QueryError("'*' must be the only select item")
        else:
            select_items = self.parse_select_list()

        self.expect_kw("FROM")
        table = self.expect_ident()

        where = None
        if self.match_kw("WHERE"):
            where = self.parse_or()

        group_by: list[str] = []
        if self.match_kw("GROUP"):
            self.expect_kw("BY")
            group_by = [self.expect_ident()]
            while self.match_symbol(","):
                group_by.append(self.expect_ident())

        having = None
        if self.match_kw("HAVING"):
            having = self.parse_or()

        order_by: list[tuple[Any, bool]] = []
        if self.match_kw("ORDER"):
            self.expect_kw("BY")
            while True:
                expr = self.parse_or()
                desc = False
                if self.match_kw("DESC"):
                    desc = True
                elif self.match_kw("ASC"):
                    desc = False
                order_by.append((expr, desc))
                if not self.match_symbol(","):
                    break

        limit = None
        offset = 0
        if self.match_kw("LIMIT"):
            tok = self.peek()
            if tok.kind != "NUMBER" or not isinstance(tok.value, int) or tok.value < 0:
                raise QueryError("LIMIT requires a non-negative integer")
            limit = tok.value
            self.advance()
            if self.match_kw("OFFSET"):
                tok = self.peek()
                if tok.kind != "NUMBER" or not isinstance(tok.value, int) or tok.value < 0:
                    raise QueryError("OFFSET requires a non-negative integer")
                offset = tok.value
                self.advance()

        self.match_symbol(";")
        if self.peek().kind != "EOF":
            tok = self.peek()
            raise QueryError(f"unexpected token {tok.value!r} at position {tok.pos}")

        return {
            "distinct": distinct,
            "star": star,
            "select": select_items,
            "table": table,
            "where": where,
            "group_by": group_by,
            "having": having,
            "order_by": order_by,
            "limit": limit,
            "offset": offset,
        }

    def parse_select_list(self) -> list[tuple[Any, str]]:
        items: list[tuple[Any, str]] = []
        while True:
            expr = self.parse_or()
            alias = None
            if self.match_kw("AS"):
                alias = self.expect_ident()
            name = alias
            if name is None:
                name = self.default_select_name(expr)
            items.append((expr, name))
            if not self.match_symbol(","):
                break
        return items

    def default_select_name(self, expr: Any) -> str:
        if expr[0] == "col":
            return expr[1]
        if expr[0] == "agg":
            return f"{expr[1]}({expr[2]})"
        raise QueryError("computed select expression requires AS alias")

    # Boolean expression hierarchy
    def parse_or(self) -> Any:
        left = self.parse_and()
        while self.match_kw("OR"):
            right = self.parse_and()
            left = ("or", left, right)
        return left

    def parse_and(self) -> Any:
        left = self.parse_not()
        while self.match_kw("AND"):
            right = self.parse_not()
            left = ("and", left, right)
        return left

    def parse_not(self) -> Any:
        if self.match_kw("NOT"):
            return ("not", self.parse_not())
        return self.parse_comparison()

    def parse_comparison(self) -> Any:
        left = self.parse_add()
        tok = self.peek()
        if tok.kind == "OP":
            op = tok.value
            self.advance()
            right = self.parse_add()
            return ("cmp", op, left, right)
        if self.is_kw("IS"):
            self.advance()
            neg = self.match_kw("NOT")
            self.expect_kw("NULL")
            return ("isnull", left, neg)
        neg = False
        if self.is_kw("NOT") and (self.is_kw("IN", 1) or self.is_kw("LIKE", 1)):
            self.advance()
            neg = True
        if self.is_kw("IN"):
            self.advance()
            self.expect_symbol("(")
            values = [self.parse_add()]
            while self.match_symbol(","):
                values.append(self.parse_add())
            self.expect_symbol(")")
            return ("in", left, values, neg)
        if self.is_kw("LIKE"):
            self.advance()
            pattern = self.parse_add()
            return ("like", left, pattern, neg)
        if neg:
            raise QueryError("expected IN or LIKE after NOT")
        return left

    def parse_add(self) -> Any:
        left = self.parse_mul()
        while self.peek().kind == "SYMBOL" and self.peek().value in ("+", "-"):
            op = self.advance().value
            right = self.parse_mul()
            left = ("bin", op, left, right)
        return left

    def parse_mul(self) -> Any:
        left = self.parse_unary()
        while self.peek().kind == "SYMBOL" and self.peek().value in ("*", "/"):
            op = self.advance().value
            right = self.parse_unary()
            left = ("bin", op, left, right)
        return left

    def parse_unary(self) -> Any:
        if self.peek().kind == "SYMBOL" and self.peek().value in ("+", "-"):
            op = self.advance().value
            operand = self.parse_unary()
            return ("un", op, operand)
        return self.parse_atom()

    def parse_atom(self) -> Any:
        tok = self.peek()
        if tok.kind == "NUMBER":
            self.advance()
            return ("lit", tok.value)
        if tok.kind == "STRING":
            self.advance()
            return ("lit", tok.value)
        if tok.kind == "IDENT":
            up = tok.value.upper()
            if up == "NULL":
                self.advance()
                return ("lit", None)
            if up in AGG_FUNCS:
                self.advance()
                self.expect_symbol("(")
                if self.match_symbol("*"):
                    if up != "COUNT":
                        raise QueryError(f"{up}(*) is not allowed")
                    arg = "*"
                else:
                    arg = self.expect_ident()
                self.expect_symbol(")")
                return ("agg", up, arg)
            name = self.expect_ident()
            return ("col", name)
        if self.match_symbol("("):
            expr = self.parse_or()
            self.expect_symbol(")")
            return expr
        raise QueryError(f"unexpected token {tok.value!r} at position {tok.pos}")


# ---------------------------------------------------------------------------
# Execution helpers
# ---------------------------------------------------------------------------

def is_number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def contains_agg(expr: Any) -> bool:
    if not isinstance(expr, tuple):
        return False
    tag = expr[0]
    if tag == "agg":
        return True
    return any(contains_agg(e) for e in expr[1:] if isinstance(e, (tuple, list)))


def collect_cols(expr: Any, inside_agg: bool = False) -> set[str]:
    if not isinstance(expr, tuple):
        return set()
    tag = expr[0]
    if tag == "col":
        return set() if inside_agg else {expr[1]}
    if tag == "agg":
        return set()
    cols: set[str] = set()
    for part in expr[1:]:
        if isinstance(part, tuple):
            cols |= collect_cols(part, inside_agg)
        elif isinstance(part, list):
            for p in part:
                if isinstance(p, tuple):
                    cols |= collect_cols(p, inside_agg)
    return cols


def canonical_agg_name(expr: Any) -> str:
    return f"{expr[1]}({expr[2]})"


def sql_like_to_regex(pattern: str) -> str:
    out: list[str] = []
    for ch in pattern:
        if ch == "%":
            out.append(".*")
        elif ch == "_":
            out.append(".")
        else:
            out.append(re.escape(ch))
    return "".join(out)


class QueryExecutor:
    def __init__(self, ast: dict[str, Any], tables: dict[str, list[dict[str, Any]]]):
        self.ast = ast
        self.tables = tables
        self._agg_cache: dict[tuple[str, str], Any] = {}

    def run(self) -> list[dict[str, Any]]:
        ast = self.ast
        if not isinstance(self.tables, dict):
            raise QueryError("tables must be a dict")
        if ast["table"] not in self.tables:
            raise QueryError(f"unknown table: {ast['table']}")
        rows_in = self.tables[ast["table"]]
        if not isinstance(rows_in, list) or any(not isinstance(r, dict) for r in rows_in):
            raise QueryError("table rows must be a list of dicts")
        rows = [dict(r) for r in rows_in]

        # columns union in order of first appearance
        columns: list[str] = []
        seen: set[str] = set()
        for r in rows:
            for k in r:
                if k not in seen:
                    seen.add(k)
                    columns.append(k)

        if ast["star"]:
            select_items = [(("col", c), c) for c in columns]
        else:
            select_items = ast["select"]
            for _, name in select_items:
                if not isinstance(name, str) or name == "":
                    raise QueryError("invalid output column name")

        out_names = [name for _, name in select_items]
        if len(set(out_names)) != len(out_names):
            raise QueryError("duplicate output column names")

        group_by = ast["group_by"]
        if len(set(group_by)) != len(group_by):
            raise QueryError("duplicate column in GROUP BY")

        where = ast["where"]
        if where is not None and contains_agg(where):
            raise QueryError("aggregate functions are not allowed in WHERE")

        for g in group_by:
            # group_by is a list of column names; no aggregate possible
            pass

        having = ast["having"]
        order_by = ast["order_by"]

        base_exprs = [e for e, _ in select_items]
        if having is not None:
            base_exprs.append(having)

        grouped = (
            bool(group_by)
            or having is not None
            or any(contains_agg(e) for e in base_exprs)
            or any(contains_agg(e) for e, _ in order_by)
        )

        # Validate aggregate placement and grouped column references
        if grouped:
            gset = set(group_by)
            for e in base_exprs:
                cols = collect_cols(e)
                if not cols <= gset:
                    extra = sorted(cols - gset)
                    raise QueryError(
                        f"column(s) {extra} must appear in GROUP BY or inside an aggregate"
                    )
            for e, _ in order_by:
                if e[0] == "col" and e[1] in out_names:
                    continue  # alias reference
                cols = collect_cols(e)
                if not cols <= gset:
                    extra = sorted(cols - gset)
                    raise QueryError(
                        f"column(s) {extra} must appear in GROUP BY or inside an aggregate"
                    )
        # In non-grouped queries aggregates cannot appear (grouped would be True otherwise).

        # Table columns are arbitrary; validate column names? SQL usually errors on unknown cols,
        # but missing keys are treated as NULL for flexibility. Keep missing -> None.

        # WHERE filter
        if where is not None:
            rows = [r for r in rows if self._eval_pred(where, row=r) is True]

        results: list[tuple[dict[str, Any], list[Any]]] = []

        if not grouped:
            for row in rows:
                projected: dict[str, Any] = {}
                for (expr, name) in select_items:
                    projected[name] = self._eval_expr(expr, row=row)
                order_vals = [
                    self._order_value(e, projected, row=row, group=None)
                    for e, _ in order_by
                ]
                results.append((projected, order_vals))
        else:
            # Build groups
            groups_map: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
            if group_by:
                for row in rows:
                    key = tuple(row.get(c) for c in group_by)
                    # Python distinguishes None; numeric 1 and 1.0 compare equal in tuple
                    # and hash equal, consistent with SQL GROUP BY for numbers.
                    groups_map.setdefault(key, []).append(row)
                group_items = list(groups_map.items())
            else:
                group_items = [((), rows)]

            for key, grows in group_items:
                self._agg_cache = {}
                gctx = {
                    "rows": grows,
                    "group_by": group_by,
                    "key": {c: v for c, v in zip(group_by, key)},
                }
                if having is not None and self._eval_pred(having, group=gctx) is not True:
                    continue
                projected = {}
                for (expr, name) in select_items:
                    projected[name] = self._eval_expr(expr, group=gctx)
                order_vals = [
                    self._order_value(e, projected, row=None, group=gctx)
                    for e, _ in order_by
                ]
                results.append((projected, order_vals))

        # DISTINCT
        if ast["distinct"]:
            # For DISTINCT, ORDER BY items must reference output aliases (or be simple output names)
            for e, _ in order_by:
                if not (e[0] == "col" and e[1] in out_names):
                    raise QueryError("ORDER BY must reference output columns when using DISTINCT")
            deduped: list[tuple[dict[str, Any], list[Any]]] = []
            seen_keys: set[tuple[Any, ...]] = set()
            for projected, order_vals in results:
                key = tuple(projected[name] for name in out_names)
                if key not in seen_keys:
                    seen_keys.add(key)
                    deduped.append((projected, order_vals))
            results = deduped

        # ORDER BY
        if order_by:
            def cmp_items(a: tuple[dict[str, Any], list[Any]], b: tuple[dict[str, Any], list[Any]]) -> int:
                for idx, (_, desc) in enumerate(order_by):
                    va = a[1][idx]
                    vb = b[1][idx]
                    if va is None and vb is None:
                        continue
                    if va is None:
                        return 1  # NULLs always last
                    if vb is None:
                        return -1
                    c = self._compare_values(va, vb)
                    if c != 0:
                        return -c if desc else c
                return 0

            results = sorted(results, key=cmp_to_key(cmp_items))

        # LIMIT / OFFSET
        offset = ast["offset"]
        limit = ast["limit"]
        if offset:
            results = results[offset:]
        if limit is not None:
            results = results[:limit]

        return [projected for projected, _ in results]

    def _order_value(
        self,
        expr: Any,
        projected: dict[str, Any],
        row: dict[str, Any] | None,
        group: dict[str, Any] | None,
    ) -> Any:
        # alias reference takes precedence in ORDER BY
        if expr[0] == "col" and expr[1] in projected:
            return projected[expr[1]]
        return self._eval_expr(expr, row=row, group=group)

    def _eval_pred(self, expr: Any, row: dict[str, Any] | None = None,
                   group: dict[str, Any] | None = None) -> bool | None:
        value = self._eval_expr(expr, row=row, group=group)
        if value is None or isinstance(value, bool):
            return value
        raise QueryError("predicate did not evaluate to a boolean")

    def _eval_expr(self, expr: Any, row: dict[str, Any] | None = None,
                   group: dict[str, Any] | None = None) -> Any:
        tag = expr[0]
        if tag == "lit":
            return expr[1]
        if tag == "col":
            name = expr[1]
            if group is not None:
                if name in group["key"]:
                    return group["key"][name]
                raise QueryError(f"column {name} is not available in grouped context")
            assert row is not None
            return row.get(name)
        if tag == "agg":
            if group is None:
                raise QueryError("aggregate function used outside grouped context")
            func, arg = expr[1], expr[2]
            cache_key = (func, arg)
            if cache_key in self._agg_cache:
                return self._agg_cache[cache_key]
            grows = group["rows"]
            if func == "COUNT":
                if arg == "*":
                    val = len(grows)
                else:
                    val = sum(1 for r in grows if r.get(arg) is not None)
            else:
                vals = [r.get(arg) for r in grows if r.get(arg) is not None]
                if not vals:
                    val = None
                elif func in ("SUM", "AVG"):
                    for v in vals:
                        if not is_number(v):
                            raise QueryError(f"{func} requires numeric values")
                    if func == "SUM":
                        val = sum(vals)
                    else:
                        val = sum(vals) / len(vals)
                else:  # MIN / MAX
                    val = vals[0]
                    for v in vals[1:]:
                        c = self._compare_for_minmax(v, val)
                        if (func == "MIN" and c < 0) or (func == "MAX" and c > 0):
                            val = v
            self._agg_cache[cache_key] = val
            return val
        if tag == "un":
            v = self._eval_expr(expr[2], row=row, group=group)
            if v is None:
                return None
            if not is_number(v):
                raise QueryError("unary operator requires numeric operand")
            return -v if expr[1] == "-" else +v
        if tag == "bin":
            op = expr[1]
            l = self._eval_expr(expr[2], row=row, group=group)
            r = self._eval_expr(expr[3], row=row, group=group)
            if l is None or r is None:
                return None
            if not is_number(l) or not is_number(r):
                raise QueryError("arithmetic requires numeric operands")
            if op == "+":
                return l + r
            if op == "-":
                return l - r
            if op == "*":
                return l * r
            if op == "/":
                if r == 0:
                    raise QueryError("division by zero")
                return l / r
            raise QueryError(f"unknown operator {op}")
        if tag == "cmp":
            op = expr[1]
            l = self._eval_expr(expr[2], row=row, group=group)
            r = self._eval_expr(expr[3], row=row, group=group)
            if l is None or r is None:
                return None
            return self._compare_op(op, l, r)
        if tag == "and":
            l = self._eval_pred(expr[1], row=row, group=group)
            r = self._eval_pred(expr[2], row=row, group=group)
            if l is False or r is False:
                return False
            if l is None or r is None:
                return None
            return True
        if tag == "or":
            l = self._eval_pred(expr[1], row=row, group=group)
            r = self._eval_pred(expr[2], row=row, group=group)
            if l is True or r is True:
                return True
            if l is None or r is None:
                return None
            return False
        if tag == "not":
            v = self._eval_pred(expr[1], row=row, group=group)
            if v is None:
                return None
            return not v
        if tag == "isnull":
            v = self._eval_expr(expr[1], row=row, group=group)
            res = v is None
            return (not res) if expr[2] else res
        if tag == "in":
            left = self._eval_expr(expr[1], row=row, group=group)
            vals = [self._eval_expr(v, row=row, group=group) for v in expr[2]]
            neg = expr[3]
            if left is None:
                return None
            has_null = False
            matched = False
            for v in vals:
                if v is None:
                    has_null = True
                    continue
                if self._compare_op("=", left, v) is True:
                    matched = True
                    break
            if matched:
                res = True
            elif has_null:
                res = None
            else:
                res = False
            if neg:
                if res is None:
                    return None
                return not res
            return res
        if tag == "like":
            left = self._eval_expr(expr[1], row=row, group=group)
            pat = self._eval_expr(expr[2], row=row, group=group)
            neg = expr[3]
            if left is None or pat is None:
                return None
            if not isinstance(left, str) or not isinstance(pat, str):
                raise QueryError("LIKE requires string operands")
            res = re.fullmatch(sql_like_to_regex(pat), left, flags=re.DOTALL) is not None
            return (not res) if neg else res
        raise QueryError(f"unknown expression node {tag!r}")

    def _compare_for_minmax(self, a: Any, b: Any) -> int:
        if is_number(a) and is_number(b):
            return (a > b) - (a < b)
        if isinstance(a, str) and isinstance(b, str):
            return (a > b) - (a < b)
        raise QueryError("incomparable values in MIN/MAX")

    def _compare_values(self, a: Any, b: Any) -> int:
        if is_number(a) and is_number(b):
            return (a > b) - (a < b)
        if isinstance(a, str) and isinstance(b, str):
            return (a > b) - (a < b)
        raise QueryError("cannot order values of incompatible types")

    def _compare_op(self, op: str, l: Any, r: Any) -> bool:
        if op == "=":
            if is_number(l) and is_number(r):
                return l == r
            if isinstance(l, str) and isinstance(r, str):
                return l == r
            if is_number(l) != is_number(r) or isinstance(l, str) != isinstance(r, str):
                # incompatible types: equality is false for distinct storage classes
                # (bool is never produced as a value)
                return False
            return l == r
        if op in ("!=", "<>"):
            return not self._compare_op("=", l, r)
        if is_number(l) and is_number(r):
            pass
        elif isinstance(l, str) and isinstance(r, str):
            pass
        else:
            raise QueryError("ordering comparison requires operands of compatible types")
        if op == "<":
            return l < r
        if op == "<=":
            return l <= r
        if op == ">":
            return l > r
        if op == ">=":
            return l >= r
        raise QueryError(f"unknown comparison operator {op!r}")


def execute(query: str, tables: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    ast = Parser(query).parse()
    return QueryExecutor(ast, tables).run()
