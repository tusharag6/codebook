---
sidebar_position: 1
---
# SQL Basics

A **relational database** stores data in **tables** of rows and columns, with a fixed **schema**. **SQL** is the language for working with it. We use **PostgreSQL**.

See also the System Design lesson [Ask and change a table with SQL](../system-design/chapter-12/04-ask-and-change-a-table-with-sql.md).

## Creating tables

```sql
CREATE TABLE users (
  id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name       TEXT NOT NULL,
  email      TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE orders (
  id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  drink   TEXT NOT NULL,
  price   NUMERIC(8, 2) NOT NULL CHECK (price > 0)
);
```

| Constraint | Guarantees |
| :--- | :--- |
| `PRIMARY KEY` | Unique id for each row |
| `REFERENCES` (foreign key) | The other row exists |
| `NOT NULL` | A value is required |
| `UNIQUE` | No duplicates |
| `CHECK` | A condition holds |

`REFERENCES`, `UNIQUE` and `CHECK` let `NULL` through, so add `NOT NULL` when a value is required.

Use `NUMERIC` for money, not floating point.

## Insert, select, update, delete

```sql
INSERT INTO users (name, email) VALUES
  ('Tushar', 't@example.com'),
  ('Asha', 'a@example.com');

INSERT INTO orders (user_id, drink, price) VALUES
  (1, 'chai', 20),
  (1, 'coffee', 40);

SELECT name, email FROM users WHERE name ILIKE 't%' ORDER BY name LIMIT 10;

UPDATE orders SET price = 25 WHERE id = 1 RETURNING *;

DELETE FROM orders WHERE id = 2;
```

> [!CAUTION]
> `UPDATE` or `DELETE` without `WHERE` changes **every row**.

## Joins

A join combines rows from two tables.

```sql
-- INNER JOIN: only users that have orders
SELECT u.name, o.drink
FROM users u
JOIN orders o ON o.user_id = u.id;

-- LEFT JOIN: every user, with NULL where there is no order
SELECT u.name, o.drink
FROM users u
LEFT JOIN orders o ON o.user_id = u.id;
```

## Grouping

```sql
SELECT u.name, COUNT(o.id) AS orders, COALESCE(SUM(o.price), 0) AS total
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id, u.name
HAVING COUNT(o.id) >= 1
ORDER BY total DESC;
```

- `WHERE` filters rows **before** grouping, `HAVING` filters groups after.
- `NULL` means "unknown". Test with `IS NULL`, never `= NULL`.

## Normalisation, in one line

Store each fact **once**. An order keeps `user_id`, not a copy of the user's email.
