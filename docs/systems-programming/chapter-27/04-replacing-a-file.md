---
sidebar_label: "04 · Replacing a file"
mdx:
  format: md
---

# Lesson 04 — The clean new file with nothing in it

> **Chapter 27** · **Phase 1** · **Estimated time**: 25 min

## 1. Three ways to lose everything

Tomas has the new, short log in memory. Now it must take the place of the old one. His first program opens `log` with `O_TRUNC` and writes the new content into it. `O_TRUNC` makes the file empty at once. The power fails a moment later, and all settings of the building are gone, old and new.

His second program deletes `log` and gives the new file its name. The power fails between the two. There is a file `log.new`, and no `log`. The next start sees a missing log and makes an empty one.

His third program is clever. It uses a single call that does both. After the next power cut there **is** a file `log`. It has 0 bytes.

## 2. Everybody looks at the name

Programs find the file by its name, and you know from Chapter 07 that a name is only an entry in a folder that leads to an inode. So you do not have to change the content of the old file at all. Prepare a second file completely, and then let the **name** lead to it. Until that moment everybody finds the old one, and after it everybody finds the new one.

For this there is one call:

```c
rename("s/log.new", "s/log")
```

If `s/log` exists, the name moves from the old inode to the new one in a single step. There is no moment without a file of this name. The step is **atomic**, as in Chapter 23: nothing or all.

## 3. The name can arrive before the bytes

And the third program? It used `rename` and still found an empty file. Look at what must reach the disk:

- the **bytes** of the new file,
- the **entry** in the folder: `log` leads to the new inode.

The kernel writes them when it likes. If the entry arrives first and then the power fails, the good old file has lost its name, and the name leads to a file whose bytes never came.

In 2009, users of the new file system ext4 found files with 0 bytes after a crash. ext4 waited longer than its predecessor before it wrote the bytes. Its authors then changed it to be more careful with replaced files. No manual promises this to you.

You have both tools since Chapter 26. Only the order is new:

1. Write the new file beside the old one, in the **same** folder.
2. `fsync` the new file. Now its bytes can wait for their name.
3. `rename` it to the old name.
4. `fsync` the folder. Now the change of the name is safe.

This is the end of a real compaction, seen by `strace`. Descriptor 6 is `log.new`, 5 is the old log, and 3 is the folder:

```text
pwrite64(6, "\23\0\0\0\23\344t\254+door-07/last\00009:30", 27, 34) = 27
fsync(6)                                = 0
rename("s/log.new", "s/log")            = 0
close(5)                                = 0
fsync(3)                                = 0
```

## 4. Switch it off in each gap

| Power off | Under the name `log` you find |
| --- | --- |
| while the new file is written | the old file; and a piece of `log.new` |
| after `fsync` of the file | the old file; and a complete `log.new` |
| after `rename` | the old file **or** the new one, both complete |
| after `fsync` of the folder | the new file |

![Four boxes in a row: write log.new, fsync the file, rename, fsync the folder. Below each gap between them stands what the name log leads to after a power cut: the old one, the old one, the old one or the new one, the new one.](../figures/27-04-replace.svg "In no gap does the name lead to half a file.")

**Why the last step?** Both answers in the third row are good files with the same settings. So it seems that you can stop there. But then the program adds a new setting to the **new** file, calls `fsync` on it, and says "safe". If the name can still go back to the old file, this setting is in a file that nobody finds. So nothing may be called safe until step 4 has answered. If the program dies before step 4, the next start must do this step.

**The piece of `log.new`** in the first two rows is worth nothing. The next start removes it. A compaction that finds one must never add to it: in it there may be a card that was deleted since.

**And the lock?** In Chapter 26, `disk_open` locks the file, so a second program is refused. This lock belongs to the open **file**, not to its name. The tool `flock` holds a lock while a command runs, and shows the difference:

```text
$ flock f sleep 60 &
$ flock -n f echo "got it" || echo busy
busy
$ echo new > f.new; mv f.new f
$ flock -n f echo "got it" || echo busy
got it
```

`sleep` still has its lock, on a file without a name. The second program found another file. So a store that exchanges its log needs a lock on something that is **never** exchanged: a separate small file `lock` that stays empty. ShelfDB takes this one first, before it looks at any other file.

## 5. Trade-offs and misconceptions

- **"`rename` is atomic, so it is safe."** Atomic means: nobody sees half of it. Safe means: it is still so after a power cut. Only `fsync` gives you the second.
- **The same folder, not `/tmp`.** `rename` works only inside one file system. `mv` helps itself with a copy in this case, and a copy has gaps.
- **A new file is a new file.** It has its own owner and permissions. Whoever replaces a file of somebody else must set them again.

**Limit.** The manual promises that `rename` is atomic for running programs. For a power cut it promises nothing. ext4 changes the entry in one piece. Others may not.

## 6. Knowledge Check

1. A colleague's program does: write `menu.new`, `rename` to `menu`, `fsync` the file, `fsync` the folder. The power fails right after the `rename`. What is the worst thing that can stand under the name `menu`? Which two steps must change places?
2. The power fails after the `rename` and before the `fsync` of the folder, and the name goes back to the old log. Why is no setting lost? Which additional step of a careless program would have turned this into a loss?
3. A program holds a lock on `config.txt` for as long as it runs, so that nobody else changes it. Every night an editor saves this file with the four steps from section 3, without asking for the lock. Who has a lock on what the next morning, and what may a second copy of the program do?

## 7. Micro-exercise

Look over the shoulder of a tool that you use every day. In a new folder with one line in `a`, run `strace -f -e trace=openat,write,rename,renameat,renameat2,unlink,fsync -o t sed -i s/a/b/ a`, and read the last 15 lines of `t`. Then do the same with `git config --file c user.x 1` in place of `sed`. For each tool write down: the name of the temporary file, the call that replaces the old one, and whether there is an `fsync` before it, and one behind it. Look with `ls -i` before and after. A good answer has both lists of calls, compares them with the four steps, and says for each tool what the worst result of a power cut is, and whether that is acceptable for this tool.

## 8. Feedback and correction

Send your two lists and the answers with `READY`. The instructor will take away one of the four steps and ask for the worst case. If you wrote "the file is damaged", say to which inode the name leads, and which of its bytes are safe.
