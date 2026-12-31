---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 28 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — a process with a view

- **[What even is a container: namespaces and cgroups](https://jvns.ca/blog/2016/10/10/what-even-is-a-container/)** — Julia Evans, 2016. **What happened.** The author heard about containers and asked the simplest question first. Then she built the parts by hand in a shell. **Why it matters here.** She makes the same discovery as Tomas, with other commands. **Look for** the two numbers of the program `htop`, and say which list each one comes from. Her control group is of the old version 1.
- **[Setting the Record Straight: containers vs. Zones vs. Jails vs. VMs](https://blog.jessfraz.com/post/containers-zones-jails-vms/)** — Jessie Frazelle, 2017. **What happened.** The author was tired of having the same discussion again and again, and wrote down why a container is "not a real thing". **Why it matters here.** It explains what you gain and lose because Linux gives you parts and no finished object. **Look for** the comparison with Lego, and what follows from it for bugs.

## Lesson 02 — namespaces and process 1

- **[Restricted unprivileged user namespaces are coming to Ubuntu 23.10](https://ubuntu.com/blog/ubuntu-23-10-restricted-unprivileged-user-namespaces)** — Ijlal Loutfi, Canonical, 2023. **What happened.** Ubuntu decided that not every program may make a user namespace any more. **Why it matters here.** Your `box` depends on this feature, and this article is about its price. **Look for** the percentage from a report by Google, and what it counts.
- **[Tini](https://github.com/krallin/tini)** — project page. **What happened.** So many images started a program as process 1 that was not made for it that somebody wrote a tiny process 1 for all of them. **Why it matters here.** It solves two of the three duties from the Lesson. **Look for** the section "Why Tini?", and name the duty that is missing there.

## Lesson 03 — root folders and layers

- **[How containers work: overlayfs](https://jvns.ca/blog/2019/11/18/how-containers-work--overlayfs/)** — Julia Evans, 2019. **What happened.** The author wanted to draw a comic about layers, and tried everything out before. **Why it matters here.** It is section 4 of the Lesson, with two folders and one strange error message. **Look for** what she finds in the place of a deleted file.
- **[runc: several container breakouts due to internally leaked fds](https://github.com/opencontainers/runc/security/advisories/GHSA-xr7r-f8xq-vfvv)** — the makers of `runc`, 2024. **What happened.** A forgotten descriptor to a folder of the host was enough to leave a container. **Why it matters here.** It is the reason for rule 11 of Task 2. Read only "Impact" and "Attack 1". **Look for** the check that `runc` did not make after changing the working directory.

## Lesson 04 — limits

- **[Open-sourcing oomd, a new approach to handling OOMs](https://engineering.fb.com/2018/07/19/production-engineering/oomd/)** — Daniel Xu, Facebook, 2018. **What happened.** On servers that ran out of memory, the kernel sometimes acted so late that the machine stood still for half an hour. So Facebook wrote a program that acts earlier. **Why it matters here.** It shows what a limit per group does not solve. **Look for** what `oomd` measures, instead of asking how much memory is free.
- **[Assign Memory Resources to Containers and Pods](https://kubernetes.io/docs/tasks/configure-pod-container/assign-memory-resource/)** — Kubernetes documentation. **What happened.** In this exercise, a program asks for 250 MB and has a limit of 100. **Why it matters here.** You see your `-m` in a tool that many companies use. **Look for** the word that stands beside `exitCode: 137`, and for what Kubernetes does after it.

## Lesson 05 — what is shared

- **[The Dirty Pipe Vulnerability](https://dirtypipe.cm4all.com/)** — Max Kellermann, 2022. **What happened.** A customer complained about a damaged log file. Ten months later, the author had found a mistake in the kernel with which everybody could change files that they could only read. **Why it matters here.** It is a detective story about pipes and file pages, which you know from Chapters 11 and 15. Read "Corruption pt. I" to "Corruption pt. III". **Look for** the moment at which he stops suspecting his own program.
- **[Breaking out of Docker via runC, explaining CVE-2019-5736](https://unit42.paloaltonetworks.com/breaking-docker-via-runc-explaining-cve-2019-5736/)** — Yuval Avrahami, 2019. **What happened.** A program in a container could replace the tool on the host that had started it. **Why it matters here.** The tool stands with one foot in the box while it starts the command. Yours does too. Stop before the section "Exploitation". **Look for** which file in `/proc` led out.
- **[What is gVisor?](https://gvisor.dev/docs/)** — gVisor documentation. **What happened.** This project puts a second kernel, written as an ordinary program, between a container and the host. **Why it matters here.** It is a third way beside container and virtual machine. **Look for** what it costs, and for which programs it does not fit.

## After the Tasks

- **[Docker without Docker](https://fly.io/blog/docker-without-docker/)** — Thomas Ptacek, Fly.io. **What happened.** A hosting company accepts images from its customers and does not run them as containers. **Why it matters here.** It shows how thin the idea of an image is. **Look for** the shell script that downloads one, and for what they start instead of a container.
- **[Bocker](https://github.com/p8952/bocker)** — Peter Wilmott, 2015. **What happened.** Somebody rebuilt the most important commands of Docker in about 100 lines of shell. **Why it matters here.** Compare `bocker run` with your `box`. It needs root and is for reading, not for using. **Look for** the line that starts the command, and find each of your namespaces in it.
- **[Bubblewrap](https://github.com/containers/bubblewrap)** — a small finished tool for boxes without root rights, used by Flatpak. **What happened.** It began before ordinary users could make user namespaces, and had to protect itself in another way. **Why it matters here.** It is your `box` with the parts that you left out. **Look for** the section "Limitations", and name one risk that also holds for yours.
