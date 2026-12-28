import pytest

from solution import QueryError, execute

EMPLOYEES = [
    {"id": 1, "name": "Alice", "dept": "eng", "salary": 120, "age": 30, "city": "NY"},
    {"id": 2, "name": "Bob", "dept": "eng", "salary": 100, "age": 40, "city": "SF"},
    {"id": 3, "name": "Cara", "dept": "sales", "salary": 90, "age": 35, "city": "NY"},
    {"id": 4, "name": "Dan", "dept": "sales", "salary": 80, "age": None, "city": "LA"},
    {"id": 5, "name": "Eve", "dept": "hr", "salary": 70, "age": 28, "city": "SF"},
    {"id": 6, "name": "Frank", "dept": "eng", "salary": None, "age": 50, "city": "NY"},
    {"id": 7, "name": "Grace", "dept": "sales", "salary": 110, "age": 30, "city": "LA"},
    {"id": 8, "name": "Heidi", "dept": "hr", "salary": 60},
]
T = {"employees": EMPLOYEES, "empty": []}


def test_select_star_where_order():
    r = execute("SELECT * FROM employees WHERE id <= 2 ORDER BY id", T)
    assert r == [
        {"id": 1, "name": "Alice", "dept": "eng", "salary": 120, "age": 30, "city": "NY"},
        {"id": 2, "name": "Bob", "dept": "eng", "salary": 100, "age": 40, "city": "SF"},
    ]


def test_columns_alias_where_is_not_null():
    r = execute(
        "SELECT name, salary AS pay FROM employees "
        "WHERE dept = 'eng' AND salary IS NOT NULL ORDER BY pay DESC", T
    )
    assert r == [{"name": "Alice", "pay": 120}, {"name": "Bob", "pay": 100}]


def test_three_valued_logic_or_null():
    r = execute("SELECT id FROM employees WHERE age = 30 OR age IS NULL ORDER BY id", T)
    assert [x["id"] for x in r] == [1, 4, 7, 8]


def test_not_with_null_excludes_unknown():
    r = execute("SELECT id FROM employees WHERE NOT (age = 30) ORDER BY id", T)
    assert [x["id"] for x in r] == [2, 3, 5, 6]


def test_and_with_false_and_null():
    # Dan (id=4): dept='sales' true but age is NULL -> age>=30 is unknown -> excluded
    r = execute("SELECT id FROM employees WHERE age >= 30 AND dept = 'sales' ORDER BY id", T)
    assert [x["id"] for x in r] == [3, 7]
    r2 = execute("SELECT id FROM employees WHERE (age > 35 OR dept = 'hr') ORDER BY id", T)
    # age>35 true: 2(40),6(50); hr:5,8; NULL ages with dept sales: unknown -> excluded
    assert [x["id"] for x in r2] == [2, 5, 6, 8]


def test_is_null_is_not_null():
    r = execute("SELECT id FROM employees WHERE age IS NULL ORDER BY id", T)
    assert [x["id"] for x in r] == [4, 8]
    r = execute("SELECT id FROM employees WHERE city IS NOT NULL ORDER BY id", T)
    assert [x["id"] for x in r] == [1, 2, 3, 4, 5, 6, 7]


def test_in_and_not_in_with_null_semantics():
    r = execute("SELECT id FROM employees WHERE dept IN ('eng', 'hr') ORDER BY id", T)
    assert [x["id"] for x in r] == [1, 2, 5, 6, 8]
    r = execute("SELECT id FROM employees WHERE age NOT IN (30, 35) ORDER BY id", T)
    assert [x["id"] for x in r] == [2, 5, 6]  # NULL ages are unknown -> excluded
    r = execute("SELECT id FROM employees WHERE age NOT IN (30, NULL) ORDER BY id", T)
    assert r == []
    r = execute("SELECT id FROM employees WHERE age IN (30, NULL) ORDER BY id", T)
    assert [x["id"] for x in r] == [1, 7]


def test_like_and_not_like():
    r = execute("SELECT name FROM employees WHERE name LIKE 'A%' ORDER BY name", T)
    assert r == [{"name": "Alice"}]
    r = execute("SELECT name FROM employees WHERE name LIKE '_ob' ORDER BY name", T)
    assert r == [{"name": "Bob"}]
    r = execute("SELECT id FROM employees WHERE name LIKE '%a%' ORDER BY id", T)
    # Alice(no lowercase a? 'Alice' has no lowercase a), Cara, Dan, Frank, Grace
    assert [x["id"] for x in r] == [3, 4, 6, 7]
    r = execute("SELECT id FROM employees WHERE name NOT LIKE '%a%' ORDER BY id", T)
    assert [x["id"] for x in r] == [1, 2, 5, 8]


def test_aggregates_no_group():
    r = execute(
        "SELECT COUNT(*) AS cnt, COUNT(salary) AS paid, SUM(salary) AS total, "
        "AVG(salary) AS avg_sal, MIN(salary) AS mn, MAX(salary) AS mx, "
        "MIN(name) AS min_name, MAX(name) AS max_name FROM employees", T
    )
    assert r == [{
        "cnt": 8, "paid": 7, "total": 630, "avg_sal": 90.0,
        "mn": 60, "mx": 120, "min_name": "Alice", "max_name": "Heidi",
    }]


def test_default_aggregate_column_names():
    r = execute("SELECT COUNT(*), SUM(salary) FROM employees", T)
    assert r == [{"COUNT(*)": 8, "SUM(salary)": 630}]


def test_aggregates_empty_without_group():
    r = execute(
        "SELECT COUNT(*) AS c, COUNT(x) AS cx, SUM(x) AS s, AVG(x) AS a, "
        "MIN(x) AS mn, MAX(x) AS mx FROM empty", T
    )
    assert r == [{"c": 0, "cx": 0, "s": None, "a": None, "mn": None, "mx": None}]


