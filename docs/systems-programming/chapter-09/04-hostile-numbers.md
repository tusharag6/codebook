---
sidebar_label: "04 · Hostile numbers"
mdx:
  format: md
---

# Lesson 04 — Never believe a length

> **Chapter 09** · **Phase 1** · **Estimated time**: 20 min

## 1. The archive with 8 gigabytes

A new file from the supplier has 1 KB. Tomas's import takes all the memory of `web-03` and is killed. In his code:

```c
char *content = malloc(header.size);
memset(content, 0, header.size);
```

The header says `77777777777`. In base 10 these eleven digits are 8,589,934,591 bytes, and `memset` fills them all. The checksum is correct. The file behind it has 512 bytes.

"The supplier made a mistake," says Tomas. Ines asks: "And if it was not a mistake?"

## 2. Data that gives orders

Look at what the size does. It decides how much memory you take, how far you jump and how often a loop runs. **The file controls your program.** As long as you write the file yourself, that is comfortable. If it comes from outside, a stranger holds the steering wheel.

There is a line between your program and everything that comes in: files, network, command line, a name in a folder. It is called a **trust boundary**. What crosses it is a claim, not a fact. It becomes a fact only through a check.

The checksum from Lesson 03 does not help. It was calculated by the same person who chose the wrong size.

## 3. Four questions for each field

**Is it well formed?** A number field may contain octal digits, spaces and zeros. What about `0000019`? What about `-1`? A reader that stops at the first strange sign gets 1 for the first one, and thinks that everything is fine. Refuse what is not in the description.

**Does it end?** A field has a fixed length. A name of 100 bytes has no 0, and a number can fill its field to the last byte as well. Your loop needs both conditions: the end of the digits, and the end of the field.

**Does it fit into my type?** The largest size does not fit into an `int`:

```text
long size:    8589934591
int size:     -1
```

And −1 is dangerous, because it passes a check such as `if (size < 1000)`. If it is then used as a `size_t`, it becomes the largest number that exists. You know this from Chapter 02. So choose the type for the largest number that the field **can** hold, not for the one you expect. Eleven octal digits need 33 bits.

**Does it fit the rest?** A size of 8 GB may be correct, even normal. But then 8 GB must follow. The number and the file must agree. You can only find out by reading, or by comparing with the length of the file.

![A size from a header passes four gates: only octal digits, inside its field, fits the type, and the file really has so many bytes. Beside each gate stands an example, and what goes wrong without this gate.](../figures/09-04-gates.svg "The four gates come before the number is used for the first time.")

And there is a principle that saves most of the work: **take only as much as you need at this moment.** If you copy the content in blocks of 512 bytes, a wrong size costs you nothing. The memory does not depend on the claim. After one block the file ends, and you report it.

## 4. Text can be hostile too

A name is only bytes. In the test data there is an archive with a file called `a`, newline, `b`, and then the byte 27 and `[31m`. For a terminal, this last part is an order: "write in red from now on". Other orders of this kind delete the screen, change the title of the window or hide what was printed before.

If your `-tf` prints the name as it is, the archive speaks directly to the user's terminal. And a program that reads your list line by line sees two files. The real `tar` prints such bytes as numbers:

```text
a\nb\033[31mred
```

Your tool prints a `?` for each byte below 32 and for 127. The general rule: **data must never become part of a language without translation.** For a terminal, a shell command, a web page or a database query, it is the same mistake with different names.

## 5. Trade-offs and misconceptions

- **"Nobody would do that to us."** Broken disks and half transfers do it without any intention. The same checks help against both.
- **"I check at the end whether the result makes sense."** Then the damage has happened. Check before the first use: before `malloc`, before the jump, before the array index.
- **"I accept as much as possible, then users are happy."** For the import, a refused file is a message in the morning. An accepted wrong file is wrong doors. But do not refuse what the description allows, or what every real `tar` writes. Spaces in front of a number are such a case.
- **"My tests cover it."** You test what you can imagine. For everything else, let the computer do it.

**That is called fuzzing.** A program changes the input at random, thousands of times, and watches whether yours crashes. In 2014 a researcher gave a fuzzer a file with the word `hello` and a program for JPEG pictures. After some hours it had found out by itself how to build valid pictures. With the sanitizers from Chapter 01, each forbidden access becomes a crash that can be seen. The Experiment of this Chapter does this with your `tar`, in a very simple form.

**An archive can also be correct and hostile.** 42 KB of a `zip` can unpack to several gigabytes, because the content is pressed together extremely well. No field is wrong. Against that only a limit helps that you choose yourself: so many bytes, so many files, so much time.

**Limit.** In languages such as JavaScript or Rust, a wrong length does not overwrite foreign memory. The program throws an error or stops. But 8 GB of memory, endless loops and hostile names exist there as well.

## 6. Knowledge Check

1. A colleague checks `if (offset + size > file_length) refuse();` with 32-bit numbers without a sign. `offset` is 1,000. For which `size` does the check say "fine", although it is wrong? Write the check so that this cannot happen.
2. For each case, name the question that it is about, and say whether a correct reader refuses the archive: a size `00000000019`; a size of 8 GB in a file of 1 KB; a mode field with eight digits and no 0 behind them.
3. A program shows uploaded file names on a web page, and a user has a file called `<b>x</b>.png`. Which sentence of this Lesson is broken, and where must the repair be: when receiving the name or when showing it? Give a reason.

## 7. Micro-exercise

Write a function that reads an octal field with a length and returns whether it was good, with the value through a pointer. First write a table with at least eight fields and the expected answers, among them: an empty field, only spaces, a full field without an end, a `9`, a minus, digits with a space behind them, and the largest number with 12 digits. Then write the function and test it with the table. A good answer has the table **before** the code, and one line in which your first version was wrong. You need this function in Task 1.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will add a ninth field, and you say what your function answers. If your function has no parameter for the length, ask yourself how it can know where the field ends.
