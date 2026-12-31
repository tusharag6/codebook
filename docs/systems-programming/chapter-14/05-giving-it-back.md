---
sidebar_label: "05 · Giving it back"
mdx:
  format: md
---

# Lesson 05 — A prompt that does not answer

> **Chapter 14** · **Phase 1** · **Estimated time**: 20 min

## 1. The keyboard is broken

Tomas's pager finds an error in the middle of its work, prints a message and calls `exit(1)`. A clean end, he thinks. Then he types `echo hello`, and nothing appears. He presses Enter:

```text
$ ./pager list
pager: out of memory
$
hello
$
```

The command has run. But he could not see one letter of what he typed. He changes the keyboard. It does not help.

## 2. Whose settings were they?

When a program ends, the kernel cleans up after it. Its memory goes back, and its descriptors are closed. You have relied on that since Chapter 04. Why is it different this time?

Because the settings never belonged to the program. The `termios` of Lesson 01 is a property of the **terminal**. The shell uses the same terminal, and so does everything you start in it. The program borrowed something and did not give it back:

![Two bars above each other. The programs in front are the shell, the pager and the shell again. The settings of the terminal change from line mode to raw mode when the pager starts, and stay like that after exit(1).](../figures/14-05-settings-stay.svg "The orange settings last longer than the program that made them.")

The same is true for what the **window** remembers: the alternate screen, a hidden cursor, reverse colours. The kernel does not even know about these. They are only bytes that went through.

## 3. All the ways out

So a full-screen program has a duty: **whatever it has changed, it changes back, on every way out.** Make a list of the ways:

| Way out | Does your code still run? |
| --- | --- |
| `return` from `main`, `exit(0)` | Yes |
| `exit(1)` somewhere in an error | Yes, if you thought of it. `atexit(restore)` lets `exit` call your function on every such path. |
| Ctrl+C, SIGTERM, SIGHUP | Only with a handler. The default ends the program at once, and `atexit` functions do not run. |
| `abort`, a segmentation fault, a sanitizer report | Not in this Chapter. A handler is possible and risky, because the memory may be damaged. |
| SIGKILL | Never |

**SIGHUP** comes when the window is closed or the connection breaks. Then nobody is there to see the screen, but the program must still end. A program that ignores it can run on without a user for days.

**The order.** First read the old settings and keep them. Then change. At the end, switch the window back with your bytes, and give the old settings to `tcsetattr`. Use the **saved** ones, not the ones that you think are normal: the user may have changed something on purpose.

**Ending by a signal.** Your handler has caught SIGINT, and the terminal is repaired. Now the program should end. `exit(0)` would be a lie: the shell would believe that all went well. The honest way is to set the signal back to its default with `signal(SIGINT, SIG_DFL)` and send it to yourself with `raise(SIGINT)`. Then the shell sees a death by a signal, 130, and a script can stop.

Where does the repair happen? Either in the main loop, after a flag, as in Chapter 12. Or in the handler itself: `write` and `tcsetattr` are both on the list of functions that are allowed there. `printf` is not.

## 4. The text comes from a pipe

There is one more way to lose the keyboard. Ines types:

```text
$ grep 1 big | less
```

Descriptor 0 of `less` is now the pipe with the text. If `less` reads its keys from there, it gets lines of the file. The keyboard is not on any of the descriptors 0 to 2 with certainty.

But the process still belongs to a terminal, and the kernel knows which one. The name `/dev/tty` always means "the terminal that this process belongs to". This is what the real `less` had open in that pipeline:

```text
0 -> pipe:[137036]        the text
1 -> /dev/pts/6           the screen
2 -> /dev/pts/6
3 -> /dev/pts/6           opened as /dev/tty, for the keys
```

Settings are read and changed through descriptor 3 as well. The device behind it is the same one that the shell uses.

And if descriptor **1** is no terminal, as in `less list | wc -l`? Then there is no screen to fill. The real `less` passes the text on, like `cat`.

## 5. Trade-offs and misconceptions

How much should a program protect? A handler for a segmentation fault could repair the terminal. But it runs after something has written to a wrong address, and it may make things worse. Many programs accept a broken terminal in this case. You can repair it by hand:

```text
stty sane        usual settings again, typed blindly, then Enter
reset            also sends the window back to its start
```

If Enter does not work, use Ctrl+J. It is the byte `\n` itself.

- **"The shell will repair it."** It depends. After a program was killed by a signal, `bash` took back its own settings, and after `exit(1)` it did not. `sh` on Ubuntu did neither (**measured results**). And no shell leaves the alternate screen for you.
- **"I test the normal end."** The normal end is the one way that everybody tries. Test the error in the middle, Ctrl+C, and `kill` from a second window.
- **"With raw mode, Ctrl+C is off."** Only if you switched off `ISIG`. Then it is byte 3, and ending is your job.

**Limit.** Ctrl+Z is a way out for a while: the shell comes back, and later the program continues. Then it has to give the terminal back and take it again. The Task leaves this out, and you will see what it looks like.

## 6. Knowledge Check

1. A program calls `atexit(restore)` and has no handlers. Say for each of these whether `restore` runs: the user presses Ctrl+C; `malloc` fails and the program calls `exit(1)`; somebody sends SIGKILL.
2. A script contains `less notes && rm notes`. The user presses Ctrl+C in `less`, because they have changed their mind. What happens if `less` catches the signal, repairs the terminal and calls `exit(0)`? What happens if it ends as described above?
3. A program like `less` works with `./pager notes`. With `ps | ./pager`, the list appears for a moment and the program ends, although nobody has pressed a key. Name the mistake in the program, and say why `./pager notes` worked in every test.

## 7. Micro-exercise

Break your terminal on purpose, in a window that you can close. Write a program that switches off `ICANON` and `ECHO`, sends `\033[?1049h`, waits in `pause()` and has no handlers. End it in two ways: with Ctrl+C, and from a second window with `kill -9`. Before and after, look at `stty -a | grep -E 'icanon|echo'`. Then add the repair for Ctrl+C. A good answer lists what was wrong after each end, what you typed to repair it, and the exit code that `echo $?` shows for the repaired version.

## 8. Feedback and correction

Send your list, your program and your answers with `READY`. The instructor will choose a line in your program and ask what the user sees if it ends exactly there. If you wrote "the kernel resets the terminal", look at the figure and name the owner of each setting.
