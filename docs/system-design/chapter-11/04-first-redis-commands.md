---
sidebar_label: "04 · First redis commands"
mdx:
  format: md
---

# Lesson 04 — What can Redis tell you about one key?

> **Chapter 11** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

PulseShop has moved its public descriptions into Redis, so that all app servers share one cache. An engineer asks for the size guide and gets nothing back. One colleague says that it expired. Another says that Redis threw it out. A third says that nobody ever stored it.

Any of the three could be right. Which questions would you put to the server?

## 2. Why a cache of its own?

A **server** is a program that waits for requests and answers them. A **command** is one request, such as "store this" or "give me that". A **container**, used in the micro-exercise, is a packaged program that Docker, a tool for running containers, can start and throw away without installing Redis directly on your machine.

Until now your cache lived in the memory of one program. A restart empties it, and other servers cannot see it. **Redis** is a separate server that keeps named values in memory. Programs send it commands over the network and wait for the reply. A program does that through a **client**, a library that sends the command and turns the reply into a JavaScript value.

**What moving to Redis changes.** A read now crosses the network, so it takes longer than reading your own program's memory, but usually much less than building the answer from a database. All app servers see the same copies, and a restart of one app server no longer empties the cache. It also adds one more thing that can be slow or down, which Lesson 05 covers.

## 3. Four commands

`redis-cli` is a small program for typing commands by hand. This is a session about a museum, recorded on Redis 7. Lines after `>` are typed, the others are replies. Your `PTTL` numbers will be slightly lower depending on how fast you type.

```text
> SET museum:notice "open late" EX 20
OK
> GET museum:notice
"open late"
> PTTL museum:notice
(integer) 19547
```

After 20 seconds:

```text
> GET museum:notice
(nil)
> PTTL museum:notice
(integer) -2
> SET museum:motto ""
OK
> GET museum:motto
""
> PTTL museum:motto
(integer) -1
```

- `(nil)` means that no such key exists. The JavaScript library returns `null`.
- An empty string is a stored value. It is a hit.
- `PTTL` answers -2 for “no such key” and -1 for “exists, no deadline”.
- `EX` counts seconds and `PX` counts milliseconds. The value and its lifetime are stored in the same step.

![The key museum:notice exists for 20 seconds. After that GET returns nil and PTTL returns minus 2. The key museum:motto is stored later with an empty text. It exists, and PTTL returns minus 1 because it has no deadline.](../figures/11-04-key-life.svg "The dashed box is a key that does not exist. The empty text below it is a key that does.")

A fourth command, `INFO stats`, prints counters for the whole server. `expired_keys` counts keys removed because of their deadline. `evicted_keys` counts keys removed because memory was short. On a fresh container where only `museum:notice` expired and the `GET` above touched it, `INFO stats` reports `expired_keys:1` and `evicted_keys:0`.

**Reading the session.** `SET museum:notice "open late" EX 20` means: under the key `museum:notice`, store the text `open late`, and expire it after 20 seconds. `OK` confirms it. The colon in the key has no special meaning to Redis. It is a naming habit that groups related keys.

`PTTL` 19547 means that 19,547 ms (about 19.5 s) are left.

**From commands to code.** In Task 2 your program uses a client library instead of typing. The method names follow the commands (`get`, `set`, `pTTL`), options are written as an object, and `(nil)` arrives as `null`. The Task page has a short example to run.

## 4. When memory runs short

Redis treats an overdue key as absent as soon as a command touches it. In the background, Redis also checks random samples of keys with deadlines and removes overdue ones that nobody reads, so `expired_keys` can rise later than the deadline.

`maxmemory` is the memory limit. The setting `maxmemory-policy` decides what happens there: Redis either removes keys to make room, or refuses writes that need more memory with an error. Refusing, `noeviction`, is the default. With `allkeys-lru`, any key can be removed. Redis samples some keys at random and keeps a small pool of good candidates to approximate recency. The exact least recently used entry need not leave. The threshold is also an imperfect estimate of total process memory.

**Synthetic example.** You store 100 large values without a deadline and read the counters before and after.

| Counter | Before | After |
| --- | --- | --- |
| `expired_keys` | 1 | 1 |
| `evicted_keys` | 0 | 37 |

Thirty-seven keys left because of memory and none because of a deadline. The counters do not say which keys. A `GET` that returns `(nil)` does not say why.

**Same reply, different causes.** `(nil)` looks the same whatever made the key absent, so your program treats it as a miss. To find the cause you look at server counters and logs, because `GET` cannot tell you.

## 5. Trade-offs and misconceptions

- **Memcached** is another cache server for simple values. Redis adds data types, such as sorted sets that keep members ordered by a score, and can write its data to disk. For short strings that may be lost, both fit. Choose by the operations and the failure behavior you need.
- **A cache server can forget at any time.** Our lab switches storage on disk off, so a restart leaves it empty.
- **One server is not a ring.** This Chapter’s lab uses a single Redis. Redis Cluster divides keys among servers with 16,384 numbered slots, a different scheme from the ring in Lesson 02.

## 6. Knowledge Check

1. `GET guide` returned a text a moment ago. Now it returns `(nil)` and `PTTL` returns -2. Name two possible causes, and say which counter would support each.
2. `GET guide` returns `""`. Should your program ask the database? Explain.
3. PulseShop wants a list of the ten best-selling products, always sorted by sales. Does that change the choice between Memcached and Redis? Why?

## 7. Micro-exercise

Predict every reply first. With Docker Desktop running, start a disposable server with `docker run --rm -d --name redis-tryout redis:7-alpine`. Open a prompt with `docker exec -it redis-tryout redis-cli`. Store one key with a deadline and one without. Check `GET`, `PTTL` and `INFO stats`. (`--rm` deletes the container when it stops, `-d` runs it in the background and `-it` connects your keyboard to it.) Type `exit`, then clean up with `docker stop redis-tryout`. Without Docker, compare your predictions with the session above. Write down one reply that surprised you.

## 8. Feedback and correction

Send your predictions, the replies and your answers with `READY`. The instructor will check that you keep “expired”, “evicted” and “never stored” apart.
