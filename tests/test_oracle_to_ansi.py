"""Tests for Oracle → ANSI / PostgreSQL conversions."""

from sql_to_ansi.core import convert, diff_rules_applied


def test_nvl_to_coalesce():
    sql = "SELECT NVL(name, 'unknown') FROM customers"
    expected = "SELECT COALESCE(name, 'unknown') FROM customers"
    assert convert(sql) == expected


def test_nvl_case_insensitive():
    assert convert("select nvl(x, 0) from t") == "select COALESCE(x, 0) from t"


def test_sysdate():
    sql = "SELECT * FROM orders WHERE created_at > SYSDATE - 7"
    expected = "SELECT * FROM orders WHERE created_at > CURRENT_TIMESTAMP - 7"
    assert convert(sql) == expected


def test_systimestamp():
    assert convert("SELECT SYSTIMESTAMP") == "SELECT CURRENT_TIMESTAMP"


def test_oracle_hint_removed():
    sql = "SELECT /*+ INDEX(t idx_t_x) */ x FROM t"
    out = convert(sql)
    assert "/*+" not in out
    assert "INDEX" not in out
    assert "SELECT  x FROM t" in out


def test_oracle_hint_multiline():
    sql = "SELECT /*+\n  PARALLEL(8)\n  USE_HASH(a b)\n*/ a.* FROM a JOIN b ON a.id = b.id"
    out = convert(sql)
    assert "PARALLEL" not in out
    assert "USE_HASH" not in out


def test_combined():
    sql = "SELECT /*+ INDEX(t) */ NVL(t.name, 'x') FROM t WHERE t.dt > SYSDATE"
    out = convert(sql)
    assert "/*+" not in out
    assert "NVL" not in out
    assert "SYSDATE" not in out
    assert "COALESCE" in out
    assert "CURRENT_TIMESTAMP" in out


def test_postgres_target_drops_dual():
    sql = "SELECT 1 FROM DUAL"
    out = convert(sql, dialect_from="oracle", dialect_to="postgres")
    assert "DUAL" not in out
    assert "SELECT 1" in out


def test_ansi_target_keeps_dual():
    sql = "SELECT 1 FROM DUAL"
    out = convert(sql, dialect_from="oracle", dialect_to="ansi")
    assert "DUAL" in out


def test_diff_rules_applied():
    sql = "SELECT NVL(x, 0), SYSDATE FROM t"
    rules = diff_rules_applied(sql)
    assert "nvl_to_coalesce" in rules
    assert "sysdate_to_current_timestamp" in rules


def test_no_rules_apply_to_clean_sql():
    sql = "SELECT id, name FROM customers WHERE active = 1"
    rules = diff_rules_applied(sql)
    assert rules == []
    assert convert(sql) == sql


def test_idempotent():
    sql = "SELECT NVL(x, 0) FROM DUAL"
    once = convert(sql, "oracle", "postgres")
    twice = convert(once, "oracle", "postgres")
    assert once == twice
