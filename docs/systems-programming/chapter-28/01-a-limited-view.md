---
sidebar_label: "01 · A limited view"
mdx:
  format: md
---

# Lesson 01 — The computer that nobody bought

> **Chapter 28** · **Phase 1** · **Estimated time**: 20 min

## 1. One more computer?

Harborline has a parcel room now. Its program, `parcels`, comes from a supplier and is delivered "as a container". Ines starts it on `web-03`. Tomas opens a shell inside of it and looks around:

```text
$ hostname
box
$ id -u
0
$ ls /
bin  lib64  proc  usr
$ ps -A -o pid,args
    PID COMMAND
      1 parcels
      2 bash
      6 ps -A -o pid,args
```

Another name, another user, other folders, three processes. On `web-03`, more than two hundred are running. "So the supplier has given us a second computer", says Tomas. "Who pays for its memory?" Ines types one line in her own shell, outside.

## 2. The same process, seen from outside

```text
$ ps -o pid,ppid,user,args -p 301281,301284
    PID    PPID USER     COMMAND
 301281  301207 you      box root parcels
 301284  301281 you      parcels
```

There it is. `parcels` is an ordinary process with the PID 301284 in the process tree of `web-03`. Its parent is `box`, a small tool that Ines has started, and that you will build in this Chapter. You can stop `parcels` with `kill -9` like everything else. One more command settles it, with the same answer inside and outside:

```text
$ uname -r
6.18.33.1-microsoft-standard-WSL2
```

This is the version of the kernel. A second computer would have a second kernel. Here is only one.

## 3. A limited view, and limited resources

Think of everything a program knows about the world. It has asked the kernel for all of it: the name of the computer, the list of processes, what is in `/`. `parcels` cannot look past the kernel. So the kernel needs no second computer. It only has to **give this process other answers**.

A process, or several, for which the kernel does that is called a **container**. Linux itself has no object with this name. There are two mechanisms, and tools put them together:

- **Namespaces** decide what a process can **see**: which processes, which files, which network. Lessons 02 and 03 are about them.
- **Control groups** decide how much it may **use**: memory, processor time, number of processes. That is Lesson 04.

![One kernel at the bottom. Above it four ordinary processes: a shop, a shell, and two processes called parcels. Around each parcels stands a dashed frame with its own answers: host name box, PID 1, its own root folder. All four send system calls to the same kernel.](../figures/28-01-view.svg "Four processes, one kernel. The dashed frames are answers, not walls.")

**A virtual machine** is the other way. A program there imitates a whole computer, with processor, memory and disk, and a complete second kernel boots on it. Your Ubuntu runs like that: Windows has a small virtual machine, and WSL lives in it.

| | Container | Virtual machine |
| --- | --- | --- |
| Kernel | The one of the host | Its own |
| Start | A process starts | A computer boots |
| Memory | What the processes need | That, plus a kernel and its services |
| Can bring another kernel version | No | Yes |

The **host** is the computer on which containers or virtual machines run. The start is measured quickly. We started a tiny program 200 times, first directly and then in a box. **Measured result**, on a busy computer: about 1.7 ms each directly, and 9 ms in a box. Most of the difference is work for the kernel, which has to make the new view and clean it up.

## 4. What does the supplier send, then?

A program needs more than one file. Chapter 17 showed `battery`, which refused to start on another server because a shared library was too old. So the supplier sends a complete root folder: the program, its libraries, its settings, all in one archive. Add a small text that says which command to start and with which environment, and you have an **image**.

Image and container relate like program and process:

| | Chapter 10 | Here |
| --- | --- | --- |
| Lies on the disk, does nothing | Program | Image |
| Is running, has a PID and an end | Process | Container |
| How many at once from one | Any number | Any number |

Ines starts a second box from the same folder. Look at the numbers:

```text
outside      inside
301284       1          parcels, the first box
301285       1          parcels, the second box
```

Two containers and one image. Each `parcels` believes that it is alone.

**What this buys you.** The image carries its own libraries, so the version on `web-03` no longer matters. That is why containers became popular: "it works on my computer" gets delivered together with the parts of that computer.

## 5. Trade-offs and misconceptions

- **"A container is a small virtual machine."** It is a process. If the kernel of the host crashes, all containers are gone. If an attacker can trick the kernel, the frame around the process does not help. Lesson 05 goes through that.
- **"An image contains an operating system."** It contains the files of one, such as the folders of Ubuntu, without a kernel. A program from an Ubuntu image runs on the kernel of a host with Debian, because the system calls are the same.
- **"Docker makes containers."** The kernel does. Docker, Podman and others fetch images, call the kernel, and keep a list. Your `box` will do the middle part in less than 150 lines.
- **An image ages.** The libraries inside do not get the updates of the host. If a hole is found in one of them, somebody has to build every image again that contains it.

**Limit.** "It is only a process" is true on Linux. On Windows and macOS, programs such as Docker Desktop start a virtual machine with Linux first, and the containers are processes in there. And a few tools give each container its own small virtual machine on purpose.

## 6. Knowledge Check

1. On a server, `ps` shows 214 processes. Then somebody starts three containers from the same image, each with four processes. The tool that started them has ended again. How many processes does `ps` show on the host now, how many kernels are running, and how many images are there?
2. A supplier writes: "Our program needs a system call that exists since Linux 7.0. No problem, we put Linux 7.0 into the image." The host has 6.18. What will happen, and what would you answer?
3. A shop runs two versions of the same database on one server, and each needs a different version of the same library. Would you use containers, virtual machines or neither? Name one fact from this Lesson for your choice, and one situation in which you would decide differently.

## 7. Micro-exercise

Your Ubuntu has a command that starts a process with another view, without `sudo`. Run `unshare --user --map-root-user --pid --fork --mount-proc --uts bash`. In the new shell, call `hostname lobby`, `hostname`, `id -u` and `ps -A`. Leave it open, and open a second terminal. Predict first: what do `hostname` and `id -u` say there? Then find the inner shell from outside with `ps -ef | grep bash`, and note both of its PIDs. Then call `ls ~` in the inner shell. A good answer is a table with four questions, the answer inside and the answer outside, and one sentence about which part of the view was **not** changed.

## 8. Feedback and correction

Send your table and answers with `READY`. The instructor will name a thing, such as the clock or the battery of a laptop, and ask whether a container has its own. If you wrote that a container "boots" or "has Linux inside", correct the sentence so that the word process stands in it.
