---
sidebar_label: "03 · Memory of another"
mdx:
  format: md
---

# Lesson 03 — The address belongs to somebody else

> **Chapter 18** · **Phase 1** · **Estimated time**: 20 min

## 1. The watcher crashes

`write(1, 0x62d379522004, 10)` is correct, but nobody can work with it. Tomas wants to see the text. The address is there, so he prints it: `printf("%s\n", (char *)regs.rsi);`

```text
Segmentation fault (core dumped)
```

The program that crashed is not the door program. It is his own tracer.

## 2. The same number, another place

You know the reason from Chapter 15. An address has a meaning only inside one process. At 0x62d379522004 the tracee has `door open`. The tracer has nothing there at all. In a worse case it has something of its own there, and prints a wrong text without any error.

So the tracer needs a way to say: "this address, but in **that** process". Only the kernel can do this, because it has the page tables of both.

## 3. Asking for foreign memory

Linux offers several ways. `ptrace` itself has `PTRACE_PEEKDATA`. It fetches 8 bytes per call. For a text of 4,000 bytes that is 500 calls.

The other way is made for larger pieces: **`process_vm_readv`**, from `<sys/uio.h>`. You describe two places, each with an address and a length. This example fetches one number of 8 bytes:

```c
long value;
struct iovec here  = {&value, sizeof value};           /* in my memory */
struct iovec there = {(void *)regs.rsp, sizeof value}; /* in the tracee */
ssize_t got = process_vm_readv(pid, &here, 1, &there, 1, 0);
```

The answer is the number of bytes, or -1. It works like `read`: **less than you asked for is possible.** Memory consists of pages of 4,096 bytes. If your piece reaches into a page that does not exist, the kernel copies up to the border.

Now you can fetch bytes. The harder question is **how many**. System calls know three answers:

| Kind | Example | Where does it end? |
| --- | --- | --- |
| A name | `openat` | At the first 0 byte. Nobody tells you the length before. |
| Bytes for the kernel | `write` | Another value holds the number. A 0 in the middle is a normal byte. |
| Bytes from the kernel | `read` | The **answer** holds the number, not the size of the room. |

The third kind has a second secret: at the entry, the bytes are not there yet.

## 4. Two traps, step by step

**The end of the memory.** A name lies at the very end of a page: `edge` and its 0 byte are the last 5 bytes, and the next page does not exist. The tracer does not know the length, so it asks for 100 bytes. The measured result:

```text
at the name:            asked for 100, got 5
at the next page:       asked for 100, got -1, Bad address
```

Five bytes came, and the 0 is among them. The name is complete. A tracer that says "less than 100, so it failed" would show nothing for a correct name.

**The moment.** The program calls `read(0, room, 100)`, and somebody types `soup`:

```text
stop    room in the tracee                 answer
entry   00 00 00 00 00 00 00 00 …          -38, means nothing
exit    73 6f 75 70 0a 00 00 00 …          5
```

At the entry, only old content lies there. At the exit the answer is 5, so exactly 5 bytes are new: `soup` and the line end. The other 95 bytes are whatever was there before.

![The tracee has a page that ends with the five bytes of the word edge and its 0. The page after it does not exist. The tracer asks for 100 bytes and gets a copy of 5.](../figures/18-03-foreign-memory.svg "The kernel copies up to the border of the page. The 0 has arrived, so the name is complete.")

**When do you print?** The first part of the line can be printed at the entry, the rest at the exit. The real `strace` does it this way. If a program waits, the last line of the trace is half finished: `read(0, `. That is exactly the line that Tomas needs for the reader that stands still.

## 5. Trade-offs and misconceptions

- **Foreign bytes are not a text for your terminal.** They can contain anything, also the escape sequences that Chapter 14 is about. A line end in the data would cut your line in two. So a tracer writes special bytes in a visible form, such as `\n` or `\033`.
- **"I print all of it" makes the trace unreadable.** A copying tool can write 131,072 bytes with one call. `strace` shows 32 and then `...`. With `-s 200` you get more.
- **A trace contains secrets.** Passwords, keys and cards pass through `read` and `write`, and a trace shows them. Treat the file like the data itself: do not paste it into a chat, and delete it afterwards.
- **An address can simply be wrong.** The program passes 0 or nonsense, and the kernel answers `EFAULT`. The tracer must survive this. Showing the address is more honest than showing nothing.

**Limit.** The bytes that you read are those of this moment. In a program with several threads, another thread can change them between your look and the look of the kernel. Then the trace shows something that the kernel has never seen. For finding errors that is fine. As a guard that forbids certain file names, a tracer of this kind is not safe.

## 6. Knowledge Check

1. A program calls `write(1, p, 6)`, and at `p` lie the bytes `41 42 00 43 44 0a`. What does the tracer have to show? What does a tracer show that treats the bytes as a name?
2. `read(3, room, 4096)` answers -1 with `EBADF`. Which bytes of `room` should the tracer show, and why?
3. A name of 10 letters begins 6 bytes before the end of a page. The next page exists. The tracer fetches only up to the border, and then stops. What does it have, and what must it do?

## 7. Micro-exercise

You can try the borders without a second process, because `process_vm_readv` also accepts your own PID. Get two pages with `mmap(NULL, 8192, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0)`, and give the second one back with `munmap(p + 4096, 4096)`. Then ask for these pieces, and print the answer each time: 100 bytes at `p`, 100 bytes at `p + 4000`, 100 bytes at `p + 4096`, and 1 byte at address 16. Predict the four answers first. A good answer is a table with four predictions and four results, and one sentence that says why your own program does not crash in the last two cases, although `p[4096]` would crash it.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a system call you have not seen here, with its manual page. You say which of its values can be printed at the entry, which only at the exit, and what limits their length. If you wanted to show 100 bytes after `read` because the room has 100, count again how many the kernel has written.
