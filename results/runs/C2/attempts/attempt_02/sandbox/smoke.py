
from solution import execute

T = {"t": [
    {"id": 1, "dept": "a", "x": 10},
    {"id": 2, "dept": "a", "x": 20},
    {"id": 3, "dept": "b", "x": None},
]}
assert execute(
    "SELECT dept, COUNT(*) AS n, SUM(x) AS s FROM t GROUP BY dept ORDER BY dept", T
) == [{"dept": "a", "n": 2, "s": 30}, {"dept": "b", "n": 1, "s": None}]
assert execute("SELECT id FROM t WHERE x IS NULL", T) == [{"id": 3}]
print("smoke C2 ok")
