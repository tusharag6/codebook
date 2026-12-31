---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 09 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — headers

- **[tar(5)](https://man.freebsd.org/cgi/man.cgi?query=tar&sektion=5)** — FreeBSD manual pages. **What happened.** The authors of another `tar` have written down all forms of the header that they have met. **Why it matters here.** It is your table, with everything the Lesson left out. **Look for** the ways to store a name with more than 100 letters, and count them.
- **[pax, the standard](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/pax.html)** — The Open Group, 2024. **What happened.** A committee described the format so exactly that different makers can build it. **Why it matters here.** You write such a description in the design. **Look for** the table "ustar Header Block", and see how each field gets a rule.

## Lesson 02 — walking

- **[A better zip bomb](https://www.bamsoftware.com/hacks/zipbomb/)** — David Fifield, 2019. **What happened.** The author built a `zip` of 42 KB that unpacks to 5.5 GB, in one step. **Why it matters here.** The format `zip` has a table of contents, and the trick uses it. **Look for** why this trick is not possible with the simple row of `tar`.
- **[tarfile](https://docs.python.org/3/library/tarfile.html)** — Python documentation. **What happened.** The library in a widely used language can do everything that your tool can. **Why it matters here.** You can compare it function by function. **Look for** the part about extraction filters, and what `data` refuses.

## Lesson 03 — checksums

- **[When the CRC and TCP Checksum Disagree](https://conferences.sigcomm.org/sigcomm/2000/conf/paper/sigcomm2000-9-1.pdf)** — Stone and Partridge, 2000. **What happened.** Two researchers collected damaged packets from real networks and searched for the causes. **Why it matters here.** It is about a simple sum, as in `tar`. **Look for** the parts of a computer that damaged the data.
- **[How both TCP and Ethernet checksums fail](https://www.evanjones.ca/tcp-and-ethernet-checksums-fail.html)** — Evan Jones, 2015. **What happened.** At Twitter, damaged packets passed two checks and landed in a store. The errors went on after the broken device had been replaced. **Why it matters here.** A device on the way calculated a new, correct checksum for damaged data. **Look for** the place where this happens, and what the author asks of every new format for the network.

## Lesson 04 — hostile numbers

- **[Pulling JPEGs out of thin air](https://lcamtuf.blogspot.com/2014/11/pulling-jpegs-out-of-thin-air.html)** — Michal Zalewski, 2014. **What happened.** The author of a fuzzer gave it a file with the word `hello`. After about six hours it had made its first valid picture. **Why it matters here.** It is a clever version of your Experiment. **Look for** the kind of check that stops this fuzzer, and think of your checksum.
- **[A better zip bomb](https://www.bamsoftware.com/hacks/zipbomb/)** — David Fifield, 2019. **What happened.** Behind the construction, the part "Discussion" says how a program can recognize such a file. **Why it matters here.** Each length is correct, and the result is hostile. **Look for** why recognizing it is not enough, and which limits the author recommends.

## Lesson 05 — paths

- **[Zip Slip](https://security.snyk.io/research/zip-slip-vulnerability)** — Snyk, 2018. **What happened.** A security company found the same mistake in libraries of many languages and warned the makers first. **Why it matters here.** The page shows the wrong lines and the repair. **Look for** the example in a language that you know, and check whether the repair holds for all three ways of the Lesson.
- **[Tarfile: Exploiting the World](https://www.trellix.com/blogs/research/tarfile-exploiting-the-world/)** — Trellix, 2022. **What happened.** Researchers believed they had found a new mistake in Python. It was 15 years old. **Why it matters here.** A warning in the documentation did not help. **Look for** the two lines that put the path together.
- **[CVE-2021-32803 in node-tar](https://github.com/advisories/GHSA-r628-mhmh-qjhw)** — GitHub Advisory, 2021. **What happened.** The library `tar` for Node remembered which folders it had already checked. Then a folder was replaced by a symlink. **Why it matters here.** You have probably used this library through `npm`. **Look for** the order of the entries, and find the test in Task 3 that repeats it.

## After the Tasks

- **[tar.c](https://git.suckless.org/sbase/file/tar.c.html)** — suckless. **What happened.** A small group writes simple versions of the standard tools. **Why it matters here.** It is your Tasks 1 to 4 in one file. **Look for** what it does with a name that contains `..`, and with a header whose checksum is wrong. You may find a difference.
- **[Traversal-resistant file APIs](https://go.dev/blog/osroot)** — Damien Neil for the Go team, 2025. **What happened.** The language Go got a function that opens a folder and lets nothing out of it. **Why it matters here.** It is your walk with `openat` as a finished library. **Look for** the attack with the exchanged link, and for the systems on which the promise is weaker.
