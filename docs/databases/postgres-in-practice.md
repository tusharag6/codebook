---
sidebar_position: 2
---
# PostgreSQL in Practice

## Indexes

```sql
CREATE INDEX orders_user_id_idx ON orders (user_id);

EXPLAIN ANALYZE SELECT * FROM orders WHERE user_id = 1;
```

- `PRIMARY KEY` and `UNIQUE` create indexes by themselves. **Foreign keys don't**.
- `Seq Scan` reads the whole table; `Index Scan` uses an index. On a tiny table a `Seq Scan` is the right choice.
- `EXPLAIN ANALYZE` really **runs** the query. Be careful with `UPDATE` and `DELETE`.

## Transactions

```sql
BEGIN;
UPDATE wallets SET balance = balance - 100 WHERE id = 1 AND balance >= 100;
UPDATE wallets SET balance = balance + 100 WHERE id = 2;
-- COMMIT only if EACH update changed one row, otherwise ROLLBACK
COMMIT;
```

**ACID**: Atomic, Consistent, Isolated, Durable. A transaction does not know that an update matching **no rows** is a mistake. Your code must check **both** updates and roll back, or money is lost or created.

## Calling it from Node.js

```bash
npm install pg
```

```js
import pg from "pg";

const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

// $1, $2 send values separately from the SQL: this stops SQL injection
const { rows } = await pool.query("SELECT id, name FROM users WHERE email = $1", [email]);
```

> [!CAUTION]
> Never build SQL with string joining or template literals from user input.

A transaction must use **one** connection from the pool:

```js
// a negative amount would reverse the transfer and skip the balance check
if (!Number.isInteger(amount) || amount <= 0) throw new Error("Invalid amount");

const client = await pool.connect();
let broken; // set if the connection can't be reused
try {
  await client.query("BEGIN");
  const debit = await client.query(
    "UPDATE wallets SET balance = balance - $1 WHERE id = $2 AND balance >= $1",
    [amount, fromId]
  );
  if (debit.rowCount !== 1) throw new Error("Insufficient balance");

  const credit = await client.query("UPDATE wallets SET balance = balance + $1 WHERE id = $2", [amount, toId]);
  if (credit.rowCount !== 1) throw new Error("Receiver not found");

  await client.query("COMMIT");
} catch (error) {
  // a failed ROLLBACK must not hide the original error
  await client.query("ROLLBACK").catch((e) => (broken = e));
  throw error;
} finally {
  client.release(broken); // passing an error discards the connection
}
```

## Migrations

Change the schema with numbered SQL files kept in Git (with a tool such as `node-pg-migrate`, Drizzle or Prisma), not by hand on the server.

## SQL or MongoDB?

| Choose SQL when | Choose a document database when |
| :--- | :--- |
| Data is related and queried many ways | Data is read and written as whole documents |
| You need constraints and multi-row transactions | The shape varies between records |

When unsure, PostgreSQL is a safe default.
