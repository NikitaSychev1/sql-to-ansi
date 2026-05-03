"""Core conversion logic — applies rewrite rules to SQL text."""

from sql_to_ansi.rules import get_rules


def convert(sql: str, dialect_from: str = "oracle", dialect_to: str = "ansi") -> str:
    """Convert SQL from one dialect to another.

    Args:
        sql: source SQL text
        dialect_from: source dialect ('oracle', 'tsql', 'plpgsql')
        dialect_to: target dialect ('ansi', 'postgres')

    Returns:
        converted SQL text
    """
    rules = get_rules(dialect_from, dialect_to)
    result = sql
    for rule in rules:
        result = rule.pattern.sub(rule.replacement, result)
    return result


def diff_rules_applied(sql: str, dialect_from: str = "oracle", dialect_to: str = "ansi") -> list[str]:
    """Return names of rules that actually matched in the input.

    Useful for --dry-run mode to show what would change.
    """
    rules = get_rules(dialect_from, dialect_to)
    applied = []
    for rule in rules:
        if rule.pattern.search(sql):
            applied.append(rule.name)
    return applied
