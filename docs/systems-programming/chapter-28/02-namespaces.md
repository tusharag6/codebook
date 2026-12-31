---
sidebar_label: "02 · Namespaces"
mdx:
  format: md
---

# Lesson 02 — Process 1 does not listen

> **Chapter 28** · **Phase 1** · **Estimated time**: 25 min

## 1. Please stop

The first `parcels` shall make room for a new version. Ines does what Chapter 12 taught, and asks politely:

```text
$ kill 301284
$ ps -o pid,args -p 301284
    PID COMMAND
 301284 parcels
```

`kill` reported no error, and `parcels` has no signal handler. TERM should have ended it. It is still there. Outside of the box, the very same program ends at once.

## 2. Two numbers for one process

The kernel keeps a file with the state of each process, and one of its lines explains this:

```text
$ grep NSpid /proc/301284/status
NSpid:	301284	1
```

`parcels` has two PIDs. For the host it is 301284. For itself it is 1. And process 1 is special: you met it in Chapter 10 as the one that adopts orphans. If it ends, everything ends. So the kernel protects it. **A signal for which process 1 has made no signal handler is thrown away.**

But why does it have two numbers at all?

## 3. A namespace is a list of answers

A number such as 1 means nothing without a list in which you can look it up. The kernel used to have one list of processes. Now it can have several, and each process belongs to one of them. Such a list is a **namespace**. There is one kind for each kind of answer:

| Kind | The process gets its own |
| --- | --- |
| `uts` | Name of the computer |
| `pid` | Numbers of the processes. They start at 1. |
| `mnt` | Mounts: which folder tree stands where (Lesson 03) |
| `net` | Network connections, addresses and ports |
| `user` | Numbers of users, and the rights that go with them |
| `ipc` | Some older kinds of shared memory and queues |
| `cgroup` | View of the control groups (Lesson 04) |

An eighth, `time`, is about the time since the start, and rarely used. The clock itself is in none of them.

`/proc/PID/ns` holds one symbolic link per kind, with the number of the namespace. Here are Ines's shell and the two boxes:

```text
        shell              parcels            second parcels
uts     uts:[4026532222]   uts:[4026532226]   uts:[4026532358]
pid     pid:[4026532223]   pid:[4026532291]   pid:[4026532360]
time    time:[4026531834]  time:[4026531834]  time:[4026531834]
```

**Equal numbers mean the same namespace, and therefore the same answers.** With this you can say exactly how far two processes are separated.

![Two lists of processes. The host's list contains 301281 box, 301284 parcels and 301290 bash. The inner list contains 1 parcels and 2 bash. Lines connect 301284 with 1, and 301290 with 2. The process box has no entry in the inner list.](../figures/28-02-pid.svg "The host sees everybody. The inner list has no line for box, so inside there is no way to name it.")

The PID namespaces lie inside of each other. The host sees all processes of the box, under its own numbers. The other direction does not work.

A program asks for new namespaces with the system call `unshare`. This small one gives itself another host name:

```c
if (unshare(CLONE_NEWUSER | CLONE_NEWUTS) < 0 || sethostname("lobby", 5) < 0) {
    perror("lobby");
    return 1;
}
```

The host keeps its own. If you leave `CLONE_NEWUSER` out, you get `Operation not permitted`. Normally, only root may do this. **The user namespace is the key to the others**: inside of it you have the rights of root, but only over things that belong to this namespace.

## 4. Who are you in there?

A new user namespace knows nobody. Whoever asks for a number gets 65534, "nobody". So somebody has to write down which number inside stands for which number outside. The tool `unshare` does that, and `strace` shows how:

```text
$ strace -f unshare --user --map-root-user --pid --fork --mount-proc true
…
unshare(CLONE_NEWNS|CLONE_NEWUSER|CLONE_NEWPID) = 0
clone(…) = 185398
[pid 185398] openat(AT_FDCWD, "/proc/self/uid_map", O_WRONLY) = 3
[pid 185398] write(3, "0 1000 1", 8)    = 8
[pid 185398] openat(AT_FDCWD, "/proc/self/setgroups", O_WRONLY) = 3
[pid 185398] write(3, "deny", 4)        = 4
[pid 185398] openat(AT_FDCWD, "/proc/self/gid_map", O_WRONLY) = 3
[pid 185398] write(3, "0 1000 1", 8)    = 8
```

`0 1000 1` means: starting with 0 inside and 1000 outside, 1 number. So user 0 in the box is you, and a file that this "root" makes belongs to user 1000 on the host. The kernel demands the `deny` first, or a process could get rid of a group that forbids it something.

**The `clone` in the middle is important too.** It is what `fork` uses. `unshare` does not give the caller a new PID. **Its next child is the first process in the new namespace, with the number 1.** Later children follow there.

## 5. Trade-offs and misconceptions

Being process 1 brings three duties and dangers:

- **It must want to stop.** Without a handler for TERM, only KILL from outside works, and the program cannot clean up. `docker stop` sends TERM, waits 10 seconds, and then sends KILL. That is why some containers take so long to stop.
- **It gets the orphans.** If it never calls `wait`, zombies collect. Some images therefore start a tiny program such as `tini` as process 1. It passes signals on and collects the dead.
- **If it ends, all the others get KILL.** That is good for cleaning up, and bad for a script that starts a server in the background and then comes to its end.

And three sentences you will hear:

- **"In the container I am root, so I can do everything."** You are root over your namespaces. The clock and the disks of the host do not belong to them.
- **"Containers cannot see each other because they are containers."** They cannot because their numbers under `/proc/PID/ns` differ. Two containers can share a namespace on purpose, for example one network.
- **"`/proc` shows the truth."** It shows the processes of one PID namespace. In a new namespace you have to mount a new `/proc`, or you still read the old list. `--mount-proc` did that above.

**Limit.** Some systems restrict user namespaces for ordinary users, because attackers used them to reach holes in the kernel. Your Ubuntu in WSL allows them. Elsewhere, `box` may need root.

## 6. Knowledge Check

1. In a box, a shell script runs as process 1. It starts a server and waits for it with `wait`. The server starts a helper, and then crashes. Which process becomes the parent of the helper, and what happens to the helper when the script ends?
2. Two processes in two boxes have the same number for `net` and different ones for `pid`, `mnt` and `user`. The first is a server on port 8080. Can the second connect to it at `127.0.0.1`? Can it end the first with `kill`? Give the reason for each.
3. A tool calls `unshare(CLONE_NEWUSER | CLONE_NEWPID)`, writes the maps, and calls `getpid()`. Then it calls `fork` twice, and both children stay alive. Which PIDs do the three processes see for themselves?

## 7. Micro-exercise

Start `unshare --user --map-root-user --pid --fork --mount-proc bash`. In this shell, start `sleep 500 &`, and then a second shell with `bash`. Predict the effect of each step before you do it. From the second shell: `kill 1`, then `kill -9 1`, and look with `ps`. From another terminal: find the first inner shell and send it `kill -9` under its number on the host. What is left of `sleep 500`? A good answer has four predictions, four results, and for each mismatch the rule from this page that explains it. In the end `ps -ef | grep "sleep 500"` must show nothing but your `grep`.

## 8. Feedback and correction

Send your list and answers with `READY`. The instructor will give you the links of two processes from `/proc`, and you say what they can see and do to each other. If you explained section 1 with "the container protects its programs", correct it: say which process has this protection, from whom it comes, and which signal gets through.
