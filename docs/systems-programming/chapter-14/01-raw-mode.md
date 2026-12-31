---
sidebar_label: "01 · Raw mode"
mdx:
  format: md
---

# Lesson 01 — The question that needs Enter

> **Chapter 14** · **Phase 1** · **Estimated time**: 20 min

## 1. Three times yes

Tomas has written a small program for the guard's desk. It asks a question and reads one byte with `read(0, &c, 1)`. The guard presses `y`. Nothing happens. The guard presses `y` again, and once more, and then the Enter key:

```text
Unlock door 7? (y/n) yyy
yes   [3.0 s]
Switch off the alarm? (y/n) yes   [3.0 s]
Open the gate? (y/n) yes   [3.0 s]
```

All three questions were answered in the same moment, 3 seconds after the start (**measured result**). Two of them the guard had never seen.

## 2. Who is holding the keys?

The program asked for one byte and was ready for it. The keyboard sent one byte at the first press. So somebody between the two kept it back.

There is a second hint. The guard saw `yyy` on the screen. Tomas's program contains no line that prints the answer. Who printed it?

Until now you have treated the terminal as a file with the number 0 or 1. For most tools that is enough. It hides a part of the kernel that has its own rules.

## 3. A device with rules

Three parties take part when you press a key:

- **The window** (Windows Terminal, for example) turns keys into bytes, and bytes into a picture. It is a **terminal emulator**: a program that plays the part of the old machines with screen and keyboard.
- **The terminal** is a device inside the kernel. It has a name such as `/dev/pts/6`; the command `tty` prints yours. Bytes go through it in both directions, and it works on them.
- **The program** has descriptors 0, 1 and 2, which lead to this device.

Normally the device is in **line mode**. The manual calls it *canonical mode*. It collects the keys until Enter comes, and only then gives the whole line to `read`. In the meantime it does three jobs that no program has to do itself:

1. It sends each key back to the window, so that you see what you type. This is the **echo**.
2. It handles Backspace. The deleted letter never arrives at the program.
3. It turns some keys into signals. Ctrl+C becomes SIGINT, as you know from Chapter 12.

That is comfortable for a shell or for `cat`. It is useless for a program that must react to a single key.

**Changing the rules.** The settings are in a `struct termios` from `<termios.h>`. You read the whole struct, change a copy and write it back. This example asks for a password. It stays in line mode and switches off only the echo:

```c
struct termios old, quiet;
tcgetattr(0, &old);                     // read the settings
quiet = old;
quiet.c_lflag &= ~ECHO;                 // take one flag away
tcsetattr(0, TCSAFLUSH, &quiet);
fgets(word, sizeof word, stdin);        // Backspace and Enter work as usual
tcsetattr(0, TCSAFLUSH, &old);          // give it back
```

`c_lflag` holds one bit per setting. `& ~ECHO` makes this bit 0 and leaves the others alone. `TCSAFLUSH` also throws away keys that were typed before the change and not yet read.

| Setting | On | Off |
| --- | --- | --- |
| `ICANON` | Line mode | `read` gets each byte as soon as it is there |
| `ECHO` | The device shows the keys | Nothing appears unless the program prints it |
| `ISIG` | Ctrl+C and Ctrl+Z become signals | They arrive as the bytes 3 and 26 |

A terminal without line mode and without echo is in **raw mode**. People use the word for different sets of settings, so say which ones you mean. Two numbers belong to it: with `c_cc[VMIN] = 1` and `c_cc[VTIME] = 0`, `read` waits until at least one byte is there, and then gives you what it has.

## 4. The guard's three keys

| Time | Key | The device keeps | On the screen | `read` in the program |
| --- | --- | --- | --- | --- |
| 0.5 s | `y` | `y` | `y` | waits |
| 1.0 s | `y` | `yy` | `yy` | waits |
| 1.5 s | `y` | `yyy` | `yyy` | waits |
| 3.0 s | Enter | nothing | a new row | `y`, and at the next two questions `y` and `y` |

![The window sends the keys to the terminal in the kernel. The terminal sends them back as an echo and collects three times y in its line. A dashed arrow to the program is marked Enter.](../figures/14-01-line-mode.svg "The orange keys are visible to the guard and not yet to the program.")

A fourth byte is still there after the third question: the end of the line. The next `read` would get it. And with `TCSAFLUSH` before each question, no old key could ever answer a new one. For a question that opens a gate, that is the more important repair.

## 5. Trade-offs and misconceptions

Raw mode takes over the work of the device. From now on Backspace is a byte, 127, and your program has to delete the letter. Switch off only what you need.

- **"Put `fflush` before `read`, then it works."** `fflush` is about your own output. The keys are waiting in another place.
- **"The program has settings."** The terminal has them. All programs that use this terminal share them, and they stay when a program ends. Lesson 05 is about the result.
- **"I set it, so it is set."** `tcsetattr` reports success if it could make at least one of the changes. In a pipe or a file there is no terminal at all, and it fails with `ENOTTY`.
- **Look at them.** `stty -a` prints all settings. A minus sign means "off": `-echo`.

**A terminal without a window.** A program can also play the part of the window. It asks the kernel for a **pseudoterminal**: a pair of descriptors, one for "the window" and one for the program. Windows Terminal, `ssh` and the tests of this Chapter work that way. The `pt` in `/dev/pts` stands for it.

**Limit.** This model covers the usual case with one terminal on Linux. Old settings for real cables, such as speed, are in the same struct and mean nothing for a window.

## 6. Knowledge Check

1. In the password example, somebody types `ab`, Backspace, `c` and Enter. Which bytes does the program receive, and what does the user see?
2. You start `cat` without a file name and type `soup` and Enter. The word appears twice. Who printed the first one, and who the second one? When does each appear?
3. A game needs each arrow key at once and draws everything itself. Ctrl+C shall still end it. Which of the three settings do you change, and which not?

## 7. Micro-exercise

Predict first, then try it in your terminal. Start `cat` three times and each time type `ab`, Backspace, `c`, Enter: once normally, once after `stty -echo`, once after `stty -icanon`. In the last case, Ctrl+D does not work any more, so end with Ctrl+C. After each round, repair the terminal with `stty sane`, even if you do not see what you type. A good answer is a table with what you saw and what `cat` received, and one sentence about why Ctrl+D lost its meaning.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a program, such as an editor, a password prompt or a progress bar, and ask for its settings. If you wrote "the program echoes the keys", look again at the line `Unlock door 7?` and ask which code could have printed the first `y`.
