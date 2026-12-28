import re
from collections import OrderedDict
from functools import cmp_to_key


class QueryError(Exception):
    pass


# ---------------- Lexer ----------------

_KEYWORDS = {
    "SELECT", "DISTINCT", "FROM", "WHERE", "GROUP", "BY", "HAVING",
    "ORDER", "ASC", "DESC", "LIMIT", "OFFSET", "AND", "OR", "NOT",
    "IN", "LIKE", "IS", "NULL", "AS",
}

_OPS2 = ("<>", "<=", ">=", "!=")
_OPS1 = set("=<>+-*/(),;")


def _tokenize(s):
    toks = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c == "'":
            i += 1
            buf = []
            while True:
                if i >= n:
                    raise QueryError("unterminated string literal")
                if s[i] == "'":
                    if i + 1 < n and s[i + 1] == "'":
                        buf.append("'")
                        i += 2
                        continue
                    i += 1
                    break
                buf.append(s[i])
                i += 1
            toks.append(("STR", "".join(buf)))
            continue
        if c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            isfloat = False
            if j < n and s[j] == "." and j + 1 < n and s[j + 1].isdigit():
                isfloat = True
                j += 1
                while j < n and s[j].isdigit():
                    j += 1
            text = s[i:j]
            toks.append(("NUM", float(text) if isfloat else int(text)))
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (s[j].isalnum() or s[j] == "_"):
                j += 1
            w = s[i:j]
            up = w.upper()
            if up in _KEYWORDS:
                toks.append(("KW", up))
            else:
                toks.append(("NAME", w))
            i = j
            continue
        two = s[i:i + 2]
        if two in _OPS2:
            toks.append(("OP", two))
            i += 2
            continue
        if c in _OPS1:
            toks.append(("OP", c))
            i += 1
            continue
        raise QueryError("unexpected character %r" % c)
    toks.append(("END", None))
    return toks


# ---------------- AST nodes ----------------

class Lit:
    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value


class Col:
    __slots__ = ("name",)

    def __init__(self, name):
        self.name = name


class Agg:
    __slots__ = ("func", "arg")

    def __init__(self, func, arg):
        self.func = func
        self.arg = arg


class Un:
    __slots__ = ("op", "e")

    def __init__(self, op, e):
        self.op = op
        self.e = e


class Bin:
    __slots__ = ("op", "l", "r")

    def __init__(self, op, l, r):
        self.op = op
        self.l = l
        self.r = r


class Cmp:
    __slots__ = ("op", "l", "r")

    def __init__(self, op, l, r):
        self.op = op
        self.l = l
        self.r = r


class IsN:
    __slots__ = ("e", "neg")

    def __init__(self, e, neg):
        self.e = e
        self.neg = neg


class InN:
    __slots__ = ("e", "items", "neg")

    def __init__(self, e, items, neg):
        self.e = e
        self.items = items
        self.neg = neg


class LikeN:
    __slots__ = ("e", "p", "neg")

    def __init__(self, e, p, neg):
        self.e = e
        self.p = p
        self.neg = neg


class And:
    __slots__ = ("a", "b")

    def __init__(self, a, b):
        self.a = a
        self.b = b


class Or:
    __slots__ = ("a", "b")

    def __init__(self, a, b):
        self.a = a
        self.b = b


class Not:
    __slots__ = ("a",)

    def __init__(self, a):
        self.a = a


_CMP_OPS = {"=", "!=", "<>", "<", "<=", ">", ">="}


# ---------------- Parser ----------------

