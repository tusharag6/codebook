---
sidebar_label: "01 · Address and port"
mdx:
  format: md
---

# Lesson 01 — It is running, and still refused

> **Chapter 24** · **Phase 1** · **Estimated time**: 20 min

## 1. Nobody there?

A small program on `web-04` knows which doors are open. Tomas writes a second program that asks it. He logs in on `web-04`, looks at the list of processes, and the first program is there. Then he starts his own:

```text
$ ./hello 57001
descriptor 3
connect: Connection refused
```

The computer is on. The program is running. Who has refused?

## 2. A pipe does not reach that far

In Chapter 11 two processes talked through a pipe. Somebody had to make the pipe first, and both processes got their end of it from the same parent. Two programs that were started on different computers have no common parent. So one of them must be able to say: "I want to speak with **that** program over there."

For that it needs two answers. Which computer? And which of the 200 processes on it? A PID would be a bad answer to the second question, because after each restart the program has a new one.

## 3. Address, port, connection

An **IP address** names a computer in a network, for example `127.0.0.1`. This one is special: it always means "this computer itself", and its name is `localhost`. The bytes never leave the machine. Everything in this Chapter works that way, and the calls are the same as for a computer 900 kilometres away. Newer addresses are longer, such as `::1`, which also means "this computer".

A **port** is a number from 0 to 65535, so it fits into two bytes. A program tells its kernel: "What arrives for port 57001 is for me." We say that it **listens** there. Some numbers are fixed by agreement: 22 for remote login, 80 and 443 for web pages. On most Linux systems, numbers below 1024 need special rights.

The program that waits is the **server**, and the one that calls is the **client**. When the call succeeds, there is a **connection**: two streams of bytes, one in each direction. The rules that both kernels follow are called **TCP**. They number the bytes, send lost ones again, and put them in order.

Your program holds its end of the connection as a **socket**, and a socket is a descriptor. You already know what to do with it:

```c
struct sockaddr_in to = {.sin_family = AF_INET, .sin_port = htons(57001)};
inet_pton(AF_INET, "127.0.0.1", &to.sin_addr);
int fd = socket(AF_INET, SOCK_STREAM, 0);
if (connect(fd, (struct sockaddr *)&to, sizeof to) == -1) return perror("connect"), 1;
write(fd, "door-07?\n", 9);
ssize_t got = read(fd, block, sizeof block);
```

The first two lines build the address: `inet_pton` turns the text into 4 bytes, and `AF_INET` means the older, short form. `SOCK_STREAM` asks for TCP. `socket` makes a descriptor that leads nowhere yet. `connect` does the calling. After it, `read` and `write` work as with a pipe, but one descriptor is enough for both directions.

**`htons`** means "host to network, short". The network wants the most valuable byte first, the big-endian order of Chapter 02. 57001 is 222 × 256 + 169, so the bytes must be 222, 169. In your memory they lie as 169, 222. Without `htons` you would call port 169 × 256 + 222 = 43486, and nobody would warn you.

## 4. Who refused

Now something listens on the port, and Tomas tries again:

```text
$ ./hello 57001
descriptor 3
17 bytes: open since 08:12
```

The first time, `socket` had worked too: descriptor 3 was there. `connect` failed. No program on the other side said no. It was the **kernel** over there. It looked for a listener on port 57001 and found none. The program that Tomas saw in the list was listening on another port. It is as if you called port 57002 in the figure below.

`ss` shows what the kernel knows. With `-l` it shows the listeners, and without it the connections:

```text
$ ss -ltn
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port
LISTEN 0      1          127.0.0.1:57001      0.0.0.0:*
$ ss -tn
ESTAB  0      0          127.0.0.1:49576    127.0.0.1:57001
ESTAB  0      0          127.0.0.1:57001    127.0.0.1:49576
```

One connection has two lines here, because both ends are on this computer. The client has a port as well. The kernel chose 49576 for it, only for this one connection.

![A client with address 127.0.0.1 and port 49576 is joined by two streams, one per direction, with a server at port 57001. Below, a call to port 57002 reaches the kernel, which finds no listener and answers refused.](../figures/24-01-connection.svg "The kernel refuses, not a program. It has nobody to give the call to.")

**What makes a connection unique?** All four values together: address and port of one end, address and port of the other. That is how the kernel gives every arriving byte to the right descriptor, even if a thousand clients talk to the same port.

## 5. Trade-offs and misconceptions

- **"Refused" is a good answer.** It comes at once and it tells you something: the computer is there, and nobody listens on this port at this address. Silence is much worse. Lesson 05 is about it.
- **A listener belongs to an address too.** A program that listens on `127.0.0.1` is not reachable from another computer. There the kernel answers "refused" as well, although `ps` and `ss` on the server show the program.
- **A connection is not a cable.** It exists only as notes in two kernels. If nobody sends anything, nothing travels between them.
- **The port does not say who is there.** Port 80 is an agreement and no proof. Any program with the right to do so can listen on it.
- **TCP does not hide anything.** Computers on the way can read the bytes. Encryption is a layer above, and not part of this Chapter.

**Limit.** On one computer there is no distance, and nothing gets lost. A call takes far less than a millisecond, and over an ocean about a tenth of a second. Your code stays the same, but each round of question and answer then costs that much.

## 6. Knowledge Check

1. Tomas forgets `htons` and wants port 4000. Which port does his program call? Show the two bytes in both orders.
2. A program on `web-04` is visible in `ps`. From `web-03`, a call to it is refused. Name two different causes. What would you look for in the output of `ss -ltn` on `web-04` in each case?
3. Two clients on the same computer both talk to `127.0.0.1` port 57001. Which of the four values are the same for both connections, and which one keeps them apart?

## 7. Micro-exercise

Work with the real tools first. In one terminal start `nc -v -l 127.0.0.1 0`. It prints the port that the kernel has chosen. In a second terminal start `nc -v 127.0.0.1 PORT` with this number, and type a line on both sides. In a third one, run `ss -tnp | grep PORT` and then `ls -l /proc/PID/fd` for one of the two processes. Then end both with Ctrl+C and call the port once more with `nc -v`. A good answer contains the four values of your connection, the descriptor that is a socket, and the sentence from the last call with the name of the one who said it.

## 8. Feedback and correction

Send your observations and answers with `READY`. The instructor will give you three lines of `ss` and ask who can reach whom. If you said that the program refused the call, go back to section 4 and say which program that should have been.
