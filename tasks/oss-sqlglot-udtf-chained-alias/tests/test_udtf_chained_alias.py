import sqlglot
from sqlglot.optimizer.canonicalize_internal_names import canonicalize_internal_names
from sqlglot.optimizer.qualify import qualify

SCHEMA = {"t": {"id": "INT64", "arr": "ARRAY<INT64>"}}


def _canon(sql: str) -> str:
    expr = qualify(sqlglot.parse_one(sql, read="bigquery"), dialect="bigquery", schema=SCHEMA)
    return canonicalize_internal_names(expr).sql(dialect="bigquery")


def test_chained_unnest_both_aliases_canonical():
    sql = "SELECT e.id FROM t AS e, UNNEST(e.arr) AS x, UNNEST(e.arr) AS y WHERE x = y"
    assert _canon(sql) == (
        "SELECT `_t0`.`id` AS `id` FROM `_t0` AS `_t0` "
        "CROSS JOIN UNNEST(`_t0`.`arr`) AS `_c0` "
        "CROSS JOIN UNNEST(`_t0`.`arr`) AS `_c1` "
        "WHERE `_c0` = `_c1`"
    )


def test_chained_unnest_no_user_alias_survives():
    sql = "SELECT e.id FROM t AS e, UNNEST(e.arr) AS x, UNNEST(e.arr) AS y WHERE x = y"
    out = _canon(sql)
    assert "AS `x`" not in out
    assert "AS `y`" not in out


def test_single_unnest_is_canonicalized_once():
    sql = "SELECT e.id FROM t AS e, UNNEST(e.arr) AS x WHERE x = 1"
    assert _canon(sql) == (
        "SELECT `_t0`.`id` AS `id` FROM `_t0` AS `_t0` "
        "CROSS JOIN UNNEST(`_t0`.`arr`) AS `_c0` "
        "WHERE `_c0` = 1"
    )


def test_query_without_unnest_is_unchanged_by_chain_fix():
    sql = "SELECT e.id FROM t AS e WHERE e.id = 1"
    assert _canon(sql) == "SELECT `_t0`.`id` AS `id` FROM `_t0` AS `_t0` WHERE `_t0`.`id` = 1"


def test_three_chained_unnests_all_canonical():
    sql = (
        "SELECT e.id FROM t AS e, UNNEST(e.arr) AS x, UNNEST(e.arr) AS y, "
        "UNNEST(e.arr) AS z WHERE x = y AND y = z"
    )
    out = _canon(sql)
    assert "`x`" not in out and "`y`" not in out and "`z`" not in out
    assert "AS `_c0`" in out and "AS `_c1`" in out and "AS `_c2`" in out
    assert "WHERE `_c0` = `_c1` AND `_c1` = `_c2`" in out
