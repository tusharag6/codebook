---
sidebar_label: "05 · Paths"
mdx:
  format: md
---

# Lesson 05 — A name that leaves the folder

> **Chapter 09** · **Phase 1** · **Estimated time**: 20 min

## 1. The door list that brought a key

Tomas's import unpacks the archive into the folder `import`. For testing, Ines sends him a file. Its checksum is right, its size is right, and the content has 6 bytes. After the import, a file has changed that lies **outside** of `import`: the list of keys that may log in to `web-03`.

She shows him the only entry in the archive:

```text
$ tar -tf evil.tar
tar: Removing leading `../' from member names
../home/keys
```

His program did what the archive said. It put `import/` in front of the name and opened `import/../home/keys` for writing.

## 2. Why this mistake is everywhere

A name in an archive looks like data. But when you give it to `open`, it becomes an order: walk there, and write. And `..` in this order means "one up".

This mistake is called **path traversal**. In 2018 researchers found it in thousands of projects that unpack `zip` files and gave it a name of its own, Zip Slip. In the `tarfile` module of Python it had been known since 2007, and in 2022 somebody found it again in hundreds of thousands of public projects. There was a warning in the documentation. People do not read a warning when the code works. Since version 3.14, Python refuses such names unless you ask for them.

The reward for an attacker is large. Whoever may write one file at a place of their choice can usually run a program on this computer: they write into a start script, a key list or the program itself.

## 3. Three ways out

**An absolute name.** `/home/you/.ssh/authorized_keys` does not begin in your folder at all. If you put your folder in front, it is harmless. If you use a function that joins paths, it may throw the front part away, because the second one is absolute.

**Two dots.** `../outside` is obvious, `a/../../outside` less so. But `a..b` and `...` are normal names. So do not search for two dots in the text. **Split the path at each `/` and look at the parts.** A part that is exactly `..` is refused.

**A link from the archive itself.** This one is the finest. The archive has two entries, and each looks harmless by itself:

```text
door      symbolic link  ->  ../target
door/evil normal file
```

The first makes a link. That alone writes nothing outside. The second name has no `..` and does not begin with `/`. But on the way, the kernel follows `door`, as you learned in Chapter 07, and the file lands in `target`.

![The folder in with the link door that was just extracted. The entry door/evil goes through this link and would land in the folder target outside.](../figures/09-05-escape.svg "No name in the archive contains two dots. The first entry builds the way for the second.")

## 4. How to walk safely

Checking the text of the name does not help against the third way, because the danger is not in the text. It is on the disk. And looking with `lstat` before opening leaves a gap: between the two calls somebody else can put a link there.

The solution is to walk **step by step**, and to hold on to each folder. Two things that you have not used yet help with that:

- `openat(folder, name, flags)` works like `open`, but it starts at a folder that you have **already open**. For `folder` you give a descriptor. There are also `mkdirat`, `unlinkat` and `symlinkat`.
- The flag `O_NOFOLLOW` says: if the last part of the path is a symlink, fail. Together with `O_DIRECTORY`, the call succeeds only for a real folder.

If you give `openat` only **one part** at a time, then this part is always the last one, and the flag always works. For `door/evil`:

```text
open(".", O_RDONLY | O_DIRECTORY)                               = 3
openat(3, "door", O_RDONLY | O_DIRECTORY | O_NOFOLLOW)          = -1 ENOTDIR
```

It stops at the first step. The descriptor 3 stands for the folder itself, not for its name. Even if somebody renames things meanwhile, you are still in the folder that you opened.

At the end comes the file. If a link with this name is already there, `open` with `O_TRUNC` would write through it. `O_CREAT | O_EXCL`, which you know from Chapter 06, never follows a link. So: first remove the old name, then create a new file.

This is what the real `tar` answers to our archive:

```text
tar: door/evil: Cannot open: Not a directory
```

## 5. Trade-offs and misconceptions

- **"I remove `../` from the name."** From `....//x` then remains `../x`. And if you change names, two entries can become the same one. Refuse, and say why. Real `tar` does change some names, and announces it.
- **"I compare the finished path with my folder."** Many languages have a function that resolves all links and dots, and then you compare the beginning. That is much better than nothing. Take care that `/import-old` does not pass as `/import`. And there is the gap again, between comparing and opening.
- **"Our archives come only from our own server."** Until somebody else gets into this server. Then the unpacking program carries the attack to all others.
- **"Permissions come from the archive too."** Yes, and so do the special bits from Chapter 07. A program from an archive with `04755` runs with the rights of the person who unpacked it. Take only the last nine bits.

**Refuse and go on, or stop?** Your tool refuses the one name, unpacks the rest and returns 1. That is good for a person who sees the messages. For an import at night, it would be better to list and check first, and unpack nothing if one name is bad.

**And more layers.** Let the import run with its own account that may write only in its folder. Then a mistake in your code meets a second lock.

**Limit.** Newer Linux versions have `openat2` with a flag that forbids leaving a folder on the whole way, in one call. It is more comfortable, and it exists only on Linux. The step-by-step walk works everywhere where `openat` exists.

## 6. Knowledge Check

1. Which of these names may your tool accept, and why: `a/./b`, `a/../b`, `..a/b`, `/a`, `a//b`? One of them would land inside the folder and is refused all the same. Say why that is a sensible rule.
2. An archive contains `x` as a symlink to `/home/you/.profile`, and then `x` again as a normal file. A program removes nothing before it opens the file with `O_CREAT | O_TRUNC`. What happens, without any `..` and without a folder on the way?
3. Tomas's web page lets a user download a photo with `?name=mon.jpg`, and opens `photos/` plus the name. Describe the attack and the repair. Which part of today's solution do you need, and which not, if users can never create files in `photos`?

## 7. Micro-exercise

On paper: write the calls for unpacking `a/b/menu` into an empty folder, step by step, with `openat`, `mkdirat` and `close`. Mark which descriptors are open at each moment. Then do the same for the case in which `a` is a symlink to `/tmp`. Finally try the danger in your own play folder, not anywhere else: make a folder `in` and a folder `target`, and in `in` a link `door -> ../target`. Run `echo x > in/door/evil` and look where the file is. A good answer has both lists, and the line at which the second one stops.

## 8. Feedback and correction

Send your lists and answers with `READY`. The instructor will give you a small archive as a table of names, types and targets, and you say for each entry what your tool does. If your check only looks at the text of the name, go through the two entries in section 3 with it.
