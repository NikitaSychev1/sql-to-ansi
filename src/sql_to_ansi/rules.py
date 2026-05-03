"""Rewrite rules for SQL dialect conversion.

Each rule is a (pattern, replacement, dialect_from, dialect_to, description).
Order matters: earlier rules are applied first.
"""

import re
from dataclasses import dataclass


@dataclass
class Rule:
    name: str
    pattern: re.Pattern
    replacement: str
    dialect_from: str
    dialect_to: str
    description: str


ORACLE_HINT = Rule(
    name="oracle_hint_comment",
    pattern=re.compile(r"/\*\+[^*]*\*/", re.DOTALL),
    replacement="",
    dialect_from="oracle",
    dialect_to="ansi",
    description="Remove Oracle optimizer hint comments /*+ ... */",
)


NVL_TO_COALESCE = Rule(
    name="nvl_to_coalesce",
    pattern=re.compile(r"\bNVL\s*\(", re.IGNORECASE),
    replacement="COALESCE(",
    dialect_from="oracle",
    dialect_to="ansi",
    description="NVL(x, y) → COALESCE(x, y)",
)


SYSDATE_TO_CURRENT_TIMESTAMP = Rule(
    name="sysdate_to_current_timestamp",
    pattern=re.compile(r"\bSYSDATE\b", re.IGNORECASE),
    replacement="CURRENT_TIMESTAMP",
    dialect_from="oracle",
    dialect_to="ansi",
    description="SYSDATE → CURRENT_TIMESTAMP",
)


SYSTIMESTAMP_TO_CURRENT_TIMESTAMP = Rule(
    name="systimestamp_to_current_timestamp",
    pattern=re.compile(r"\bSYSTIMESTAMP\b", re.IGNORECASE),
    replacement="CURRENT_TIMESTAMP",
    dialect_from="oracle",
    dialect_to="ansi",
    description="SYSTIMESTAMP → CURRENT_TIMESTAMP",
)


DUAL_TO_NOTHING = Rule(
    name="dual_to_nothing",
    pattern=re.compile(r"\s+FROM\s+DUAL\b", re.IGNORECASE),
    replacement="",
    dialect_from="oracle",
    dialect_to="postgres",
    description="Remove FROM DUAL (PostgreSQL allows SELECT without FROM)",
)


GETDATE_TO_CURRENT_TIMESTAMP = Rule(
    name="getdate_to_current_timestamp",
    pattern=re.compile(r"\bGETDATE\s*\(\s*\)", re.IGNORECASE),
    replacement="CURRENT_TIMESTAMP",
    dialect_from="tsql",
    dialect_to="ansi",
    description="GETDATE() → CURRENT_TIMESTAMP",
)


ISNULL_TO_COALESCE = Rule(
    name="isnull_to_coalesce",
    pattern=re.compile(r"\bISNULL\s*\(", re.IGNORECASE),
    replacement="COALESCE(",
    dialect_from="tsql",
    dialect_to="ansi",
    description="ISNULL(x, y) → COALESCE(x, y)",
)


# Registry of all rules by source dialect.
RULES_BY_DIALECT: dict[str, list[Rule]] = {
    "oracle": [
        ORACLE_HINT,
        NVL_TO_COALESCE,
        SYSDATE_TO_CURRENT_TIMESTAMP,
        SYSTIMESTAMP_TO_CURRENT_TIMESTAMP,
    ],
    "tsql": [
        GETDATE_TO_CURRENT_TIMESTAMP,
        ISNULL_TO_COALESCE,
    ],
}

# Postgres-specific extras on top of ANSI rules.
POSTGRES_EXTRAS: list[Rule] = [DUAL_TO_NOTHING]


def get_rules(dialect_from: str, dialect_to: str) -> list[Rule]:
    """Return rules to apply for a given dialect transition."""
    base = RULES_BY_DIALECT.get(dialect_from.lower(), [])
    if dialect_to.lower() == "postgres" and dialect_from.lower() == "oracle":
        return base + POSTGRES_EXTRAS
    return base
