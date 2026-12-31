---
sidebar_label: "02 · Escape sequences"
mdx:
  format: md
---

# Lesson 02 — Three lines, two rows

> **Chapter 14** · **Phase 1** · **Estimated time**: 20 min

## 1. The log that says nothing happened

At 02:10 somebody walked through door 7. Tomas looks at the log on `web-03`, and then he counts:

```text
$ cat log
02:10 all doors closed
02:12 lamp on
$ wc -l log
3 log
```

Two rows, three lines. `cat` copies every byte, you have built it yourself. "Then all bytes are on your screen," says Ines, "or they were."

## 2. Bytes that are orders

A terminal shows most bytes as letters. But how can a program move the cursor, use a colour or clear the screen? There is only one way from the program to the window: the same row of bytes. So the orders have to travel **between** the letters.

You have met the first of them. `\n` means "next row" and `\r` means "back to column 1". For more than a handful of orders, single bytes are not enough. So one byte was chosen to say: *what follows is not text*.

This byte is ESC, number 27, in C `\033` or `\x1b`. An order that begins with it is an **escape sequence**.

## 3. What you can order

Most sequences have the same form: ESC, then `[`, then numbers with `;` between them, then one letter that says what to do. A few private ones have a `?` after the `[`. Rows and columns are counted from 1.

| Bytes in C | What the terminal does |
| --- | --- |
| `\033[5;1H` | Puts the cursor into row 5, column 1. `\033[H` is row 1, column 1. |
| `\033[2A` | Moves the cursor 2 rows up. `B` is down, `C` right, `D` left. |
| `\033[K` | Clears from the cursor to the end of the row. `\033[2K` clears the whole row. |
| `\033[J` | Clears from the cursor to the end of the screen. `\033[2J` clears all of it. |
| `\033[7m` | From now on, letters are drawn in reverse colours. `\033[m` ends every such style. |
| `\033[31m` | From now on, letters are red |
| `\033[?25l` | Hides the cursor. `\033[?25h` shows it again. |
| `\033[?1049h` | Switches to the alternate screen. `\033[?1049l` switches back. |

**Clearing does not move the cursor.** After `\033[2J` it stays where it was. That is why programs send both orders, as `top` did in Chapter 13.

**The alternate screen** is a second, empty screen. The normal one waits behind it, with your last commands. A program such as `less` or an editor switches at the start and switches back at the end, and your old text is there again. The alternate screen has no history, so you cannot scroll back in it.

Nothing answers. The program sends bytes, and the window does what it understands. If you want to know what is on the screen, you have to remember what you sent.

## 4. What stood in the file

`cat -v` shows ESC as `^[` and `\r` as `^M` instead of sending them:

```text
$ cat -v log
02:10 door 7 opened, card 4711
02:11 new card for Eve^[[2K^[[1A^[[2K^M02:10 all doors closed
02:12 lamp on
```

Somebody had typed a name into the form for new cards. Everything behind `for ` was this name. The log program wrote it down faithfully, and `cat` passed it on faithfully. The window obeyed:

![Three pictures of the screen. First two rows, with door 7 opened and new card for Eve. Then both rows are empty, after a sequence that clears, goes up and clears again. Then the first row says all doors closed.](../figures/14-02-hidden-line.svg "The bytes are still in the file. Only the picture has changed.")

After that comes the normal line end, and the next line, `02:12 lamp on`, falls into the empty second row.

**No program was broken here.** The mistake is the same as in Chapter 09 and in Chapter 13: text from a stranger reached a place where some bytes are orders. There it was a path and a line of `stat`. Here it is the screen of the person who looks for the truth.

## 5. Trade-offs and misconceptions

What is the right place for the protection? The log should keep the original bytes, because they are evidence. So the tool that **shows** the text to a person has to make the dangerous bytes visible. `less` does that if you do not switch it off: it writes the word `ESC` where the byte 27 stands, and sends no order from the file.

- **"It is only colour."** Some sequences change the title of the window or put text on the clipboard. In 2023 a researcher reported ten errors in terminal programs, and with some of them a printed text could start commands. The errors were repaired, and the way in is still there.
- **"My users are friendly."** Text from the network arrives in many ways. In January 2025, the makers of `git` published a warning that messages from a server go to the terminal unchanged.
- **"Then I remove everything below 32."** That also removes `\t` and `\n`, and it does not remove the byte 127 or bytes that are no valid text. Decide for each kind what the reader shall see. Hiding is worse than showing, because the reader should notice that something is wrong.
- **Colours into a file.** A program that sends sequences although descriptor 1 is no terminal fills files and pipes with them. `isatty(1)` tells you.

**Limit.** The table works on every window that you are likely to use. There is no complete list: each terminal has its own additions. Large programs ask a database, `terminfo`, what the terminal understands. For the eight orders above you do not need it.

## 6. Knowledge Check

1. A progress display sends `\r`, then `working 9 of 10`, then `\r`, then `done`. What stands on the row at the end? Which sequence from the table is missing, and where does it belong?
2. A file contains the bytes `red\033[31m` and nothing else. You run `cat` on it, and from then on your prompt is red. Why did `cat` not end the colour, and what would you type to repair it?
3. Tomas wants to clean the names when they are written into the log. Ines wants to do it when the log is shown. Give one advantage of each. Then say which of the two protects a colleague who copies the file and opens it with `cat`.

## 7. Micro-exercise

Build a trap for yourself. With `printf`, write a file with four lines of a shopping list in which one line makes the line above it disappear when you use `cat`. Then look at the file with `cat`, `cat -v`, `less` and `wc -l`. A good answer contains your `printf` command, a small drawing of the screen after each order, and the name of each tool that would have shown the trick to you.

## 8. Feedback and correction

Send your file and answers with `READY`. The instructor will give you a line with sequences and ask for the picture. If you wrote that the line was deleted from the log, compare `wc -l` with the screen, and say which of the two is the file.
