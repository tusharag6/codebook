---
sidebar_label: "03 · Hostile names"
mdx:
  format: md
---

# Lesson 03 — The program that says who its parent is

> **Chapter 13** · **Phase 1** · **Estimated time**: 20 min

## 1. A lie of thirteen bytes

Tomas has written a small guard for `web-04`. Every minute, it reads the state and the parent of each process. In the morning it reports:

```text
490: running, parent 1
```

But 490 does not run, it sleeps. And its parent is not 1, it is 469. The guard has read the right file and taken the third and the fourth word, exactly as the manual page says. Somebody has given a program a funny name.

## 2. A format with a hole

`/proc/PID/stat` is one line of text with fields and a space between them. For `sleep` it began like this:

```text
483 (sleep) S 469 469 469 34816 469 4194304 453 0 0 0 0 0 0 0 20 0 1 0 1289 …
```

Field 1 is the PID, field 2 the name in parentheses, field 3 the state from Lesson 02, field 4 the parent. The obvious way to read it is: cut at the spaces, take piece 3 and piece 4. This works until a program has a space in its file name.

A file name on Linux may contain every byte except `/` and 0. In Chapter 00, a space in a name was enough to lead `cut` to the wrong field. Here, too, the name is written into the line as it is.

## 3. Who writes which byte?

In Chapter 09 you drew a border: data from outside is not to be trusted until it is checked. Here the whole line comes from the kernel, and you can trust the kernel. But **inside** the line there is a piece that somebody else has chosen.

So ask for each part: who decides what stands here, and what can it contain?

- **Before the name**: only the PID, a space and `(`. All from the kernel, always the same form.
- **The name**: anything. Its length is limited. For normal processes, the kernel keeps 15 bytes and cuts off the rest. For its own workers it can print longer names.
- **After the name**: `)`, a space, one letter, and then only numbers, spaces and minus signs. No other parenthesis ever stands there.

The middle is unsafe, and both ends are safe. A careful reader begins at the safe ends and takes what is left between them as the name. How you find the border of the name on each side is your first Task. The last line of the list above contains everything you need.

**From text to numbers.** Behind the name, `sscanf` helps. It is `scanf` for a text in memory. It returns how many values it has filled in. That tells you whether the line was complete. With a `*` behind the `%`, it reads a value and throws it away. Here it takes only the third and the last number of `/proc/loadavg`:

```c
const char *text = "0.33 0.11 0.04 1/262 671\n";
double quarter;
int last;
int found = sscanf(text, "%*f %*f %lf %*d/%*d %d", &quarter, &last);   // found is 2
```

A space in the pattern stands for any number of spaces. `%llu` reads into an `unsigned long long`, which has 64 bits. For times you need them.

## 4. The name that looked like fields

The program of section 1 was a copy of `sleep` with the file name `x) R 1 (sleep`. This is its real line, and what two readers make of it:

```text
490 (x) R 1 (sleep) S 469 469 469 34816 …
```

![The bytes of the line in a row. A reader that cuts at spaces takes x as the name, R as the state and 1 as the parent. A reader that begins at the safe ends takes the whole middle as the name, S as the state and 469 as the parent.](../figures/13-03-stat-line.svg "The orange part was chosen by the user, and it looks like the fields that should follow it.")

| | Cut at spaces | Safe ends first |
| --- | --- | --- |
| Name | `x` | `x) R 1 (sleep` |
| State | `R` | `S` |
| Parent | 1 | 469 |

Nothing crashed. The guard has printed a well-formed sentence with wrong facts, and they were chosen by the person who named the file. If the guard ended every process that belongs to 1 and runs, this user could protect a program, or let the guard hit another one.

This is no invented danger. In 2021, a researcher became root on Ubuntu with several mistakes in the program that writes crash reports. One of them was reading this line by cutting at spaces. In December 2022, an engineer at Google wrote that "most of the code" out there does the same.

The name can also contain control bytes. As in Chapter 09, print `?` for those.

## 5. Trade-offs and misconceptions

Why does the kernel not repair the format? Because thousands of programs read this line, and each change would break some of them. The other file, `status`, has one line per fact, and there the kernel writes a line end in a name as `\n`. It is safer for a reader that cuts at line ends only, but it is longer, and some facts are missing in it.

- **"Nobody would name a program like that" is no protection.** An attacker does it on purpose. And harmless names with spaces exist too.
- **A test with normal names proves nothing here.** `sleep`, `bash` and `yes` work with the wrong code too.
- **More fields than you know are no error.** Newer kernels add fields at the end. Read what you need and ignore the rest. Too **few** fields are an error.
- **Do not copy the name into a small array.** The number 15 is true for your trials, not for all lines. Check the length, as in Chapter 09.

**Limit.** This Lesson protects your reader against the name. It does not make the name true. A program can call itself `sshd` in all honesty of the format. Who it is, tells `exe`.

## 6. Knowledge Check

1. The line is `77 (a) S 5 (b) R 1 9 9 …`. Give name, state and parent. Then invent a name that makes a reader who cuts at spaces see the state `Z`.
2. A tool writes lines of the form `user:comment:city`, and the comment may contain every letter, also `:`. User names and cities never contain it. Describe a safe way to read it. What changes if cities may contain `:` too?
3. `sscanf` should fill in four values and returns 2. What do you know about the line? What do the other two variables contain?

## 7. Micro-exercise

Deceive a real pipeline. Copy a program: `cp /usr/bin/sleep '/tmp/x) R 1 (sleep'`, and start it with `'/tmp/x) R 1 (sleep' 300 &`. Print field 3 and 4 for all processes with `cut -d ' ' -f 1,3,4 /proc/[0-9]*/stat` and find yours. Now look at the same process with `grep -E 'Name|State|PPid'` in its `status`. Choose a second name that makes it look like a stopped process with the parent 2. It must end in `sleep` too, because this program looks at its own name. A good answer shows both outputs, marks the wrong fields and gives your second name. End the process and delete the file.

## 8. Feedback and correction

Send your outputs and answers with `READY`. The instructor will give you a line of another format and ask which part was chosen by whom. If you wrote "forbid spaces in names", say who would enforce this rule on a computer that you do not own.