class _Parser:
    def __init__(self, toks):
        self.toks = toks
        self.i = 0

    def peek_kind(self):
        return self.toks[self.i][0]

    def peek_val(self):
        return self.toks[self.i][1]

    def at_kw(self, w):
        return self.toks[self.i][0] == "KW" and self.toks[self.i][1] == w

    def at_op(self, o):
        return self.toks[self.i][0] == "OP" and self.toks[self.i][1] == o

    def advance(self):
        tok = self.toks[self.i]
        self.i += 1
        return tok

    def expect_kw(self, w):
        if not self.at_kw(w):
            raise QueryError("expected %s" % w)
        self.advance()

    def expect_name(self):
        if self.peek_kind() != "NAME":
            raise QueryError("expected identifier")
        return self.advance()[1]

    def expect_op(self, o):
        if not self.at_op(o):
            raise QueryError("expected %r" % o)
        self.advance()

    # ---- expressions ----
    def parse_expr(self):
        return self._parse_add()

    def _parse_add(self):
        l = self._parse_mul()
        while self.peek_kind() == "OP" and self.peek_val() in ("+", "-"):
            op = self.advance()[1]
            r = self._parse_mul()
            l = Bin(op, l, r)
        return l

    def _parse_mul(self):
        l = self._parse_unary()
        while self.peek_kind() == "OP" and self.peek_val() in ("*", "/"):
            op = self.advance()[1]
            r = self._parse_unary()
            l = Bin(op, l, r)
        return l

    def _parse_unary(self):
        if self.peek_kind() == "OP" and self.peek_val() in ("+", "-"):
            op = self.advance()[1]
            e = self._parse_unary()
            return Un(op, e)
        return self._parse_primary()

    def _parse_primary(self):
        k = self.peek_kind()
        if k == "NUM":
            return Lit(self.advance()[1])
        if k == "STR":
            return Lit(self.advance()[1])
        if k == "KW" and self.peek_val() == "NULL":
            self.advance()
            return Lit(None)
        if k == "NAME":
            name = self.advance()[1]
            if self.at_op("("):
                self.advance()
                if self.at_op("*"):
                    self.advance()
                    arg = "*"
                elif self.peek_kind() == "NAME":
                    arg = self.advance()[1]
                    if self.at_op("("):
                        raise QueryError("nested aggregate or unknown function")
                else:
                    raise QueryError("invalid aggregate argument")
                self.expect_op(")")
                return Agg(name.upper(), arg)
            return Col(name)
        if self.at_op("("):
            self.advance()
            e = self.parse_expr()
            self.expect_op(")")
            return e
        raise QueryError("unexpected token in expression")

    # ---- predicates ----
    def parse_pred(self):
        return self._parse_or()

    def _parse_or(self):
        l = self._parse_and()
        while self.at_kw("OR"):
            self.advance()
            r = self._parse_and()
            l = Or(l, r)
        return l

    def _parse_and(self):
        l = self._parse_not()
        while self.at_kw("AND"):
            self.advance()
            r = self._parse_not()
            l = And(l, r)
        return l

    def _parse_not(self):
        if self.at_kw("NOT"):
            self.advance()
            return Not(self._parse_not())
        return self._parse_atom()

    def _parse_atom(self):
        if self.at_op("("):
            save = self.i
            try:
                self.advance()
                e = self.parse_expr()
                self.expect_op(")")
                return self._parse_postfix(e)
            except QueryError:
                self.i = save
            self.advance()  # consume '('
            p = self.parse_pred()
            self.expect_op(")")
            return p
        e = self.parse_expr()
        return self._parse_postfix(e)

    def _parse_postfix(self, e):
        if self.peek_kind() == "OP" and self.peek_val() in _CMP_OPS:
            op = self.advance()[1]
            r = self.parse_expr()
            return Cmp(op, e, r)
        if self.peek_kind() == "KW":
            v = self.peek_val()
            if v == "IS":
                self.advance()
                neg = False
                if self.at_kw("NOT"):
                    self.advance()
                    neg = True
                self.expect_kw("NULL")
                return IsN(e, neg)
            if self.at_kw("NOT"):
                save = self.i
                self.advance()
                if self.peek_kind() == "KW" and self.peek_val() in ("IN", "LIKE"):
                    neg = True
                else:
                    self.i = save
                    return e
            elif not self.at_kw("IN") and not self.at_kw("LIKE"):
                return e
            if self.at_kw("IN"):
                self.advance()
                self.expect_op("(")
                items = [self.parse_expr()]
                while self.at_op(","):
                    self.advance()
                    items.append(self.parse_expr())
                self.expect_op(")")
                return InN(e, items, neg)
            if self.at_kw("LIKE"):
                self.advance()
                p = self.parse_expr()
                return LikeN(e, p, neg)
        return e

    # ---- top level ----
    def parse_query(self):
        self.expect_kw("SELECT")
        distinct = False
        if self.at_kw("DISTINCT"):
            self.advance()
            distinct = True
        star = False
        items = []
        if self.at_op("*"):
            self.advance()
            star = True
        else:
            while True:
                e = self.parse_expr()
                alias = None
                if self.at_kw("AS"):
                    self.advance()
                    alias = self.expect_name()
                items.append((e, alias))
                if self.at_op(","):
                    self.advance()
                    continue
                break
        self.expect_kw("FROM")
        table = self.expect_name()
        where = None
        if self.at_kw("WHERE"):
            self.advance()
            where = self.parse_pred()
        group_by = []
        if self.at_kw("GROUP"):
            self.advance()
            self.expect_kw("BY")
            while True:
                group_by.append(self.expect_name())
                if self.at_op(","):
                    self.advance()
                    continue
                break
        having = None
        if self.at_kw("HAVING"):
            self.advance()
            having = self.parse_pred()
        order_by = []
        if self.at_kw("ORDER"):
            self.advance()
            self.expect_kw("BY")
            while True:
                e = self.parse_expr()
                desc = False
                if self.at_kw("ASC"):
                    self.advance()
                elif self.at_kw("DESC"):
                    self.advance()
                    desc = True
                order_by.append((e, desc))
                if self.at_op(","):
                    self.advance()
                    continue
                break
        limit = None
        offset = 0
        if self.at_kw("LIMIT"):
            self.advance()
            limit = self._expect_nonneg_int()
            if self.at_kw("OFFSET"):
                self.advance()
                offset = self._expect_nonneg_int()
        if self.peek_kind() == "OP" and self.peek_val() == ";":
            self.advance()
        if self.peek_kind() != "END":
            raise QueryError("trailing tokens after query")
        return {
            "distinct": distinct,
            "star": star,
            "items": items,
            "table": table,
            "where": where,
            "group_by": group_by,
            "having": having,
            "order_by": order_by,
            "limit": limit,
            "offset": offset,
        }

    def _expect_nonneg_int(self):
        if self.peek_kind() != "NUM":
            raise QueryError("expected non-negative integer")
        v = self.advance()[1]
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            raise QueryError("expected non-negative integer")
        return v


