---
sidebar_label: "03 · Keys"
mdx:
  format: md
---

# Lesson 03 — The arrow that closed the program

> **Chapter 14** · **Phase 1** · **Estimated time**: 20 min

## 1. One key too much

Tomas's first program in raw mode shows the list of doors. `j` and `k` move the mark, and the key Esc ends it. Ines tries it. She presses the arrow down, as she would anywhere else. The program closes, and her prompt looks like this:

```text
$ [B
```

"I did not press Esc," she says. "And I did not type a bracket either."

## 2. A key is not a byte

A keyboard has more keys than there are letters. There is no letter for "arrow down". So the window has to describe this key with several bytes, and it uses the idea of the last Lesson in the other direction: ESC, then something that says which key.

You can see it. In line mode, `cat -v` shows the bytes of an arrow up as soon as you press Enter:

```text
$ cat -v
^[[A
^[[A
```

ESC is byte 27, and it is also the byte that the key Esc sends. Tomas's program read one byte, found 27 and ended. The rest, `[B`, was still in the terminal. The shell read it.

So two questions belong together: **where does a key end?** And: **does anything follow at all?**

## 3. The bytes of the keys

| Key | Bytes | In C |
| --- | --- | --- |
| `q` | 71 | `q` |
| Enter | 0d or 0a | `\r`, which the device usually turns into `\n` |
| Backspace | 7f, on some terminals 08 | `\177` |
| Ctrl+A to Ctrl+Z | 01 to 1a | The number of the letter in the alphabet |
| Arrows up, down, right, left | 1b 5b 41 to 1b 5b 44 | `\033[A` to `\033[D` |
| Page Up, Page Down | 1b 5b 35 7e, 1b 5b 36 7e | `\033[5~`, `\033[6~` |
| Delete | 1b 5b 33 7e | `\033[3~` |
| Ctrl+Arrow up | 1b 5b 31 3b 35 41 | `\033[1;5A` |

**Where does a sequence end?** You do not need a list of all keys for this. After `ESC [` comes any number of bytes from 20 to 3f. That range contains the digits and `;`. Then comes exactly one byte from 40 to 7e, for example a letter or `~`. With this byte the sequence is complete. So a program can read an unknown key **to its end** and ignore it. Without this rule the `3` and the `~` of the Delete key would arrive as if somebody had typed them.

**A second form.** A program can ask the terminal for another mode of the arrows, and then they come as `ESC O A`. Some programs switch it on and forget to switch it off. A careful reader knows both.

**The key Esc alone.** Here no rule about bytes helps. After a single 27, an arrow and the key Esc look exactly the same. The only difference is time. The window sends the three bytes of an arrow together. A person needs far longer for the next key.

So the program waits a short time. If something follows, it was a sequence. If not, it was Esc. The call `poll` from `<poll.h>` waits until a descriptor has something to read, or until the time is over. This program gives a person 5 seconds to stop a start:

```c
struct pollfd wait = {0, POLLIN, 0};    // descriptor 0, "is there something to read?"
int ready = poll(&wait, 1, 5000);       // 1 descriptor, at most 5000 ms
if (ready == 0) puts("nobody pressed a key, starting");
if (ready > 0) puts("stopped");         // now read will not wait
```

The answer is 0 after the time is over, and -1 for an error. A time of -1 waits without a limit.

## 4. Both cases on the clock

Suppose that the program waits up to 100 ms after a 27:

![Two rows on one time line. For the arrow, the bytes 1b, 5b and 41 arrive together at 0 ms and the decision is made at once. For the key Esc, 1b arrives alone, nothing else comes, and the decision is made at 100 ms.](../figures/14-03-escape.svg "Only the orange byte followed by silence costs time. An arrow is known at once.")

The wait costs nothing for arrows. Each press of Esc costs 100 ms.

`read` does not respect the borders of keys. That is the short read of Chapter 06 again, and its opposite. One `read` can return half a key. If somebody holds an arrow down, it can also return ten keys at once. So the bytes go into a small store. From its beginning you take one complete key after the other, and what is left waits for the next `read`.

## 5. Trade-offs and misconceptions

How long is "a short time"? There is no right number:

- **Too short**: on a slow or busy connection, the bytes of one arrow can arrive with a gap. Then the program sees Esc and two letters that nobody typed.
- **Too long**: each press of Esc feels slow.

The program `tmux` makes the time an option, `escape-time`. Its makers write that there is no guaranteed way to know, and that 0 is likely to be fine on the same computer and a larger value better on a slow network.

- **"Then I read three bytes for each key."** `q` has one, and Page Down has four. Your program would wait for two more bytes after `q`.
- **"An unknown key is an error."** People press keys by accident. Read it to the end and do nothing.
- **"Esc and then q" is not a sequence.** After ESC, only `[` or `O` begins one of the forms above. Some terminals send ESC and a letter for Alt with this letter. This Chapter treats it as two keys.

**Limit.** Some differences cannot be repaired by the reader. Ctrl+I and Tab are the same byte, 9. Newer terminals offer other ways to describe keys, which a program has to switch on. This Chapter uses the old way, which works everywhere.

## 6. Knowledge Check

1. One `read` returns `1b 5b 36 7e 1b 5b 42 71`. Which keys were pressed? Mark the last byte of each.
2. A program waits 50 ms. On a bad connection it receives `1b`, and 200 ms later `5b 41`. Esc means "delete the message", and letters are typed into the message. What does the user see after pressing arrow up once?
3. A colleague suggests: "After 27, look with a waiting time of 0 whether more is there." In which situation does this work well, and in which will it fail from time to time? Why is such a fault hard to find?

## 7. Micro-exercise

Find out what your own keyboard sends. Start `cat -v`, press one key and then Enter, for: the four arrows, Home, End, Delete, F1, F5, Shift+Tab and Ctrl+arrow left. Write the bytes into a table, and mark the byte that ends each sequence. A good answer contains one key that does not follow the form `ESC [ … final byte`, and a sentence on how a reader still finds its end. If two keys send the same, write that down too.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will give you a row of bytes with one unknown key in the middle and ask what is left in the store after each step. If you decided by the number of bytes in one `read`, take question 1 again and cut the row after its fifth byte.
