---
sidebar_label: "03 · Another root"
mdx:
  format: md
---

# Lesson 03 — The mole in the folder

> **Chapter 28** · **Phase 1** · **Estimated time**: 25 min

## 1. It was locked in, was it not?

Tomas builds his own box. A program shall see only one folder, and a system call sounds right: `chroot`, "change root". In the folder `room` lies a small program that prints what stands in `/`:

```text
$ unshare --user --map-root-user chroot room /bin/list
bin
```

One folder. Done, he thinks. Then Ines puts her program `mole` beside it. It prints what it finds in `/` in the end:

```text
$ unshare --user --map-root-user chroot room /bin/mole
bin boot dev etc home init lib lib64 media mnt opt proc root …
```

These are the folders of `web-03`. The mole uses no password and no bug.

## 2. What does chroot change?

The kernel notes two folders for each process: its **root folder**, where a path with `/` in front begins, and its working directory, where all other paths begin. `chroot` changes the first note and nothing else. Its manual page says that it is not intended for any kind of security purpose.

The `..` at the root folder leads back to itself. That is the only fence. The mole makes a new folder below, and calls `chroot` for **that** one. Now its working directory stands outside of the fence, and `cd ..` leads up and up, to the real `/`.

![The folder tree of the host, with room below. First state: the root folder and the working directory both point at room. Second state: the root folder points at deeper, which lies below room, while the working directory still points at room. An arrow leads from the working directory upwards to the root of the host.](../figures/28-03-mole.svg "The fence stands only at the root folder. Whoever stands above it can walk up.")

So do not try to forbid the way. Make sure that **nothing is there any more**.

## 3. Exchange the tree, not the starting point

In Linux, all disks appear in one tree. A **mount** says: from this folder on, show the content of that disk. `/proc` is a mount too, whose content the kernel makes up. A **bind mount** shows a folder that exists already in a second place:

```text
$ mount --bind m1 m2        in C: mount("m1", "m2", NULL, MS_BIND, NULL)
$ ls m2
menu
```

The list of all mounts belongs to the mount namespace. So a process with its own mount namespace can rebuild its tree, and nobody else sees it.

The system call `pivot_root` exchanges the mount that stands at `/`. It takes a new tree and a place for the old one. The way is:

1. Get a new mount namespace.
2. Say that your changes shall not travel to other namespaces: `mount(NULL, "/", NULL, MS_REC | MS_PRIVATE, NULL)`. A user namespace already protects the host, but a box with the real root needs this.
3. `pivot_root` accepts only a mount, and your folder is just a folder. A bind mount of the folder onto itself makes it one. Without this step the answer is `Invalid argument`.
4. Go into the new tree and call `pivot_root`. If both words are `"."`, the old tree lies on top of the new one, in the same place.
5. **Take the old tree away** with `umount2`. It is still in use, so you need the flag `MNT_DETACH`: take it out of the list now, clean up later.

Now every `..` leads to the same small tree:

```text
$ box room mole
proc deeper bin
```

`/proc/self/mountinfo` lists the mounts that a process can see. In the box there are two, `/` and `/proc`.

**One hole remains.** A descriptor needs no path. If a tool leaves a folder of the host open and starts the program, the program can go there. In January 2024 this was found in `runc`, which starts the containers for Docker.

## 4. A hundred boxes and one folder

The image for `parcels` has 82 MB. If two boxes use the same folder, each sees the changes of the other. If each gets a copy, 100 boxes need 8,200 MB.

An **overlay** solves that. It is a mount that puts folders on top of each other, the **layers**. Ines tries it with small ones. `base` contains the system, `app` the program of the supplier, and `top` is empty. The kernel uses `work` for itself:

```text
$ mount -t overlay overlay -o lowerdir=app:base,upperdir=top,workdir=work all
$ ls all/bin all/etc
all/bin:  parcels  sh
all/etc:  colors  greeting
```

Both have a `greeting`, and the one from `app` lies higher and wins. Now the program in the box changes a file, deletes one and makes one:

```text
$ echo "color=red" > all/etc/colors;  rm all/etc/greeting;  echo new > all/etc/log
$ ls -l top/etc
-rw-r--r-- 1 you you   10 Dec 24 17:27 colors
c--------- 2 you you 0, 0 Dec 24 17:27 greeting
-rw-r--r-- 1 you you    4 Dec 24 17:27 log
$ cat base/etc/colors
color=blue
```

`base` and `app` are untouched. All that is different stands in `top`: the changed file as a **complete copy**, the new one, and for the deleted one a strange thing with the letter `c`. It is a **whiteout**, a note that says "this name does not exist".

So 100 boxes need 82 MB, plus 100 nearly empty `top` folders. An image in the usual format is just that: a list of layers, each a `tar` archive as in Chapter 09.

## 5. Trade-offs and misconceptions

- **"What I delete from an image makes it smaller."** The file still lies in its layer below. The new layer only gets a note. A password that was once in a layer stays in the image, and everybody who has the image can read it.
- **The first change of a file costs a copy of all of it.** One byte in a database of 2 GB means 2 GB in `top`.
- **`top` lives as long as the container.** Most tools throw it away together with it. Data that shall stay belongs in a folder of the host that is bound into the box, a **volume**.

**Limit.** Your `box` has no layers and changes the image folder directly. It also has no `/dev`, so `/dev/null` is missing, and some programs complain. Finished tools add one.

## 6. Knowledge Check

1. An image has three layers: 70 MB, 9 MB and 3 MB. The third one deletes a file of 5 MB that the second one had brought, and changes a file of 2 MB from the first. How large is the image? What is the 3 MB made of, at the most?
2. A tool does steps 1 to 4, but forgets step 5. Its own test, `ls /`, shows only the new tree. Is the box closed? Say what a program inside could look for.
3. Tomas wants to give a box a folder of the host, `/srv/labels`, that shall appear as `/labels`. Between which of the five steps must the bind mount happen, and why not after the last one?

## 7. Micro-exercise

Make the folders `base`, `top`, `work` and `all` in `~/play/layers`, and the files `a`, `b` and `c` in `base`. Write a table: after `echo x > all/a`, `rm all/b`, `echo y > all/b` and `cat all/c`, what do you find under each name in `base`, in `top` and in `all`? Then start `unshare --user --map-root-user --mount bash`, mount the overlay as in section 4 with `lowerdir=base`, and run the four commands. A good answer has the table with 9 cells, the output of `ls -l top`, and an explanation why `c` is or is not in there. Leave the shell with `exit`. To clean up, you need `chmod -R u+rwx ~/play/layers` first.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will describe a box that gives access to one more thing, such as an open descriptor or a folder, and you say how far a mole gets with it. If you wrote that `pivot_root` "forbids" the way out, correct it: say what has become of the tree that the mole is looking for.