# ---------------- AST walking ----------------

def _child_nodes(node):
    if isinstance(node, (Lit, Col, Agg)):
        return []
    if isinstance(node, Un):
        return [node.e]
    if isinstance(node, (Bin, Cmp)):
        return [node.l, node.r]
    if isinstance(node, IsN):
        return [node.e]
    if isinstance(node, InN):
        return [node.e] + list(node.items)
    if isinstance(node, LikeN):
        return [node.e, node.p]
    if isinstance(node, (And, Or)):
        return [node.a, node.b]
    if isinstance(node, Not):
        return [node.a]
    raise QueryError("unknown AST node")


def _walk(root):
    stack = [root]
    while stack:
        n = stack.pop()
        yield n
        stack.extend(_child_nodes(n))


def _walk_no_agg(root):
    stack = [root]
    while stack:
        n = stack.pop()
        if isinstance(n, Agg):
            continue
        yield n
        stack.extend(_child_nodes(n))


# ---------------- Value helpers ----------------

_AGG_FUNCS = {"COUNT", "SUM", "AVG", "MIN", "MAX"}


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _require_num(v, what="arithmetic"):
    if not _is_num(v):
        raise QueryError("%s requires numeric operand, got %r" % (what, v))


def _values_equal(l, r):
    if _is_num(l) and _is_num(r):
        return bool(l == r)
    if isinstance(l, str) and isinstance(r, str):
        return bool(l == r)
    if type(l) is type(r):
        try:
            return bool(l == r)
        except Exception:
            return False
    return False


def _cmp_order(l, r):
    if not ((_is_num(l) and _is_num(r)) or (isinstance(l, str) and isinstance(r, str))):
        raise QueryError("cannot order-compare %s with %s"
                         % (type(l).__name__, type(r).__name__))
    if l < r:
        return -1
    if l > r:
        return 1
    return 0


def _like_match(s, pat):
    parts = []
    for ch in pat:
        if ch == "%":
            parts.append(".*")
        elif ch == "_":
            parts.append(".")
        else:
            parts.append(re.escape(ch))
    return re.fullmatch("".join(parts), s, re.DOTALL) is not None


class _Env:
    __slots__ = ("row", "aggs")

    def __init__(self, row, aggs):
        self.row = row
        self.aggs = aggs


