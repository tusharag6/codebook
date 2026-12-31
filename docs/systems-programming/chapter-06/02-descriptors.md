---
sidebar_label: "02 · Descriptors"
mdx:
  format: md
---

# Lesson 02 — Request number 1,022

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. Fine for three hours

On `web-03`, a small program answers requests for the menu of a canteen. Each morning at ten it stops working. The last line in its log is `menu.txt: Too many open files`. "Too many?" asks Tomas. "It is one file, and it has 11 bytes." The program opens it for each request, reads it and answers. Every single answer was right, up to request number 1,021.

## 2. Why does opening leave something behind?

To read a file, the kernel must first find it through its path and check the permissions. It would be a waste to do that again for every piece you read. So you do it once. The kernel writes down that the file is open and where you are in it, and gives you a number for this note.

A note needs memory in the kernel. Somebody has to say when it is no longer needed.

## 3. A number for an open file

The number is called a **file descriptor**. Four system calls do most of the work:

| Call | What it does | Result |
| --- | --- | --- |
| `open(path, flags)` | Finds the file and makes the note | A descriptor, or -1 |
| `read(fd, block, size)` | Copies up to `size` bytes from the file into your memory | How many bytes, 0 at the end, or -1 |
| `write(fd, block, size)` | Copies up to `size` bytes from your memory into the file | How many bytes, or -1 |
| `close(fd)` | Gives the note back | 0, or -1 |

`open` stands in `<fcntl.h>`, the others in `<unistd.h>`. The simplest flag is `O_RDONLY`, "for reading only".

Each program has its own table of descriptors. The descriptor is only the position in it. When a program starts, the first three places are usually taken: 0 for standard input, 1 for standard output and 2 for standard error. That is where the numbers from Chapter 00 come from. A new file always gets the **lowest free** number.

**The position belongs to the note, not to the file.** The kernel remembers how far you have read. The next `read` continues there. So nobody has to say "give me bytes 4 to 7".

![A table with the places 0 to 4. The places 0, 1 and 2 lead to the terminal. Place 3 leads to a note in the kernel with position 4, place 4 to another note with position 2. Both notes point into the same file, at different bytes.](../figures/06-02-descriptors.svg "Two numbers, two notes, two positions, one file.")

## 4. Two notes for one file

`menu.txt` contains `soup`, a line end, `bread` and another line end:

```c
int a = open("menu.txt", O_RDONLY);
int b = open("menu.txt", O_RDONLY);
char x[5] = "", y[5] = "";
read(a, x, 4);
read(b, y, 2);
printf("a = %d, b = %d, x = %s, y = %s\n", a, b, x, y);
close(a);
int c = open("nosuch.txt", O_RDONLY);
int d = open("menu.txt", O_RDONLY);
printf("c = %d, d = %d\n", c, d);
```

```text
a = 3, b = 4, x = soup, y = so
c = -1, d = 3
```

Both start at the beginning, because each has its own position. After `close(a)` the place 3 is free, and `d` gets it. The failed `open` took no place.

Now you can explain the canteen. The program never called `close`. The limit on that server is 1,024 descriptors per program, three of them were taken at the start, and 1,021 were left. Our copy of the program, with the same limit, said:

```text
request 1022: menu.txt: Too many open files
```

`ulimit -n` shows the limit of your shell. On this Ubuntu it is 10,240. While a program runs, you can look at its table from outside. The kernel shows it as a folder, `/proc/` plus the number of the program plus `/fd`. For the program itself there is the short name `self`:

```text
$ ls -l /proc/self/fd < menu.txt
0 -> /home/you/play/menu.txt
1 -> /dev/pts/0
2 -> /dev/pts/0
3 -> /proc/447/fd
```

The columns before the numbers were left out. Number 1 and 2 are your terminal. Number 3 is the folder that `ls` has just opened for this list.

## 5. Trade-offs and misconceptions

A small number instead of the whole path is quick, and it has a second advantage. Between two calls somebody may rename the file or put another one in its place. Your descriptor still leads to the file that you opened and checked.

- **"The program ends, so why close?" has the same answer as for `free`.** The kernel closes everything at the end. A tool that opens one file will not notice. A program that runs for weeks will.
- **A higher limit does not repair a leak.** It moves the failure from ten o'clock to the evening.
- **`FILE *` is not a descriptor.** `fopen` belongs to the C library. It calls `open`, keeps the descriptor in a block of its own and adds a buffer. Do not mix the two on one file.
- **0 is a valid descriptor.** The check is `fd < 0`, not `if (!fd)`.

**The same tools for everything.** A descriptor can stand for a file, a terminal, a pipe or a connection over the network. `read` and `write` work on all of them. This is why `cat` can sit in the middle of a pipeline without knowing it.

**Limit.** The same calls do not always behave in the same way. A file has an end that you can know in advance. A pipe or a terminal does not, and the next Lesson shows what follows from that.

## 6. Knowledge Check

1. A program opens `a`, `b` and `c` one after the other, closes `b`, and opens `d` and `e`. Which numbers do they get? What does `open` return if somebody had closed standard input before the start?
2. You read 10 bytes with `read(a, …)`, and then 10 bytes with `read(b, …)`, where `b` was opened separately on the same file. Then 10 more with `a`. Which bytes of the file did you get each time?
3. How can you find out, without the source code, that a running program forgets to close its files? Name what you look at, and what you expect to see after ten minutes.

## 7. Micro-exercise

Write a program that opens the same file again and again without closing it, and stops with a message at the first failure. Predict the number for your shell from `ulimit -n`. Then start it with a smaller limit: `bash -c 'ulimit -n 20; ./yourprogram'`. Repair it with one line, and let it run 100,000 times. A good answer shows the prediction, both counts and an explanation of the difference to the limit. As proof, add the output of `strace -c` for the repaired version with 100 rounds.

## 8. Feedback and correction

Send your program, the counts and your answers with `READY`. The instructor will give you a sequence of `open` and `close` and ask for the next number. If you expected new numbers to grow for ever, look at the output of section 4 again: what did `d` get?
