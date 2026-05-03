"""Tests for T-SQL → ANSI conversions."""

from sql_to_ansi.core import convert


def test_getdate():
    sql = "SELECT GETDATE()"
    assert convert(sql, dialect_from="tsql") == "SELECT CURRENT_TIMESTAMP"


def test_isnull():
    sql = "SELECT ISNULL(name, 'x') FROM t"
    assert convert(sql, dialect_from="tsql") == "SELECT COALESCE(name, 'x') FROM t"


def test_combined_tsql():
    sql = "SELECT ISNULL(name, 'x'), GETDATE() FROM t"
    out = convert(sql, dialect_from="tsql")
    assert "GETDATE" not in out
    assert "ISNULL" not in out
    assert "COALESCE" in out
    assert "CURRENT_TIMESTAMP" in out