def _eval_expr(e, env):
    if isinstance(e, Lit):
        return e.value
    if isinstance(e, Col):
        if env.row is None:
            return None
        return env.row.get(e.name)
    if isinstance(e, Agg):
        key = (e.func, e.arg)
        if key not in env.aggs:
            raise QueryError("aggregate not available")
        return env.aggs[key]
    if isinstance(e, Un):
        v = _eval_expr(e.e, env)
        if v is None:
            return None
        _require_num(v)
        return -v if e.op == "-" else +v
    if isinstance(e, Bin):
        l = _eval_expr(e.l, env)
        r = _eval_expr(e.r, env)
        if l is None or r is None:
            return None
        _require_num(l)
        _require_num(r)
        if e.op == "+":
            return l + r
        if e.op == "-":
            return l - r
        if e.op == "*":
            return l * r
        if e.op == "/":
            if r == 0:
                raise QueryError("division by zero")
            return l / r
    raise QueryError("invalid expression")


def _eval_cmp(op, l, r):
    if l is None or r is None:
        return None
    if op in ("=", "!=", "<>"):
        eq = _values_equal(l, r)
        return eq if op == "=" else (not eq)
    c = _cmp_order(l, r)
    if op == "<":
        return c < 0
    if op == "<=":
        return c <= 0
    if op == ">":
        return c > 0
    return c >= 0


def _eval_pred(p, env):
    if isinstance(p, Cmp):
        return _eval_cmp(p.op, _eval_expr(p.l, env), _eval_expr(p.r, env))
    if isinstance(p, IsN):
        v = _eval_expr(p.e, env)
        res = v is None
        return (not res) if p.neg else res
    if isinstance(p, InN):
        v = _eval_expr(p.e, env)
        if v is None:
            return None
        found = False
        unknown = False
        for it in p.items:
            c = _eval_cmp("=", v, _eval_expr(it, env))
            if c is True:
                found = True
                break
            if c is None:
                unknown = True
        final = True if found else (None if unknown else False)
        if p.neg and final is not None:
            return not final
        return final
    if isinstance(p, LikeN):
        v = _eval_expr(p.e, env)
        if v is None:
            return None
        if not isinstance(v, str):
            raise QueryError("LIKE requires a string operand")
        pat = _eval_expr(p.p, env)
        if not isinstance(pat, str):
            raise QueryError("LIKE requires a string pattern")
        m = _like_match(v, pat)
        return (not m) if p.neg else m
    if isinstance(p, And):
        a = _eval_pred(p.a, env)
        b = _eval_pred(p.b, env)
        if a is False or b is False:
            return False
        if a is None or b is None:
            return None
        return True
    if isinstance(p, Or):
        a = _eval_pred(p.a, env)
        b = _eval_pred(p.b, env)
        if a is True or b is True:
            return True
        if a is None or b is None:
            return None
        return False
    if isinstance(p, Not):
        a = _eval_pred(p.a, env)
        return None if a is None else (not a)
    raise QueryError("invalid predicate")


def _compute_agg(func, arg, rows):
    if func == "COUNT":
        if arg == "*":
            return len(rows)
        return sum(1 for r in rows if r.get(arg) is not None)
    vals = [r.get(arg) for r in rows]
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    if func in ("SUM", "AVG"):
        for v in vals:
            _require_num(v, func)
        s = sum(vals)
        if func == "SUM":
            return s
        return s / len(vals)
    if all(_is_num(v) for v in vals):
        return min(vals) if func == "MIN" else max(vals)
    if all(isinstance(v, str) for v in vals):
        return min(vals) if func == "MIN" else max(vals)
    raise QueryError("%s requires numeric or string operands" % func)


def _make_cmp(keys):
    def cmp(a, b):
        sa = a[1]
        sb = b[1]
        for idx, desc in keys:
            va = sa[idx]
            vb = sb[idx]
            if va is None and vb is None:
                continue
            if va is None:
                return -1
            if vb is None:
                return 1
            c = _cmp_order(va, vb)
            if c != 0:
                return -c if desc else c
        return 0
    return cmp


# ---------------- Engine ----------------

