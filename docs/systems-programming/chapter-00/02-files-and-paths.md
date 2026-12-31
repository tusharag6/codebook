---
sidebar_label: "02 · Files and paths"
mdx:
  format: md
---

# Lesson 02 — Where am I?

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. The right command in the wrong place

Ines asks you to delete an old folder called `backup` on a test server. You type the command and it works. Twenty minutes later a customer calls. There were two folders called `backup`, and the live one is gone. Your line was correct. You were standing in the wrong folder when you pressed Enter.

## 2. Why does a name need a place?

A disk holds hundreds of thousands of files, and many share a name. So a name alone means nothing. Linux needs to know which folder to search first. In a window you can see which folder is open. In a terminal you have to know it, or ask.

## 3. One tree, and a place where you stand

Linux keeps all files in one tree. The top is called the **root** and written `/`. Folders are also called **directories**. There are no letters such as `C:`. An extra disk simply appears as a folder somewhere in the tree. Your Windows disk `C:` appears at `/mnt/c`.

A **path** is the way to a file through the tree, with `/` between the names.

- An **absolute path** starts with `/`. It begins at the root, so it means the same file wherever you are: `/home/you/play/day1.txt`.
- A **relative path** does not start with `/`. It begins at your **working directory**, the folder where your shell stands now: `play/day1.txt`.

Three commands go with this:

| Command | What it does |
| --- | --- |
| `pwd` | Prints the working directory |
| `ls` | Lists the names in the working directory, or in the folder you name |
| `cd path` | Moves your shell to another folder |

And three short names:

| Name | Means |
| --- | --- |
| `.` | This folder |
| `..` | The folder one level up |
| `~` | Your home folder, the same as `/home/` plus your user name |

The shell replaces `~` before the program starts. `.` and `..` are different: they work in every program, because every folder really has those two entries.

## 4. Follow the path by hand

Build a small tree. `mkdir -p` makes a folder together with any missing folders above it. `touch` makes an empty file. `cat` prints what a file contains.

```text
$ mkdir -p ~/play/web/old
$ touch ~/play/web/day1.txt ~/play/web/old/day0.txt
$ cd ~/play/web
$ ls
day1.txt  old
$ cd old
$ ls ..
day1.txt  old
$ ls ../day1.txt
../day1.txt
$ cat day1.txt
cat: day1.txt: No such file or directory
```

`day1.txt` exists, and still the last line fails. Read it as the program does. The path is relative, so start at `~/play/web/old`. In that folder there is only `day0.txt`.

To resolve a path, take one step per name. With `../../notes` from `~/play/web/old`, go up to `web`, up to `play`, then look for `notes` there.

![A tree with home, play, web, day1.txt and old, and day0.txt inside old. The shell stands in old. The relative path day1.txt is looked up inside old and finds nothing. The path ../day1.txt goes up to web first and finds the file.](../figures/00-02-tree.svg "Same file name, two starting points. The orange box is where the shell stands.")

**Why `cd` is special.** The working directory belongs to each running program. When the shell starts another program, that program gets its own copy. If `cd` were a separate program, it would move only itself and then end. So `cd` has to be part of the shell.

Names that start with a dot, such as `.zshrc`, are hidden. `ls` leaves them out, and `ls -a` shows them. This is only a habit of `ls`. It protects nothing.

**Copy and move.** `cp a.txt b.txt` copies a file, and `cp -r web web2` copies a folder with everything in it. `mv` moves or renames. Both replace an existing file without asking.

## 5. Trade-offs and misconceptions

Relative paths are short, and they keep working when somebody moves the whole project to another place. Absolute paths are longer, but they do not depend on where you stand. For a command that deletes, use the absolute path or run `pwd` first.

- **"The file is gone" is usually wrong.** `No such file or directory` says that the path did not lead anywhere from here. Check `pwd`, then the spelling, then upper and lower case.
- **Spaces cut a path in two.** `cd My Files` gives `cd` two words. Write `cd "My Files"`.
- **`/etc` and `etc` are different.** The first is a system folder. The second is something called `etc` in your working directory.
- **`rm` has no undo.** `rm file` removes a file and `rm -r folder` removes a folder with everything in it. Normally neither asks.

**Use your home folder for experiments.** This course lives on the Windows disk, under `/mnt/c`. That works for reading and compiling. Two things differ there: names such as `Day1` and `day1` count as the same file, and permissions, which you meet in Lesson 06, do not behave like on a real Linux disk. So play in `~/play`.

## 6. Knowledge Check

1. Your shell stands in `/home/you/play/web/old`. Which absolute path does each of these name: `../../web/day1.txt`, `/web`, `./day0.txt`?
2. A colleague's script starts with `cd logs` and then deletes every file in the working directory. One night the folder `logs` does not exist. What does the script delete? Suggest one change that makes it safer.
3. You run `cd ..` in the root folder `/`. Predict what `pwd` prints. Then try it, and explain how a folder at the very top can still have an entry called `..`.

## 7. Micro-exercise

Start in `~/play/web/old`. Reach `~/play` in three ways: with a relative path, with `~`, and with a full absolute path. Go back to `old` before each attempt and prove each one with `pwd`. Then make a folder whose name contains a space, enter it, and leave it again. A good answer shows the commands and says which of the three ways would still work if your shell stood in `/etc`.

## 8. Feedback and correction

Send your commands and answers with `READY`. The instructor will name a new starting folder and ask you to resolve two of your paths again. If you looked up a relative path from the root, redo question 1 and write the working directory in front of each path first.
