---
sidebar_label: "04 · Rows and columns"
mdx:
  format: md
---

# Lesson 04 — Where are the first two lines?

> **Chapter 14** · **Phase 1** · **Estimated time**: 20 min

## 1. A page that does not fit

Ines's window has 24 rows and 80 columns. Tomas's pager shows 23 lines of the file and then a status line. 23 + 1 = 24, so everything fits. With most files that is right. With the list of visitors, the first two lines of the page are missing, on every page. The program has printed them.

Two of the 23 lines on that page are 100 characters long.

## 2. A line is not a row

A **line** is a piece of the file that ends at `\n`. A **row** is a piece of the screen. The window has no idea of lines. When a row is full and another letter comes, it goes on in the next row. This is called **wrapping**.

So a line of 100 characters needs 2 rows of 80 columns. Count again:

```text
21 short lines        21 rows
 2 lines of 100        4 rows
status                 1 row
total                 26 rows, and the window has 24
```

What happens when the last row is full and more text comes? The terminal moves everything up by one row, and the top row is gone. This happened twice.

A full-screen program must therefore know **before** it prints how many rows each line will take. The window does not tell it afterwards.

## 3. Three things to count

**How large is the window?** The kernel keeps the size for each terminal, and a program asks for it. `ioctl` is a system call for questions that only one kind of device understands:

```c
struct winsize size;
if (ioctl(1, TIOCGWINSZ, &size) == 0)
    printf("%d rows, %d columns\n", size.ws_row, size.ws_col);
```

Both numbers can be 0, if nobody has told the kernel. Then programs assume 24 and 80, the size of the VT100, an old terminal that many others copied.

**How many columns does a character need?** This is the second mistake that waits for you, because bytes, characters and columns are three different counts:

| Text | Bytes | Code points | Columns |
| --- | ---: | ---: | ---: |
| `door` | 4 | 4 | 4 |
| `Käse` | 5 | 4 | 4 |
| `門` | 3 | 1 | 2 |
| `é`, written as `e` and a mark | 3 | 2 | 1 |

![Cells of the screen above the bytes of the file. Käse fills four cells and has five bytes. The character for gate fills one double cell and has three bytes. The letter e with a mark fills one cell and has three bytes.](../figures/14-04-widths.svg "The number of bytes says nothing about the width.")

A code point is the number of a character, from Chapter 02. Two functions of the C library do the work. `mbrtowc` reads the bytes of one character and finds its code point. `wcwidth` says how many columns it needs: 0, 1, 2, or -1 if there is no answer, for example for ESC.

```c
setlocale(LC_CTYPE, "C.UTF-8");              // once at the start: text is UTF-8
const char *word = "門 7";
wchar_t point;
mbstate_t state = {0};
size_t used = mbrtowc(&point, word, strlen(word), &state);
printf("%zu bytes, %d columns\n", used, wcwidth(point));     // 3 bytes, 2 columns
```

You need `<locale.h>`, `<wchar.h>`, and `#define _GNU_SOURCE` first. If the bytes are no valid character, `mbrtowc` returns a huge number: `(size_t)-1` for an invalid byte, `(size_t)-2` if the text ends in the middle.

**How wide is a tab?** It has no width. It goes to the next column that is a multiple of 8. After `ab`, that is 6 columns, and after `abcdefg` it is 1.

## 4. The window changes its size

Ines pulls the window from 80 to 40 columns while she is reading. Every long line now needs more rows. What the program has calculated is wrong from this moment on.

The kernel then sends **SIGWINCH** to the programs in the foreground. By default this signal does nothing. A program that wants to know installs a handler, and from Chapter 12 you know what a handler should do: set a flag and return.

```text
poll(…, -1)                       waits for a key
         SIGWINCH                 the handler sets `resized`
poll returns -1, errno EINTR      the loop sees the flag
ioctl(1, TIOCGWINSZ, …)           40 columns
cut the text into rows again
draw everything
```

`poll` is never continued automatically after a handler, whatever flags you used for the handler. Here that is exactly what you want. Between looking at the flag and calling `poll` is the small gap that you know from Chapter 12. `ppoll` closes it: it is `poll` with one more value, the signals that stay blocked during the wait.

**Which row is now at the top?** Row 30 of the old width is not row 30 of the new one. What stays the same is the text. Remember the first **byte** that the reader saw, and look for the row that contains it.

**Drawing.** The simplest way is to send the whole screen again after each key: clear, all rows, status. Put everything into one buffer and send it with one `write`. If you send each row by itself, the window can show a half-drawn screen between two of them. That is flicker.

## 5. Trade-offs and misconceptions

Must each long line be wrapped? A program can also cut it at the edge and scroll sideways. Wrapping shows everything. Cutting keeps tables readable and hides the end. `less -S` cuts.

- **"`strlen` gives the width."** It gives bytes.
- **"`printf("%-10s", name)` makes a column."** It also counts bytes. A table with `Käse` in it is one column too narrow in this row.
- **"The last column is a trap."** When the last column of a row has been filled, most terminals wait. Only the next letter goes to a new row. So you may fill a row completely, and a `\n` directly after it does not make an empty row.
- **Control bytes have no width of their own.** If you show ESC as `^[`, it needs 2 columns. Count what you print, not what is in the file.

**Limit.** `wcwidth` looks at one code point. Some pictures are made of several: the farmer 🧑‍🌾 has three code points, and `wcwidth` gives 2 + 0 + 2 = 4 columns. Some terminals draw it in 2. Then the program and the window disagree about the place of the cursor, and nothing in the bytes tells you which one is right.

## 6. Knowledge Check

1. A window has 40 columns. Four lines have 0, 40, 41 and 100 ordinary letters. How many rows do they need together? Show the count for each line.
2. `printf("%-10s|", name)` is used with `Müller` and with `門田`. In which column does the `|` land in each case? Calculate with bytes first and then with columns.
3. Tomas remembers "row 30 is at the top" and keeps this number when the window becomes half as wide. Describe what Ines sees when she makes the window narrower. In which kind of file would nobody notice the mistake?

## 7. Micro-exercise

Write a program of about 15 lines that prints the size of the window and then waits for SIGWINCH, again and again, with `pause()`. Start it and change the size of the window with the mouse. After that, run it as `./size | cat`, once with descriptor 1 in the `ioctl` and once with descriptor 2. A good answer contains three printed sizes, the result of both runs through the pipe, and an explanation of which descriptor leads to the terminal in each of them.

## 8. Feedback and correction

Send your program and answers with `READY`. The instructor will give you a line with a tab, a wide character and a mark, and ask for its columns. If you counted 24 rows in section 1, write the row number beside each of the 23 lines until you reach the bottom of the window.
