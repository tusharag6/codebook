---
sidebar_label: "04 · Ask and change a table with SQL"
mdx:
  format: md
---

# Lesson 04 — Ask and change a table with SQL

> **Chapter 12** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

A colleague corrects the stock of one lamp by hand and types `UPDATE products SET on_hand = 12;`. The database answers `UPDATE 3200`. They close the window. Now every product has 12 in stock.

The database did what the statement said. The reply even told them how many rows had changed.

## 2. Why the database speaks its own language

You could read a whole table into your program and search it there. **SQL** lets you describe the rows you want, and the database finds or changes them where they are stored.

SQL stands for Structured Query Language. You say what you want, not how to walk through the data. A **query** is a statement that asks for rows.

Practise on a bike workshop. Start a throwaway database in PowerShell and open `psql`, the PostgreSQL command line. Wait about 10 seconds between the two commands. If the second one cannot connect, run it again.

```powershell
docker run --name sql-practice --rm -d -e POSTGRES_PASSWORD=practice postgres:17-alpine
docker exec -it sql-practice psql -U postgres
```

The first command starts PostgreSQL in a container, a packaged program that Docker runs and can throw away. `postgres:17-alpine` names the packaged PostgreSQL 17 to run, and `-e POSTGRES_PASSWORD=practice` sets the password it requires on first start. `--name sql-practice` names the container, so the second command can find it. `--rm` deletes it when it stops and `-d` keeps it running in the background. The second command opens `psql` inside that container. `-it` connects your keyboard to it, and `-U postgres` chooses the user name.

Every statement ends with a semicolon. If the prompt changes to `postgres-#`, the statement is unfinished, so type the missing `;`. Text goes in single quotes.

## 3. Tables with rules

```sql
CREATE TABLE workshops (
  code text PRIMARY KEY,
  seats integer NOT NULL CHECK (seats >= 0),
  opened_on date NOT NULL DEFAULT current_date
);
CREATE TABLE bookings (
  workshop text NOT NULL REFERENCES workshops (code),
  guest text NOT NULL,
  bikes integer NOT NULL CHECK (bikes BETWEEN 1 AND 5),
  UNIQUE (workshop, guest)
);
INSERT INTO workshops (code, seats) VALUES ('oslo', 4), ('bergen', 6);
INSERT INTO bookings VALUES ('oslo', 'kim', 2), ('oslo', 'lee', 1);
INSERT INTO bookings VALUES ('oslo', 'kim', 1);
```

`text`, `integer` and `date` are **column types**: they say what kind of value a column may hold. In `INSERT 0 2`, the last number is how many rows were added. The 0 before it is an old field you can ignore.

```text
CREATE TABLE
CREATE TABLE
INSERT 0 2
INSERT 0 2
ERROR:  duplicate key value violates unique constraint "bookings_workshop_guest_key"
DETAIL:  Key (workshop, guest)=(oslo, kim) already exists.
```

The last `INSERT` fails on purpose. A **constraint** is a rule that the database checks on every write. `PRIMARY KEY` means unique and never missing. `NOT NULL` forbids a missing value, which SQL calls **NULL**. An empty text `''` is still a value, so `NOT NULL` accepts it. `CHECK` tests a condition. `REFERENCES` requires a matching row in another table, and by default it also blocks deleting that row while it is in use. `UNIQUE (a, b)` allows each pair once. `DEFAULT` fills in a value you left out.

Read the two tables as a sentence. A workshop has a code and a number of seats that cannot be negative. A booking belongs to an existing workshop, names a guest, and brings between one and five bikes. The same guest cannot book the same workshop twice.

## 4. Ask, change, undo, combine

**Ask.** `SELECT` names the columns and `WHERE` keeps the matching rows.

```sql
SELECT seats FROM workshops WHERE code = 'oslo';
```

```text
 seats 
-------
     4
(1 row)
```

**Change.** `WHERE` also chooses the rows of an `UPDATE`.

```sql
UPDATE workshops SET seats = seats - 2 WHERE code = 'oslo' AND seats >= 2;
UPDATE workshops SET seats = seats - 9 WHERE code = 'oslo' AND seats >= 9;
```

```text
UPDATE 1
UPDATE 0
```

`SET seats = seats - 2` computes the new value from the value the row has now. `AND` means both conditions must hold. Think of `WHERE` as the answer to "which rows?". An `UPDATE` without it answers "all of them".