def test_group_by_having_order():
    r = execute(
        "SELECT dept, COUNT(*) AS n, AVG(salary) AS avg_sal FROM employees "
        "GROUP BY dept HAVING COUNT(*) >= 2 ORDER BY dept", T
    )
    assert [d["dept"] for d in r] == ["eng", "hr", "sales"]
    assert [d["n"] for d in r] == [3, 2, 3]
    assert r[0]["avg_sal"] == pytest.approx(110.0)
    assert r[1]["avg_sal"] == pytest.approx(65.0)
    assert r[2]["avg_sal"] == pytest.approx(280 / 3)


def test_group_by_having_avg():
    r = execute(
        "SELECT dept FROM employees GROUP BY dept HAVING AVG(salary) > 80 ORDER BY dept", T
    )
    assert r == [{"dept": "eng"}, {"dept": "sales"}]


def test_group_by_with_null_key():
    r = execute("SELECT age, COUNT(*) AS n FROM employees GROUP BY age ORDER BY age", T)
    assert r == [
        {"age": 28, "n": 1},
        {"age": 30, "n": 2},
        {"age": 35, "n": 1},
        {"age": 40, "n": 1},
        {"age": 50, "n": 1},
        {"age": None, "n": 2},
    ]


def test_group_by_empty_input_returns_no_rows():
    r = execute("SELECT dept, COUNT(*) AS n FROM employees WHERE id < 0 GROUP BY dept", T)
    assert r == []


def test_order_by_multiple_and_nulls_last():
    r = execute("SELECT id, age FROM employees ORDER BY age ASC, id DESC", T)
    assert [x["id"] for x in r] == [5, 7, 1, 3, 2, 6, 8, 4]
    r = execute("SELECT id, age FROM employees ORDER BY age DESC, id ASC", T)
    assert [x["id"] for x in r] == [6, 2, 3, 1, 7, 5, 4, 8]


def test_distinct_and_order_alias():
    r = execute("SELECT DISTINCT dept FROM employees ORDER BY dept", T)
    assert r == [{"dept": "eng"}, {"dept": "hr"}, {"dept": "sales"}]
    r = execute("SELECT DISTINCT city FROM employees ORDER BY city", T)
    assert r == [{"city": "LA"}, {"city": "NY"}, {"city": "SF"}, {"city": None}]
    r = execute("SELECT DISTINCT dept AS d FROM employees ORDER BY d", T)
    assert r == [{"d": "eng"}, {"d": "hr"}, {"d": "sales"}]


def test_distinct_order_must_reference_output():
    with pytest.raises(QueryError):
        execute("SELECT DISTINCT dept FROM employees ORDER BY salary", T)


def test_limit_offset():
    r = execute("SELECT id FROM employees ORDER BY id LIMIT 3 OFFSET 2", T)
    assert [x["id"] for x in r] == [3, 4, 5]
    assert execute("SELECT id FROM employees ORDER BY id LIMIT 0", T) == []
    assert execute("SELECT id FROM employees ORDER BY id LIMIT 5 OFFSET 100", T) == []


def test_arithmetic_unary_and_alias():
    r = execute(
        "SELECT name, salary + 10 AS bumped, salary * 2 AS doubled, -salary AS neg "
        "FROM employees WHERE salary IS NOT NULL AND dept = 'hr' ORDER BY name", T
    )
    assert r == [
        {"name": "Eve", "bumped": 80, "doubled": 140, "neg": -70},
        {"name": "Heidi", "bumped": 70, "doubled": 120, "neg": -60},
    ]


def test_order_by_alias_and_aggregate_not_selected():
    r = execute(
        "SELECT dept, COUNT(*) AS n FROM employees GROUP BY dept ORDER BY n DESC, dept ASC", T
    )
    assert r == [
        {"dept": "eng", "n": 3},
        {"dept": "sales", "n": 3},
        {"dept": "hr", "n": 2},
    ]
    r = execute(
        "SELECT dept FROM employees GROUP BY dept ORDER BY COUNT(*) DESC, dept ASC", T
    )
    assert r == [{"dept": "eng"}, {"dept": "sales"}, {"dept": "hr"}]


def test_missing_fields_are_null_and_string_escapes():
    r = execute("SELECT id, age, city FROM employees WHERE id = 8", T)
    assert r == [{"id": 8, "age": None, "city": None}]
    r = execute("SELECT 'it''s' AS s, 1.5 AS x, NULL AS n FROM employees WHERE id = 1", T)
    assert r == [{"s": "it's", "x": 1.5, "n": None}]


def test_case_insensitive_keywords_and_semicolon():
    r = execute("select id, name from employees where id = 1;", T)
    assert r == [{"id": 1, "name": "Alice"}]


def test_errors():
    bad_queries = [
        "",
        "SELECT FROM employees",
        "SELECT id FROM missing_table",
        "SELECT id FROM employees WHERE COUNT(*) > 1",
        "SELECT dept, COUNT(*) FROM employees GROUP BY dept HAVING id > 1",
        "SELECT name, COUNT(*) FROM employees",
        "SELECT dept AS x, id AS x FROM employees",
        "SELECT id FROM employees ORDER BY name + age",
        "SELECT id / 0 AS x FROM employees",
        "SELECT id FROM employees LIMIT -1",
        "SELECT id FROM employees WHERE name LIKE 5",
        "SELECT id FROM employees WHERE id > 'x'",
        "SELECT id FROM employees WHERE id = 1 extra",
        "SELECT id FROM employees GROUP BY dept, dept",
        "SELECT SUM(*) FROM employees",
    ]
    for q in bad_queries:
        with pytest.raises(QueryError):
            execute(q, T)
