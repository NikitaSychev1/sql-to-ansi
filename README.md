# sql-to-ansi

[![Tests](https://github.com/NikitaSychev1/sql-to-ansi/actions/workflows/test.yml/badge.svg)](https://github.com/NikitaSychev1/sql-to-ansi/actions)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

CLI-конвертер SQL-диалектов (**Oracle / T-SQL**) в **ANSI SQL / PostgreSQL**.

Решает повторяющуюся задачу банковских миграций Oracle → PostgreSQL/Greenplum
и унификации запросов между MS SQL и PG, когда нужно прогнать сотни файлов
без ручной правки каждого.

## Зачем

В крупных DWH часто нужно перенести логику из Oracle в Postgres/Greenplum
или унифицировать SQL под Trino. Ручная конвертация требует пройти по
десяткам файлов и заменить:

- `NVL` → `COALESCE`
- `SYSDATE` / `SYSTIMESTAMP` → `CURRENT_TIMESTAMP`
- `(+)` outer join → `LEFT JOIN`  *(в roadmap, см. ниже)*
- `DECODE` → `CASE WHEN`  *(в roadmap)*
- `CONNECT BY` → recursive CTE  *(в roadmap)*
- hint-комменты `/*+ ... */` → удалить
- `FROM DUAL` → пусто (для Postgres)
- `ISNULL` / `GETDATE()` → `COALESCE` / `CURRENT_TIMESTAMP` (T-SQL)

`sql-to-ansi` делает это пакетно: 200 файлов миграции за минуту.

## Установка

Из исходников (репозиторий клонирован локально):

```bash
git clone https://github.com/NikitaSychev1/sql-to-ansi
cd sql-to-ansi
pip install -e .
```

PyPI-релиз планируется после стабилизации API (см. Roadmap).

## Быстрый старт

```bash
# одиночный файл — результат рядом, query.converted.sql
sql-to-ansi convert query.sql --from oracle --to ansi

# вывод в stdout (для пайпов)
sql-to-ansi convert query.sql --from oracle --to postgres --stdout

# батч директории
sql-to-ansi convert ./migrations/ --from oracle --to postgres --recursive

# dry-run: показать какие правила сработают, без записи
sql-to-ansi convert query.sql --from oracle --to ansi --dry-run

# свой суффикс
sql-to-ansi convert query.sql --suffix .pg.sql
```

## Поддерживаемые диалекты

| From       | To          | Status   |
|------------|-------------|----------|
| Oracle     | ANSI        | alpha    |
| Oracle     | PostgreSQL  | alpha    |
| T-SQL      | ANSI        | alpha    |
| T-SQL      | PostgreSQL  | planned  |
| PL/pgSQL   | ANSI        | planned  |

## Примеры

### Oracle → ANSI

**До:**
```sql
SELECT /*+ INDEX(c idx_customer_name) */
       NVL(c.name, 'unknown') AS name,
       SYSDATE AS asof
FROM customers c
WHERE c.created_at > SYSDATE - 30;
```

**После:**
```sql
SELECT 
       COALESCE(c.name, 'unknown') AS name,
       CURRENT_TIMESTAMP AS asof
FROM customers c
WHERE c.created_at > CURRENT_TIMESTAMP - 30;
```

### Oracle → PostgreSQL

**До:**
```sql
SELECT NVL(x, 0) FROM DUAL;
```

**После:**
```sql
SELECT COALESCE(x, 0);
```

### T-SQL → ANSI

**До:**
```sql
SELECT ISNULL(name, 'x'), GETDATE() FROM t;
```

**После:**
```sql
SELECT COALESCE(name, 'x'), CURRENT_TIMESTAMP FROM t;
```

## Архитектура

Простой rule-engine. Каждое правило — это:
- regex-паттерн
- замена
- метаданные (имя, описание, диалект from/to)

```
input.sql → [rule1.sub, rule2.sub, ...] → output.sql
```

Правила — в `src/sql_to_ansi/rules.py`. Добавить новое правило = добавить
один объект `Rule` в `RULES_BY_DIALECT[dialect]`.

Подход сознательно простой: сложная грамматика SQL парсится через AST
(`sqlparse`, `sqlglot`) и поддерживается уже зрелыми проектами — здесь
важнее **скорость прогона батча и предсказуемость диффа**, а не покрытие
всех edge-cases. Если правило неоднозначное (`(+)` outer join), оно идёт
в roadmap, а не в продакшен.

## Roadmap

- [x] v0.1: Oracle → ANSI / PostgreSQL базовые правила (NVL, SYSDATE, hints, DUAL)
- [x] v0.1: T-SQL → ANSI (ISNULL, GETDATE)
- [ ] v0.2: `(+)` outer join → `LEFT JOIN` (sqlparse-based)
- [ ] v0.2: `DECODE(x, a, b, c, d, e)` → `CASE WHEN`
- [ ] v0.3: `CONNECT BY` → recursive CTE
- [ ] v0.3: Greenplum-таргет (`DISTRIBUTED BY`)
- [ ] v0.4: Trino-таргет
- [ ] v0.5: PyPI-релиз

## Разработка

```bash
git clone https://github.com/NikitaSychev1/sql-to-ansi
cd sql-to-ansi
pip install -e ".[dev]"
pytest                                  # все тесты
pytest --cov=sql_to_ansi --cov-report=html
ruff check src/ tests/                  # линтер
```

## Контрибьюции

PR welcome. Особенно полезны: новые правила трансформации (с тестами!),
edge-cases в существующих правилах, поддержка новых диалектов.

Стиль: каждое правило — отдельный объект `Rule` в `rules.py`, минимум
2-3 теста на rule. Idempotency-тест обязателен (двойной прогон не должен
ничего менять).

## Лицензия

[MIT](LICENSE)

## Автор

Никита Сычёв — Senior Data Engineer, банковский DWH.
[GitHub](https://github.com/NikitaSychev1)
