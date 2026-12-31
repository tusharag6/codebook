---
sidebar_label: "06 · Permissions and scripts"
mdx:
  format: md
---

# Lesson 06 — Permission denied

> **Chapter 00** · **Phase 1** · **Estimated time**: 20 min

## 1. The script that worked yesterday

Tomas saves a list of commands in a file called `restart.sh`, tests it on a laptop and copies it to a customer's server. At 01:30 the server runs it for the first time. The log says `restart.sh: Permission denied`. The file is there, and its content is correct. Tomas is even the owner. Nobody had forbidden anything on purpose.

## 2. Why does the system ask at all?

A server has many users, and most of them are not people. The web server runs as one user, the database as another. If somebody breaks into the web server, that should not open the database's files. So the kernel checks every attempt to open or run a file. The **kernel** is the central program of the system. It alone talks to the disk, so nobody gets around it.

## 3. Nine letters

`ls -l` shows who may do what. The commands below use your practice folder.

```text
$ cd ~/play
$ echo 'echo hi from a script' > hello.sh
$ ls -l hello.sh
-rw-r--r-- 1 you you 22 Dec 24 13:35 hello.sh
```

Read the first column in pieces:

```text
-   rw-     r--     r--
│   owner   group   everybody else
└── - is a file, d is a folder
```

Each group of three is **r** for read, **w** for write and **x** for execute. A `-` means "not allowed". The two names after it are the owner and the group, a named set of users.

The kernel looks for the first group of three that fits you, and uses only that one. If you own the file, the owner's letters count and the others are ignored.

For a script or a program, `x` means "may be started". Your file has no `x`, for nobody:

```text
$ ./hello.sh
zsh: permission denied: ./hello.sh
$ chmod u+x hello.sh
$ ls -l hello.sh
-rwxr--r-- 1 you you 22 Dec 24 13:35 hello.sh
$ ./hello.sh
hi from a script
```

`chmod` changes the letters. `u+x` reads as "for the user who owns it, add execute". Use `g` for the group, `o` for others, `a` for all, and `-` to take a permission away.

You must type `./` because the shell searches for commands only in certain folders. The path says "the one here".

## 4. Folders use the same letters differently

For a folder, the three letters answer other questions:

| Letter | On a file | On a folder |
| --- | --- | --- |
| r | Read the content | List the names in it |
| w | Change the content | Add, rename or delete names in it |
| x | Start it | Pass through it to reach what is inside |

The second row surprises almost everybody. Deleting a file changes the **folder's** list of names, so the kernel checks the folder. The file's own permissions do not count. `rm` may ask you first if you cannot write to the file, but that question comes from `rm`, not from the kernel.

![Three checks on the path to a script. Passing through the folder play needs x on play. Reading hello.sh needs r on the file. Starting it needs x on the file. Deleting hello.sh needs w on the folder and nothing on the file.](../figures/00-06-permissions.svg "Every folder on the way is checked too. Deleting is a change to the folder, not to the file.")

**A script is a text file with commands.** `sh hello.sh` works even without `x`, because now you start the program `sh`, and `sh` only has to *read* the file. If you start the script by its name, the system must know which program should read it. The first line can say so:

```text
#!/bin/sh
echo hi from a script
```

This line is called a **shebang**. Without it many shells fall back to `sh`. With it, everybody gets the same program. Everything else in the file is what you would type at the prompt.

**One user is not checked.** The user `root` may read and write everything. `sudo command` runs one command as root. That is why a wrong line with `sudo` can destroy a whole system.

## 5. Trade-offs and misconceptions

Tight permissions limit the damage of a mistake or a break-in, and they cause errors like the one at 01:30. The tempting repair is `chmod 777`, which lets everybody do everything. It removes the message and the protection together. Give one permission to one group of people instead.

- **"Permission denied means I need `sudo`" is a dangerous habit.** First ask which file is meant and which letter is missing. `ls -l` tells you.
- **`x` does not make a file a program.** It only allows the attempt. If you add `x` to a photo, starting it still fails.
- **The check happens for the user who runs the program.** A script can work for you and fail for the nightly job, because that job runs as somebody else.

**Limit of your own setup.** This repository lies on the Windows disk, below `/mnt/c`. There, with WSL's default settings, `ls -l` shows `rwx` for everybody and `chmod u-x` changes nothing. Linux only sees what Windows reports. Practise permissions in `~/play`, on the real Linux disk.

## 6. Knowledge Check

1. `ls -l` shows `-r--rw-r-- 1 ana web 90 notes.txt`. Ana owns the file and belongs to the group `web`. Can Ana change the content? Can Ben, who is also in `web`?
2. A file has no permissions for you at all, but you own the folder it lies in, with `rwx`. Can you read the file? Can you delete it? Explain which check decides each answer.
3. Tomas's `restart.sh` ran on the laptop and failed on the server. Give the command that repairs it, and describe one step in the copying that can cause such a difference.

## 7. Micro-exercise

Work in `~/play`. Make a folder `box` with a file inside, then take `x` away from the folder for yourself. Predict the result of `ls box` and of `cat` on the file inside, then try both. Give `x` back, take `r` away, and repeat. A good answer is a small table with four predictions and four results, and one sentence that explains the case that surprised you. Give all permissions back at the end.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will show one line of `ls -l` output and ask what a particular user may do. If you checked the group's letters for the owner of a file, read section 3 again: only the first matching group of three counts.
