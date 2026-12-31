---
sidebar_label: "02 · Symlinks"
mdx:
  format: md
---

# Lesson 02 — A file that contains a path

> **Chapter 07** · **Phase 1** · **Estimated time**: 20 min

## 1. Release 41 is gone

On `web-03`, every version of the program has its own folder: `releases/v40`, `releases/v41`. A name `current` points to the version in use. So a new release takes one command, and the way back also takes one. Tomas tidies up. He moves `current` into another folder:

```text
$ cat current/version
41
$ mv current current_dir/
$ cat current_dir/current/version
cat: current_dir/current/version: No such file or directory
```

He has changed nothing about release 41, and `ls current_dir` shows `current`. The name is there, and it leads nowhere.

## 2. Why a second kind of link

A hard link cannot do what `web-03` needs. It cannot point to a folder and not to another disk. And it points to an inode, not to a place: if somebody puts a new file under the old name, the hard link still leads to the old one.

Sometimes you want exactly the opposite: a name that means "whatever is there at this moment".

## 3. The symbolic link

A **symbolic link**, or symlink, is a small file of its own, with its own inode. Its type is "link", and its content is a text: a path. `ln -s` makes one:

```text
$ ln -s today link
$ ls -l link
lrwxrwxrwx 1 you you 5 Dec 24 15:07 link -> today
```

The first letter is `l`. The length is 5, because `today` has five letters.

When the kernel walks along a path and meets a symlink, it puts the text in its place and goes on. That happens at **every use**, and nobody checked the text when the link was made. Two rules follow, and most accidents come from them.

**Rule 1: a text that does not begin with `/` starts at the folder in which the link lies.** It does not start where you are, and not where the link was made. The text in `current` was `releases/v41`. In its new place it means `current_dir/releases/v41`, and that does not exist.

**Rule 2: a link may point to nothing.** It is then called **dangling**. `ls` shows the name, and opening it says "No such file or directory". This message is about the target, though it prints the name of the link. That has cost many people an hour.

![Two rows. Above, current lies beside releases and its text releases/v41 leads to the folder v41. Below, current lies in current_dir, and the same text leads to a place that does not exist.](../figures/07-02-symlink.svg "The text is the same in both rows. The place from which it is read is not.")

**Follow or not?** Each tool must decide whether it means the link or its target. For that the kernel has pairs of calls:

| Follows the link | Works on the link itself |
| --- | --- |
| `stat` | `lstat` |
| `open`, and with it `cat` and `cp` | `readlink`, which reads the text |
| `chdir`, and with it `cd` | `unlink` and `rename`, and with them `rm` and `mv` |

`ls -l` and `du` use `lstat`. They want to describe what is in the folder, not what it points to.

`readlink` has a peculiarity:

```c
ssize_t size = readlink(path, text, sizeof text);
```

It returns the number of bytes and puts them into `text`. **It does not write a 0 behind them.** If the array is too small, it cuts the text off and reports no error. Both are for you to take care of, and you know the first problem from Chapter 03.

## 4. Watch the kernel follow

What if a link leads to itself?

```text
$ ln -s round round
$ cat round
cat: round: Too many levels of symbolic links
```

The kernel does not search for circles. It counts: after 40 links in one path it gives up, with the error `ELOOP`. That is simple and always ends.

`stat` can show both sides of a link. Without an option it uses `lstat`, and with `-L` it follows:

```text
$ stat -c "%F %s" link
symbolic link 5
$ stat -L -c "%F %s" link
regular file 16
```

## 5. Trade-offs and misconceptions

| | Hard link | Symbolic link |
| --- | --- | --- |
| Points to | an inode | a path, as text |
| Target deleted | The content stays | Leads nowhere |
| Target exchanged for a new file | Leads to the old one | Leads to the new one |
| To a folder, to another disk | No | Yes |
| Visible as a link | No | Yes, `l` and `->` |

- **"The permissions `rwxrwxrwx` are dangerous."** They mean nothing here. The permissions of the target count.
- **"An absolute path is always better."** It survives moving the link. But it breaks if the whole tree is moved, or if it is looked at from outside, for example in a backup under `/mnt/backup`.
- **A tool that walks through folders must not follow symlinks** without thought. A link to `..` makes the tree endless, and a link to `/` makes it large.

**A link also moves work to other people.** A program that opens `report` for writing changes the file that `report` points to, wherever it is. If a stranger can put links into a folder where your program writes, they choose the target. Chapter 09 shows what happens when an archive contains such a link.

**Limit.** On Linux, following happens inside the kernel. The shell adds something of its own: after `cd link`, `pwd` prints the path with the link, although you are in the target folder. `pwd -P` prints the real one.

## 6. Knowledge Check

1. Repair section 1 without moving `current` back. Give two different texts for the new link, one relative and one absolute, and one situation in which each of them breaks.
2. `config` is a symlink to `/etc/door/config`. What does each of these do to the link and to the target: `rm config`; `echo x > config`; `mv config old`?
3. A colleague's program calls `stat` on every name in a folder and prints "deleted by somebody" when it fails with "No such file or directory". On `web-03` it says that for a name that is there every day. What is this name, and what should the program do?

## 7. Micro-exercise

Write a program `where` that takes a path and prints the text of a symlink. For anything else it prints `not a link`. Test it with a link to a file, a dangling link, a normal file and a missing name. Then write a `where` that is wrong on purpose: give `readlink` an array of 4 bytes and a target with 9 letters. Predict what is printed before you run it with the sanitizers. A good answer has the four results, the prediction, and what the sanitizer said.

## 8. Feedback and correction

Send your program and answers with `READY`. The instructor will give you a folder with three links and ask for the way that the kernel goes for one path. If a relative link surprised you, say aloud in which folder it lies, and read the text from there.
