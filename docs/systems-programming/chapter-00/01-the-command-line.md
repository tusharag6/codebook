---
sidebar_label: "01 · The command line"
mdx:
  format: md
---

# Lesson 01 — A computer with no mouse

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. The black window

Your first day on call at Harborline. Ines, who trains you, opens a connection to a customer's server and turns the screen towards you. There are no icons and no buttons. There is one line of text and a blinking block. "This is the whole computer," says Ines. "Ask it what time it is." You have no idea where to click.

## 2. Why would anybody work like this?

The server stands in a room 900 kilometres away. Nobody ever plugs a screen into it. Sending pictures of windows over the network would be slow, and drawing them would waste its small memory. Sending text is almost free.

There is a second reason, and it matters more. You cannot write down a mouse click and send it to a colleague. You can do that with a line of text. The line can be repeated, checked, saved in a file and run on 200 servers.

## 3. Who reads what you type?

Three different programs take part, and beginners often mix up the first two.

- The **terminal** is the window. It sends your keys onwards and draws the text that comes back. It understands nothing.
- The **shell** is a program that reads one line at a time and works out what you want. Yours is called `zsh`. Another common one is `bash`. For this Chapter they behave the same.
- The **command** you name is usually a third program, stored as a file on the disk. The shell finds it, starts it and waits until it ends.

When the shell is ready, it prints a **prompt**. The prompt ends in `➜`, `$` or `%`, depending on the settings. In these Lessons a `$` at the start of a line stands for your prompt. Do not type it.

A line has a simple shape:

```text
$ ls -l /usr
  │  │  └── argument: what to work on
  │  └───── option: how to do it, starts with -
  └──────── command: which program to start
```

The shell cuts the line into words at the spaces. The first word names the program. The other words are its **arguments**, and the program receives them exactly as separate words. An **option** is an argument that starts with `-` and changes how the program behaves. The shell does not know what `-l` means. Only `ls` does.

## 4. From Enter to the next prompt

Open a terminal now. Use the terminal at the bottom of this app, or start **Ubuntu** from the Windows Start menu. Type each line after the `$` and press Enter.

```text
$ date
Thu Dec 24 13:32:57 UTC 2026
$ echo three   small      words
three small words
$ Date
zsh: command not found: Date
$ true
$
```

Look at the second command. You typed many spaces, and one came back between each pair of words. `echo` never saw your spaces. The shell had already cut the line into three words, and `echo` printed those words with one space between them.

The third command failed because Linux treats `date` and `Date` as different names. The message starts with `zsh:`, so the shell is speaking, not the program. It searched for a program with that name and found none.

The fourth command, `true`, printed nothing. That is normal. Most Linux tools stay silent when all went well.

![Four steps in a row. You type echo and three words with many spaces between them. The terminal passes the keys on. The shell cuts the line into four words and starts echo with them. The program echo prints three words with one space between each pair, and the shell prints a new prompt.](../figures/00-01-enter.svg "The extra spaces disappear in the shell. The program never sees the line you typed, only a list of words.")

**What this picture leaves out.** Some commands are part of the shell itself, so no third program starts. In `zsh` this is true even for `echo` and `true`, and the shell still cuts the line in the same way. `cd` is another one, and the next Lesson shows why it has to be. How the shell starts a program is the subject of Chapter 10, where you write a shell yourself.

## 5. Trade-offs and misconceptions

Typing is exact, and that cuts both ways. A line does precisely what it says, with no "Are you sure?" and no recycle bin. Read a line twice before you press Enter if it changes or deletes something.

- **"The terminal runs my commands" is wrong.** The terminal only shows text. If you see `command not found`, the shell is telling you, and a new window will not help.
- **"No output means it failed" is wrong.** For most tools silence means success. Errors are printed.
- **A program that seems stuck is often waiting for you.** Type `cat` alone and press Enter. It waits for text from your keyboard. Press **Ctrl+C** to stop a running program and get your prompt back.
- **Copying in a terminal is different.** Ctrl+C stops programs here, so many terminals copy with Ctrl+Shift+C.

Two keys save most of the typing. **Tab** completes a name you have started. The **up arrow** brings back earlier lines.

You can put a group of words in quotes to keep it together: `echo "three   small"` keeps the spaces, because the quotes tell the shell not to cut there. Chapter 01 looks at this again from the program's side.

## 6. Knowledge Check

1. You type `echo  hello   -l` with two spaces before `hello` and three after it. What is printed, and which program decided about the spaces?
2. A colleague types `sort-r names` and sees `zsh: command not found: sort-r`. The tool `sort` is installed. Explain the message and give the line your colleague meant.
3. You start a command and nothing happens for ten seconds: no output, no prompt. Name two different explanations, and say what you would press.

## 7. Micro-exercise

Run these five lines one after the other. **Before each one, write down what you expect to see**: `whoami`, then `echo $HOME`, then `echo '$HOME'`, then `ECHO hi`, then `echo hi; echo there`. `HOME` is a name under which the shell keeps a piece of text, and `$` asks for that text. A good answer lists the five predictions beside the five real outputs and explains one surprise. For the third line, guess what the single quotes told the shell.

## 8. Feedback and correction

Send your predictions, the real outputs and your answers with `READY`. The instructor will give you one more line with quotes in it and ask how many words the program receives. If you wrote that `echo` removed the spaces, read section 4 again and say which program cuts the line.
