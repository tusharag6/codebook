---
sidebar_label: "05 · What is shared"
mdx:
  format: md
---

# Lesson 05 — Root, but not over the clock

> **Chapter 28** · **Phase 1** · **Estimated time**: 20 min

## 1. The supplier has a wish

The supplier of `parcels` calls. The program prints labels with the date, and it wants to correct the clock if that is wrong. "It does not work in your box, although we are root there. Please start it with the option `--privileged`. Everybody does that." Tomas tries it first:

```text
$ box root bash
$ id -u
0
$ hostname door-99; hostname
door-99
$ date -s 2030-01-01
date: cannot set date: Permission denied
```

The same user 0 may change the name of the computer and may not touch the clock. Is that a bug in the box?

## 2. Root over what?

`root` used to be a single yes or no. Linux has cut its power into pieces. Each piece is a **capability**. This kernel knows 41 of them, such as `CAP_SYS_TIME` for the clock, `CAP_KILL` for signals to processes of others, and `CAP_SYS_ADMIN` for a long list of things, mounts included. A process has a set of them, one bit each:

```text
$ grep CapEff /proc/self/status        in Ines's shell
CapEff:	0000000000000000
$ grep CapEff /proc/self/status        in the box
CapEff:	000001ffffffffff
```

In the box all 41 bits are set, and the clock still says no. **A capability counts only for things that belong to your user namespace.** The host name of the box belongs to the box. There is only one clock, and it belongs to the namespace of the host. There, this "root" is still the user 1000, with nothing at all.

`--privileged` of Docker is something else. Docker is usually started by the real root and first takes most capabilities **away** from a container. This option gives all of them back, and access to the devices. Then the supplier's program could read every disk of `web-03` as well.

## 3. What nobody has a copy of

Lesson 01 said that a container gets other answers. For many questions there is only one answer:

| Shared by all containers | What that means |
| --- | --- |
| The kernel, with all its bugs | One system call with a hole in it is a door for every box |
| The clock, the kernel settings in `/proc/sys` | A box must not change them |
| Load, `MemTotal`, version of the kernel | A box can read them, and learns something about its neighbours |
| The files of the image in the kernel's memory | If two boxes read the same file of the same layer, they read the same bytes |

![On the left two boxes side by side, each with its own processes, files, name and network. All arrows from both boxes lead down into one wide field, the kernel, with clock, drivers, file memory and more than 300 system calls. On the right a virtual machine, which has its own kernel and only a narrow arrow to the host.](../figures/28-05-shared.svg "Everything that is orange exists once. A mistake there is a mistake in every box.")

**The last row had consequences.** In March 2022, Max Kellermann published *Dirty Pipe*. He had looked for the reason why some log files of customers were damaged. A mistake in the kernel let any process write into file pages that it was only allowed to read. No namespace helps against that.

## 4. Three doors, and who had left them open

Containers were left again and again, and mostly in one of three ways:

- **A bug in the kernel.** *Dirty Pipe* is an example. The repair is an update of the **host**, not of the image.
- **A bug in the tool that starts the container.** In February 2019 it became known that a program in a container could overwrite `runc` itself on the host, and wait until root starts it the next time. In January 2024, `runc` had left a descriptor to a folder of the host open. Your Task has a rule against that.
- **A door that you open yourself.** Somebody binds `/` of the host into a container, because it is practical. Somebody uses `--privileged` for a clock.

So the tools add more. They take capabilities away. They use **seccomp**, a filter that forbids system calls. The usual one of Docker blocks about 44 of more than 300. And they run without root, as your `box` does. Then even a program that gets out is only the user 1000.

**What does `parcels` need for its labels?** The right date. The host keeps the clock right, for everybody. The program only has to read it. The answer to a wish for more rights is the question: what for?

## 5. Trade-offs and misconceptions

**The network, in short.** A new network namespace has one connection, `lo`, which leads to itself, and it is even switched off. So your box reaches nobody, and nobody reaches it. Other tools make a pair of virtual network cards, put one end into the box, and forward ports of the host to it, much like your program from Chapter 25.

- **"The container is not isolated because it is not perfect."** Compare it with the same program without a container: that one sees all processes, all readable files and the network. A box takes most of that away, at a very low price.
- **"Then we put everything into virtual machines."** Their border is smaller, because the guest talks to virtual hardware and not to 300 system calls. You pay with a kernel each and a slower start. gVisor lies between: its own kernel, an ordinary program, stands between the container and the host.

A simple rule for the decision is the question **who wrote the program**:

| Code from | Enough is often |
| --- | --- |
| Yourself | A process with its own user, and limits |
| A supplier you know | A container with few rights |
| Strangers, such as programs that customers upload | A virtual machine, or a kernel in between |

**Limit.** This table is a judgement. It leaves out what the program can reach, such as the only copy of all customer data.

## 6. Knowledge Check

1. For each of these, say whether a program in your `box` can do it, and which line of this Chapter decides: change its own working directory; load a driver into the kernel; read how long the host has been running; end a process of the same user on the host.
2. A hole is found in the library that unpacks pictures, and another one in the kernel. 30 containers from 6 images run on 2 hosts. How many things must be built or updated for each hole, and what must be restarted?
3. A supplier's program must receive data from a card reader at `/dev/ttyUSB0`. They ask for `--privileged`. Write the smallest permission that you would give instead, and one thing that the program could still do with it.

## 7. Micro-exercise

Rank and defend. A company wants to run these four on one server: (a) the shop that it has written itself; (b) a program that turns the uploaded pictures of customers into small ones; (c) a program that customers may write themselves, to calculate a price; (d) the tool that starts new containers when the others are too slow. Order them by the possible damage if somebody takes control of the program. Then give each one a process with limits, a container or a virtual machine, and the smallest network and folders that it needs. A good answer names for each what stands **behind** the wall if it breaks, and changes the order for at least one program after a second look, with the reason.

## 8. Feedback and correction

Send your ranking and answers with `READY`. The instructor will take over one of your four programs in their mind and tell you what they try next. You say which mechanism from Lessons 02 to 05 answers. If you called a container "secure" or "insecure", correct it: say against whom, and what that person would still have to find.
