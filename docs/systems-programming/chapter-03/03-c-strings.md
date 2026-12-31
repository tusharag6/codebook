---
sidebar_label: "03 · C strings"
mdx:
  format: md
---

# Lesson 03 — Welcome, LeonhardPIN 4417

> **Chapter 03** · **Phase 1** · **Estimated time**: 25 min

## 1. The display that knew too much

At the door of a laboratory, a display greets everybody by name. For Mia it says "Welcome, Mia". Today Leonhard holds a card to the reader, and the display says "Welcome, LeonhardPIN 4417". The number is the secret code of the room. Nobody wrote a line that prints it. Leonhard's name has one letter too many, although all eight letters were stored correctly.

## 2. How does a function know where a text ends?

Lesson 02 left one question open: a function gets only an address, and somebody must tell it the length. For text, C chose another way. It puts a mark at the end.

A **C string** is a row of `char` that ends with a byte of value 0. In code this byte is written `'\0'`. It is not the digit `'0'`, which has the value 48. Every function that works with strings walks along the bytes until it meets this zero. If there is none, it walks on, through whatever lies behind.

## 3. Room for the letters, and one more

```c
char name[8] = "Mia";
```

```text
position    0    1    2    3    4    5    6    7
content     M    i    a    \0   \0   \0   \0   \0
```

The array has 8 bytes. The string has 3 letters. These are two different things:

- `sizeof name` is 8. It is the room.
- `strlen(name)` is 3. It is the number of bytes before the zero. `strlen` counts each time you call it.

A text of 8 letters needs 9 bytes. The laboratory's display had 8, and this program shows what happened:

```c
char pin[] = "PIN 4417";
char name[8];
strncpy(name, "Leonhard", 8);
printf("Welcome, %s\n", name);
```

`strncpy` copies at most 8 bytes here. All 8 are letters, so there is no zero. `printf` prints them and walks on into the neighbour, which happens to be `pin`.

![The first row shows the name Leonhard filling all eight boxes of name, directly followed by the boxes of pin with P, I, N, space, 4, 4, 1, 7 and a zero. printf runs from the first box to that zero. The second row shows Mia with a zero after three letters.](../figures/03-03-string.svg "printf stops at the first zero. It does not know that one variable ends and another begins.")

**Text in quotes.** When you write `"open"` in a program, the compiler stores five bytes: four letters and the zero. There are two ways to use it:

- `char a[] = "open";` makes an array of 5 bytes and copies the text into it. You may change it.
- `const char *p = "open";` makes a pointer to the compiler's own copy. You may read it, but not change it.

## 4. Copy without running over

The safe tool for building a text is `snprintf`. It works like `printf`, but writes into an array. You tell it the size, and it always leaves a zero at the end:

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char name[8] = "Mia";
    printf("%zu letters in %zu bytes\n", strlen(name), sizeof name);

    int needed = snprintf(name, sizeof name, "%s", "Leonhard");
    printf("stored: %s, needed: %d\n", name, needed);
    return 0;
}
```

```text
3 letters in 8 bytes
stored: Leonhar, needed: 8
```

The hole `%zu` is for sizes. Their type is called `size_t`, a number without a sign. `snprintf` returns how long the text **would** have been. If this number is not smaller than the size of the array, something was cut off. The program must then decide what to do. Silently printing "Leonhar" is a bug too, only a quieter one.

**Reading a line.** `fgets(line, sizeof line, stdin)` reads until the end of a line, but never more than fits. It keeps the `\n`, and it returns `NULL` at the end of the input. With an array of 8 bytes and the input `Mia`, `Leonhard`, `Ida`, the last one without a line end:

```text
4 [Mia
]
7 [Leonhar]
2 [d
]
3 [Ida]
```

The long line came in two pieces. How can a program notice that? A piece that ends with `\n` is complete. If the `\n` is missing, the line was too long, or it was the last line of a file that does not end with `\n`.

## 5. Trade-offs and misconceptions

One byte at the end is cheap and works for any length. But finding the length means walking along the whole text, and a forgotten zero leads into foreign memory. Newer languages store the length instead.

- **`strncpy` is not "the safe `strcpy`".** The name suggests it. If the text is too long, it leaves out the zero. `strcpy` does not know the size at all.
- **`gets` must never be used.** It has no way to know how much room there is. It was removed from C in 2011.
- **An empty string is not `NULL`.** `""` is an address where a zero lies. `NULL` is no address at all, and `strlen(NULL)` crashes.
- **`strlen` in the head of a loop can be expensive.** `for (i = 0; i < strlen(s); i++)` counts the whole text for each character.

**Limit.** A string cannot contain a zero byte. For photos and other raw bytes, carry the length yourself, as your `xxd` did. And remember Chapter 02: `strlen("è")` is 2.

## 6. Knowledge Check

1. How many bytes does each need, and what does `strlen` give: `"door-07"`, `""`, `"été"`?
2. `char code[4] = "AB"; code[2] = 'C'; printf("%s", code);` — what is printed? Then somebody adds `code[3] = 'D';`. What can be printed now?
3. The function `void keep(char *to, const char *from) { snprintf(to, sizeof to, "%s", from); }` works for some texts and cuts others. How large is `sizeof to`, and what must the function receive in addition?

## 7. Micro-exercise

Write a program that reads lines with `fgets` into an array of 16 bytes. For each piece print its length and `complete`, `cut` or `last line without end`. Feed it with a short line, a line of exactly 15 letters, a line of 40 letters, an empty line and an end without `\n`: use `printf` in the shell. A good answer predicts the number of pieces first. It also says which two of the three cases look the same until you try to read again.

## 8. Feedback and correction

Send the program, your predictions and answers with `READY`. The instructor will name a text and an array size and ask what lies in each byte. If you got a wrong byte count, write the text in boxes, with the zero in a box of its own.