def execute(query: str, tables: dict) -> list:
    if not isinstance(query, str):
        raise QueryError("query must be a string")
    q = _Parser(_tokenize(query)).parse_query()

    table = q["table"]
    if not isinstance(tables, dict) or table not in tables:
        raise QueryError("unknown table %r" % table)
    rows = tables[table]

    star = q["star"]
    items = q["items"]
    where = q["where"]
    having = q["having"]
    group_by = q["group_by"]
    order_by = q["order_by"]

    if where is not None:
        for nd in _walk(where):
            if isinstance(nd, Agg):
                raise QueryError("aggregate not allowed in WHERE")

    select_exprs = [] if star else [expr for expr, _ in items]
    agg_roots = select_exprs + ([having] if having is not None else []) + [e for e, _ in order_by]
    aggs = [nd for root in agg_roots for nd in _walk(root) if isinstance(nd, Agg)]
    for a in aggs:
        if a.func not in _AGG_FUNCS:
            raise QueryError("unknown aggregate function %s" % a.func)
        if a.arg == "*" and a.func != "COUNT":
            raise QueryError("only COUNT accepts '*'")

    grouped = bool(group_by) or having is not None or bool(aggs)
    gset = set(group_by)

    if star and grouped:
        raise QueryError("SELECT * is not allowed in a grouped query")

    names = None
    if not star:
        names = []
        for expr, alias in items:
            if alias is not None:
                name = alias
            elif isinstance(expr, Col):
                name = expr.name
            elif isinstance(expr, Agg):
                name = "%s(%s)" % (expr.func, expr.arg)
            else:
                raise QueryError("expression select item requires AS alias")
            if name in names:
                raise QueryError("duplicate output column %r" % name)
            names.append(name)

    if grouped:
        for root in select_exprs + ([having] if having is not None else []):
            for nd in _walk_no_agg(root):
                if isinstance(nd, Col) and nd.name not in gset:
                    raise QueryError("column %r must appear in GROUP BY" % nd.name)

    for e, _desc in order_by:
        if q["distinct"]:
            if not (isinstance(e, Col) and names is not None and e.name in names):
                raise QueryError("with DISTINCT, ORDER BY may only reference output names")
        elif isinstance(e, Col):
            if names is not None and e.name in names:
                continue
            if grouped and e.name not in gset:
                raise QueryError("column %r must appear in GROUP BY" % e.name)
        else:
            if grouped:
                for nd in _walk_no_agg(e):
                    if isinstance(nd, Col) and nd.name not in gset:
                        raise QueryError("column %r must appear in GROUP BY" % nd.name)

    results = []  # (out_dict, sort_value_tuple)

    if grouped:
        if group_by:
            groups = OrderedDict()
            for r in rows:
                key = tuple(r.get(c) for c in group_by)
                groups.setdefault(key, []).append(r)
            glist = list(groups.values())
        else:
            glist = [rows]
        agg_specs = sorted({(a.func, a.arg) for a in aggs})
        for grp in glist:
            rep = grp[0] if grp else None
            aggs_vals = {}
            for f, arg in agg_specs:
                aggs_vals[(f, arg)] = _compute_agg(f, arg, grp)
            env = _Env(rep, aggs_vals)
            if having is not None and _eval_pred(having, env) is not True:
                continue
            out = {}
            for expr, name in zip(select_exprs, names):
                out[name] = _eval_expr(expr, env)
            sv = []
            for e, _desc in order_by:
                if isinstance(e, Col) and names is not None and e.name in out:
                    sv.append(out[e.name])
                else:
                    sv.append(_eval_expr(e, env))
            results.append((out, tuple(sv)))
    else:
        cols = []
        if star:
            seen_keys = set()
            for r in rows:
                for k in r:
                    if k not in seen_keys:
                        seen_keys.add(k)
                        cols.append(k)
        for r in rows:
            env = _Env(r, {})
            if where is not None and _eval_pred(where, env) is not True:
                continue
            if star:
                out = {c: r.get(c) for c in cols}
            else:
                out = {}
                for expr, name in zip(select_exprs, names):
                    out[name] = _eval_expr(expr, env)
            sv = []
            for e, _desc in order_by:
                if isinstance(e, Col) and e.name in out:
                    sv.append(out[e.name])
                else:
                    sv.append(_eval_expr(e, env))
            results.append((out, tuple(sv)))

    if q["distinct"]:
        seen = set()
        res = []
        for out, sv in results:
            key = tuple(out.values())
            if key in seen:
                continue
            seen.add(key)
            res.append((out, sv))
        results = res

    if order_by:
        keys = [(i, desc) for i, (_e, desc) in enumerate(order_by)]
        results.sort(key=cmp_to_key(_make_cmp(keys)))

    if q["limit"] is not None:
        results = results[q["offset"]: q["offset"] + q["limit"]]

    return [out for out, _ in results]