The number counts the rows the statement updated, even a row whose new value equals the old one. The second statement is not an error. It matched nothing, and only the 0 says so. In TypeScript you find this number in `rowCount`.

**Why the guard sits inside the statement.** `AND seats >= 2` makes the database check and change in one step. If your program instead read the number, checked it and then wrote, another program could change it in between. Lesson 05 shows what that costs.

**Undo.** Changes after `BEGIN` last only if you `COMMIT`.

```sql
BEGIN;
UPDATE workshops SET seats = seats - 1 WHERE code = 'oslo';
SELECT seats FROM workshops WHERE code = 'oslo';
ROLLBACK;
SELECT seats FROM workshops WHERE code = 'oslo';
```

The first `SELECT` shows 1. The one after `ROLLBACK` shows 2 again.

Inside your own transaction you see your own unfinished change. That is why the first `SELECT` shows 1. `ROLLBACK` throws the change away, as if the `UPDATE` had never run.

**Combine.** `JOIN … ON` pairs rows of two tables that fit the condition. `w` and `b` are short names for the tables.

```sql
SELECT w.code, w.seats, b.guest, b.bikes
FROM workshops w JOIN bookings b ON b.workshop = w.code;
```

The database tries to pair each workshop row with each booking row and keeps the pairs where `b.workshop = w.code` is true. That is a description of the result. The database normally finds the pairs in a much quicker way.

```text
 code | seats | guest | bikes 
------+-------+-------+-------
 oslo |     2 | kim   |     2
 oslo |     2 | lee   |     1
(2 rows)
```

Bergen has no booking, so it is missing. Oslo appears once for each booking.

![The workshops table has rows oslo and bergen. The bookings table has rows kim and lee, both for oslo. Lines connect oslo to both bookings. Bergen has no line.](../figures/12-04-join.svg "Each line becomes one row of the result. Two lines leave Oslo and none leaves Bergen.")

**Add up.** `sum` turns many rows into one. `GROUP BY` gives one row for each group.

```sql
SELECT workshop, sum(bikes) FROM bookings GROUP BY workshop;
SELECT sum(bikes) FROM bookings WHERE guest = 'mia';
```

```text
 workshop | sum 
----------+-----
 oslo     |   3
(1 row)

 sum 
-----
    
(1 row)
```

Mia has no booking. The sum over no rows is NULL, not 0. `coalesce(sum(bikes), 0)` replaces NULL with 0.

One more surprise waits in TypeScript. The PostgreSQL library for Node returns a `sum` as text, because it can be larger than a JavaScript number holds exactly. Kim's 2 arrives as `"2"`. When you know the value is small, put `::int` after the expression to receive a number.

## 5. Trade-offs and misconceptions

"No error means it worked" is the belief behind `UPDATE 0`. Read the count, in `psql` and in code.

"I can undo it afterwards" is true only inside a transaction. Before a change by hand, type `BEGIN`, make the change, read the count, and then choose `COMMIT` or `ROLLBACK`.

"The application already checks this" does not protect the table from a second application or a tired colleague. A constraint does. Its price is a small check on every write, and it can only express rules about stored values.

**If something goes wrong in `psql`.** After an error inside a transaction, PostgreSQL ignores further statements until you type `ROLLBACK`. Command names are not case sensitive, so `select` and `SELECT` are the same. Text inside quotes is: `'Oslo'` does not match `'oslo'`.

## 6. Knowledge Check

1. What should the colleague in the incident have typed first, and which line of output would have warned them?
2. Two rows describe Oslo in the joined result. A colleague adds up the `seats` column of that result to find all free seats. What do they get, and what are the two mistakes in it?
3. A program runs the last query of section 4 for one guest and computes `bikesBooked + 2`. What does it get for Kim, and what does the database send for Mia? Change the query so that your program receives a number for both.

## 7. Micro-exercise

Write down what you expect from these three statements. First, `SELECT guest, bikes FROM bookings WHERE workshop = 'oslo' ORDER BY bikes DESC LIMIT 1;`, which sorts from high to low and returns the first row only. Second, `UPDATE workshops SET seats = 0 WHERE code = 'paris';`. Third, `INSERT INTO bookings VALUES ('paris', 'mia', 1);`. Then run all three and compare. Leave with `\q` and remove the database with `docker stop sql-practice`.

## 8. Feedback and correction

Send your answers and the three predictions next to the real output with READY; the instructor checks that you can say which rows each statement touches before it runs and that you read the reply as part of the result.
