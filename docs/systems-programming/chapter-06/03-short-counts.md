---
sidebar_label: "03 · Short counts"
mdx:
  format: md
---

# Lesson 03 — Half a photo, sometimes

> **Chapter 06** · **Phase 1** · **Estimated time**: 20 min

## 1. It works on my file

Tomas has written a tool that measures the size of a camera's photo. It has room for 200,000 bytes and reads the photo with one call. With a file it works every time. Then Ines puts it at the end of a pipeline. The same photo has 40,896 bytes now. Ines runs the line again: 15,985. And again: 40,896. "It rolls dice," says Tomas.

## 2. Did the kernel break its promise?

```c
ssize_t n = read(0, photo, sizeof photo);
printf("%zd bytes\n", n);
```

```text
$ ./once < photo.jpg
150000 bytes
$ head -c 150000 photo.jpg | ./once
40896 bytes
$ head -c 150000 photo.jpg | ./once
15985 bytes
```

This is a **measured result**. The photo has 150,000 bytes. Nothing was lost: the rest was still in the pipe when `once` ended.

The manual never promised more. `man 2 read` says that `read` tries to read **up to** `count` bytes, and that a smaller number is not an error. The result is the most important part of the call. `ssize_t` is a whole number with a sign, and `%zd` prints it.

## 3. Why would the kernel give less?

A pipe is a small buffer in the kernel, usually 65,536 bytes. The writer fills it and the reader empties it, both at their own speed. When you ask for 200,000 bytes and 40,896 are there, the kernel has two choices. It can let you wait for the rest, or give you what it has. It gives you what it has. For a program such as `tail -f door.log | grep refused` that is exactly right. You want to see a line now, and not when the buffer is full.

If nothing at all is there, `read` waits. It returns 0 only when nothing is there **and** nobody can write any more. So there are three kinds of answers, and they mean three different things:

| Answer | Meaning | What you do |
| --- | --- | --- |
| More than 0 | That many bytes, perhaps fewer than you asked for | Use them, ask again |
| 0 | The end. Nothing more will come. | Stop |
| -1 | It did not work. `errno` has the reason. | Report it |

![Two bars for the same photo of 150,000 bytes. In the first run one read delivered 40,896 bytes, in the second 15,985. The rest of each bar is marked as still to come.](../figures/06-03-short-read.svg "The size of the first piece is chance. The total is not.")

**Writing has the same rule.** `write` returns how many bytes it took. On a file on your disk that is nearly always everything. It can be less if the disk is almost full. We allowed a program only 4,096 bytes for a file and wrote 3,000 bytes three times:

```text
write gave 3000 (Success)
write gave 1096 (Success)
write gave -1 (File too large)
```

The second call wrote a part and did not call it an error. Only the next one says what is wrong. Whoever checks for -1 alone does not notice that 1,904 bytes are missing.

## 4. Ask again

The repair for reading is the loop you know from `getchar`, only with larger pieces:

```c
char block[1000];
ssize_t n;
while ((n = read(0, block, sizeof block)) > 0)
    printf("read gave %zd bytes\n", n);
printf("read gave %zd, the end\n", n);
```

We sent it two short texts with a pause between them, and then 1,500 bytes at once:

```text
read gave 7 bytes
read gave 6 bytes
read gave 1000 bytes
read gave 500 bytes
read gave 0, the end
```

Only the first `n` bytes of `block` are new. Behind them lies the old content of the last round. And there is no zero at the end: these are bytes, not a string.

For writing, you must keep count yourself. Suppose that you want to write 10 bytes from the address `p`, and the kernel takes them in three pieces:

```text
call 1    from p,      10 bytes left    answer 4
call 2    from p + 4,   6 bytes left    answer 1
call 3    from p + 5,   5 bytes left    answer 5
```

In Task 1 you turn this table into a function. Every later tool will use it.

**One special reason.** While a program waits in `read` or `write`, a **signal** can arrive, a kind of tap on the shoulder. You meet signals in Chapter 12. The call may then end with -1 and the reason `EINTR`, "interrupted", before it has moved a single byte. That is not a failure. You simply repeat the call.

## 5. Trade-offs and misconceptions

The C library hides all this. `fread` and `fgets` ask again by themselves, and for a text file they are comfortable. But they wait, and they keep bytes back. A tool that passes on data at once needs the calls themselves.

- **"It works with a file, so it is right" is the trap of this Lesson.** Test each reading tool with a slow pipe: `(printf 'one'; sleep 1; printf 'two\n') | ./tool`.
- **"One `write` arrives as one `read`" is wrong.** The kernel keeps bytes, not messages. Two writes can arrive together, and one can arrive in two parts.
- **A short answer is not the end.** Only 0 is. A loop that stops at `n < sizeof block` loses the rest.
- **`read` does not stop at a line end** in a file or a pipe. On a terminal it does, because the terminal hands over one line at a time.

**Limit.** How large the pieces are depends on the speed of both programs, the size of the pipe and chance. Your numbers will differ from ours, and that is the point.

## 6. Knowledge Check

1. A tool reads with room for 4,096 bytes and gets the answers 4096, 4096, 812, 4096, 100, 0. How many bytes had the input? Which of these answers would have led a careless program to stop too early?
2. A program contains `write(1, text, strlen(text));` and nothing else around it. In which situation does it lose data without any message? How would you provoke that on your computer?
3. Somebody reads into `char line[100]` and then prints it with `printf("%s", line)`. Name two mistakes, and the smallest repair for each.

## 7. Micro-exercise

Write the loop from section 4 with room for 16 bytes, and let it print the number and the bytes of each answer. Feed it with a file, with `(printf 'one'; sleep 1; printf 'two\n')`, and from the keyboard, where **Ctrl+D** at the start of a line means "the end". Predict the numbers before each run. A good answer lists prediction and result for all three. It also explains what Ctrl+D does if you press it **after** some letters, and why the program does not end then.

## 8. Feedback and correction

Send your predictions, the runs and your answers with `READY`. The instructor will give you a list of answers and ask for the content of the block after each. If you treat a small number as the end anywhere, say which of the three rows of the table you mixed up.
