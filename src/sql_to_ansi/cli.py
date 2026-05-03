"""Command-line interface for sql-to-ansi."""

import argparse
import pathlib
import sys

from sql_to_ansi import __version__
from sql_to_ansi.core import convert, diff_rules_applied


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="sql-to-ansi",
        description="Convert SQL between dialects (Oracle/T-SQL → ANSI/PostgreSQL).",
    )
    p.add_argument("--version", action="version", version=f"sql-to-ansi {__version__}")

    sub = p.add_subparsers(dest="cmd", required=True)

    conv = sub.add_parser("convert", help="Convert one or more SQL files.")
    conv.add_argument("path", help="File or directory.")
    conv.add_argument("--from", dest="dialect_from", default="oracle",
                      choices=["oracle", "tsql"], help="Source dialect.")
    conv.add_argument("--to", dest="dialect_to", default="ansi",
                      choices=["ansi", "postgres"], help="Target dialect.")
    conv.add_argument("--recursive", "-r", action="store_true",
                      help="Walk directory recursively (only with directory path).")
    conv.add_argument("--dry-run", action="store_true",
                      help="Print what rules would apply, don't write files.")
    conv.add_argument("--suffix", default=".converted.sql",
                      help="Suffix for output files (default: .converted.sql).")
    conv.add_argument("--stdout", action="store_true",
                      help="Print converted SQL to stdout instead of writing to file.")
    return p


def _iter_sql_files(path: pathlib.Path, recursive: bool):
    if path.is_file():
        yield path
        return
    if not path.is_dir():
        return
    pattern = "**/*.sql" if recursive else "*.sql"
    yield from path.glob(pattern)


def _convert_one(file: pathlib.Path, dialect_from: str, dialect_to: str,
                 dry_run: bool, suffix: str, to_stdout: bool) -> int:
    sql = file.read_text(encoding="utf-8")
    if dry_run:
        applied = diff_rules_applied(sql, dialect_from, dialect_to)
        if applied:
            print(f"{file}: would apply {len(applied)} rule(s): {', '.join(applied)}")
        else:
            print(f"{file}: no rules apply")
        return 0
    result = convert(sql, dialect_from, dialect_to)
    if to_stdout:
        sys.stdout.write(result)
        if not result.endswith("\n"):
            sys.stdout.write("\n")
        return 0
    out_path = file.with_suffix(suffix)
    out_path.write_text(result, encoding="utf-8")
    print(f"{file} → {out_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "convert":
        path = pathlib.Path(args.path)
        if not path.exists():
            print(f"path not found: {path}", file=sys.stderr)
            return 2
        files = list(_iter_sql_files(path, args.recursive))
        if not files:
            print(f"no .sql files found in {path}", file=sys.stderr)
            return 1
        for f in files:
            _convert_one(f, args.dialect_from, args.dialect_to,
                         args.dry_run, args.suffix, args.stdout)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
