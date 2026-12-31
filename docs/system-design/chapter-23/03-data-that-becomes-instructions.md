---
sidebar_label: "03 · Data that becomes instructions"
mdx:
  format: md
---

# Lesson 03 — When data becomes an instruction

> **Chapter 23** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A buyer named O'Brien cannot search their returns. The page shows a database syntax error. A teammate wants to delete apostrophes from all input. The apostrophe is only the messenger. The search text is reaching the database as part of a command, and a less polite visitor could write the rest of that command.

A **command** here is the text that tells the database what to do. **Syntax** is the grammar of that text. A syntax error means that the database could not parse it.

## 2. Why cleaning input at the door fails

An apostrophe is normal in a surname, harmless in most page text and meaningful in a database command. No single list of "bad characters" can be right for every place the text will go. If you delete apostrophes, O'Brien becomes OBrien and the next dangerous character still gets through.

The same text is safe or dangerous according to who reads it next. That is why the protection belongs at the point where the text is handed over, and depends on the reader.

The checks from Lesson 01 decide whether a value makes sense for the business. This Lesson is about a different job. It keeps a value a value, whatever it contains. You need both.

## 3. Find the interpreter

An **interpreter** is any program that reads text and acts on it. A database reads **SQL**, the language of database queries. A browser reads HTML and scripts. **Injection** happens when someone's data is read as part of the instructions.

Think of a form letter that says "Dear ___". Writing "Sam" in the gap is data. If the clerk obeyed whatever was written in the gap, somebody could write "and send this person a refund".

The cure has the same shape everywhere. Keep the instructions and the data apart until the interpreter itself knows which is which. How you do that depends on the interpreter.

**For a database, send values separately.** Here is the broken way and the safe way for a table of parking permits.

```ts
// The plate becomes part of the command.
db.query("SELECT zone FROM permits WHERE plate = '" + plate + "'");

// The command has a gap. The plate travels beside it.
db.query("SELECT zone FROM permits WHERE plate = $1", [plate]);
```

With the plate `O'Brien`, the first form builds this text:

```sql
SELECT zone FROM permits WHERE plate = 'O'Brien'
```

The database reads `'O'` as a complete value and then meets `Brien`, which makes no sense. A visitor who types `' OR '1'='1` produces text that does make sense:

```sql
SELECT zone FROM permits WHERE plate = '' OR '1'='1'
```

The condition is now true for every row, so every permit comes back.

The second form is a **parameterized query**. PostgreSQL receives the text with `$1` in it and the value separately. The value can contain any character and stays a value. Table and column names cannot be parameters in PostgreSQL. If a visitor may choose a sort column, pick the name from a fixed list in your code.

`$1` is a placeholder for the first value in the list. A second value would be `$2`. Other database libraries write the placeholder differently, often as `?`.

![When strings are glued the command and the plate reach the database as one text. With a parameter the command travels with a gap called dollar 1 and the plate travels beside it.](../figures/23-03-two-channels.svg "Orange was typed by a visitor. Above, the database has to guess where the command ends. Below, it is told.")

**For a page, write characters the browser will show.** A **tag** is an HTML instruction written between `<` and `>`, such as `<b>` for bold text. The character `<` starts a tag. Writing `&lt;` instead makes the browser display `<`. Turning characters into their harmless written form is **output encoding**.

| Character | Written as |
| --- | --- |
| `<` | `&lt;` |
| `&` | `&amp;` |
| `"` | `&quot;` |
| `'` | `&#39;` |

Numbers work for all of them, so `&#60;` is another way to write `&lt;`.

When a page skips this step, one person's text can run as a script in another person's browser, with that person's access to the site. This is **cross-site scripting**, or XSS.

The browser cannot tell that the site did not write the script.

```text
stored review      <b>great</b>
written raw        the browser obeys the tag and shows bold text
written encoded    &lt;b&gt;great&lt;/b&gt;   the browser shows <b>great</b>
```

**Assumptions and limits.** Each defence protects one interpreter in one position. Encoding for page text is not enough inside script blocks, styles or some HTML attributes, which have rules of their own. A link address also needs a check that it starts with `http` or `https`, because `javascript:` survives the encoding. Parameterizing a query does nothing for the page that later prints the value.

**HTML attributes** are the named settings inside a tag, such as `href` in a link. An address beginning `javascript:` asks the browser to run code when somebody clicks it.

## 4. Follow one note to two interpreters

**Theoretical example.** A return note contains `O'Brien said <b>broken</b>`.

| Destination | What the code does | What the interpreter sees |
| --- | --- | --- |
| Database, glued string | `"... note = '" + note + "'"` | The text ends at `O`, and `Brien said` is read as SQL. Syntax error. |
| Database, parameter | `note = $1` with the note beside it | One value of 26 characters |
| Agent's page, raw | Inserts the note into the HTML | A bold tag that it obeys |
| Agent's page, encoded | Writes `&lt;b&gt;` for `<b>` | Text to display, including `<b>` |

Compare the two safe rows. The stored note is exactly what the buyer typed. Nothing was removed, and the apostrophe never had to be banned.

**Reading the table.** Rows one and three fail for the same reason: a value was pasted into text that something else will read as instructions. Rows two and four keep the two apart, each in the way that its own interpreter understands.

Look at when each defence runs. The database defence happens on the way into the database. The page defence happens on the way into the page, perhaps months later, in code written by another team. If you encode the note before storing it, the page looks right today. The same stored text then prints as `&lt;b&gt;` on a paper label.

## 5. Trade-offs and misconceptions

- **"We use a library that writes our SQL, so injection is impossible."** Such libraries usually pass values as parameters. Most also accept raw SQL text, and gluing strings there brings the problem back.
- **"The note comes from our own database, so it is safe to print."** Storage does not change who wrote it. A script saved in a note and shown to every agent is called stored XSS.
- **A second layer is still useful.** A **Content Security Policy** is a response header that tells the browser which scripts and other content the page may load or run. It blocks scripts written directly into the page unless you allow them. It takes work to maintain, and it does not repair the page.
- **Rich text is a real exception.** If buyers may use bold and links, encoding everything is wrong. Use a maintained library that keeps a short list of allowed tags.
- **Logs have readers too.** A line break inside a note can make one log entry look like two. Write logs in a format that encodes values, such as one JSON object per line. JSON writes a quote as `\"` and a line break as `\n`.

## 6. Knowledge Check

1. A form rejects apostrophes and every query is still built by gluing strings. Name one harm that remains and one new harm the rule created.
2. A developer encodes notes for HTML before saving them. The database, the agent page and a CSV export all use the saved text. Predict what each one gets and say what you would change.
3. A search runs `WHERE name LIKE $1` and passes the visitor's text with `%` added at both ends. In `LIKE`, `%` matches any run of characters. A visitor types just `%`. Is this SQL injection? Say what they get back and what you would change.
4. A review shows a pop-up box to everyone who opens the product page. Name the interpreter, the crossing where the defence was missing and one thing the author of that review could do that is worse than a pop-up.

## 7. Micro-exercise

Take the value `Tom & "Jerry" <3`. Write what must happen to it on the way into a database, into page text and into a log line. At each stop, name the interpreter and what the final reader should see.

## 8. Feedback and correction

Send your three destinations and answers with `READY`. The instructor will check that each defence sits next to its interpreter and that the original value survives unchanged.
