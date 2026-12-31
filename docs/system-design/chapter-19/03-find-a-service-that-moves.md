---
sidebar_label: "03 · Find a service that moves"
mdx:
  format: md
---

# Lesson 03 — The address was right a minute ago

> **Chapter 19** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

The orders service calls the catalog at `10.0.4.17`. That address is in a settings file. During a busy evening the platform starts two more catalog servers and replaces a broken one. The new servers get no traffic, because nobody edits the file at 9 p.m. The replaced one still gets a third of the calls, and all of them fail.

`10.0.4.17` is an **IP address**, the number that identifies a machine on a network. In the lists below, the `:3000` after an address is the **port**, which picks out one program on that machine.

## 2. Why can the address not stay in a file?

Servers today come and go by themselves. They are added under load, moved after a failure and replaced on every release. Each new copy usually gets a new address. A file that a person edits is always behind.

A copy of a service that is running at one address is an **instance**. Callers do not want an instance. They want "the catalog". Turning a service's name into the addresses of working instances is **service discovery**.

## 3. A list that keeps itself up to date

The heart of it is a **service registry**, a small database that maps names to live addresses:

It is like a staff list at a front desk that is updated as people arrive and leave, and not once a year.

```text
catalog -> 10.0.4.21:3000, 10.0.4.35:3000, 10.0.4.36:3000
orders  -> 10.0.4.12:3000, 10.0.4.13:3000
```

An instance is added when it starts. It must be removed when it stops, even if it crashed and could not say goodbye. A common way is a **heartbeat**. The instance reports "still alive" every few seconds, and an entry that is not renewed expires. Other systems let the platform check each instance and update the list.

Think of a heartbeat as a rule of the form "if I do not hear from you, I assume you are gone". It needs no goodbye message, which matters because a crashed program cannot send one.

Who reads the list? There are two designs.

![Client-side: orders asks the registry for the addresses of the catalog and then calls an instance itself. Server-side: orders calls a load balancer, which knows the list and picks the instance.](../figures/19-03-two-designs.svg "Blue is the part that chooses the instance. Left it is the caller, right it is something in the middle.")

- With **client-side discovery** the calling service asks the registry, keeps the list in memory and picks an instance itself. One step less on the way, but every caller, in every language, needs this logic.
- With **server-side discovery** the caller uses one stable name, and something in the middle picks the instance. The caller stays simple. The middle part becomes one more thing on every call's path.

Follow one call in each design. Client-side: orders asks "where is catalog?", receives three addresses, picks `10.0.4.35` and calls it. Server-side: orders calls the name `catalog`, the load balancer receives the call, picks an instance and passes the call on. In both, someone has to hold the list; the designs differ in who.

You have already used a very small form of discovery. In the Docker Compose file of Chapter 05, the name `a` led to the right container. Kubernetes, a system that runs containers on many machines, is an example of the server-side design. It gives each service a stable name and address and keeps the list of instances behind it.

## 4. How long can the list be wrong?

An instance crashes without a word. Follow the news. **Theoretical estimate**, with synthetic settings.

| Setting | Value |
| --- | --- |
| Heartbeat | every 5 s |
| Entry expires after | 15 s without a heartbeat |
| Callers refresh their list | every 10 s |

| Time | Event |
| --- | --- |
| 0 s | last heartbeat of instance C |
| 1 s | C crashes |
| 15 s | the registry removes C |
| up to 25 s | the last caller refreshes its list |

**Adding it up.** The registry waits 15 s from the last heartbeat at 0 s. A caller that refreshed just before 15 s will not look again until almost 25 s. The crash was at 1 s, so the dead address can be used for up to `25 − 1 = 24` s.

In the worst case some callers use a dead address for 24 s after the crash. With three instances and equal turns, each caller sends a third of its calls there until its list changes.

![Instance C crashes at 1 second. The registry lists it until 15 seconds. The slowest caller keeps it in its list until 25.](../figures/19-03-stale-list.svg "Theoretical estimate. Bad news travels in steps, and each step adds its own waiting time.")

You can shorten the times. A shorter expiry removes a dead instance sooner, and also removes a healthy one that paused for a moment. It needs more frequent heartbeats, which cost more traffic. Faster heartbeats alone, with the same expiry, would not shorten this wait. No setting reaches zero. The registry holds reports from the past, so there is always a gap between a crash and the news of it. So the caller needs a plan of its own: a short connection timeout (give up quickly if the connection does not open), one more attempt at a **different** instance for reads, and a pause before it uses the bad one again. Chapter 05 showed the same behaviour in NGINX. Discovery tells you who was alive recently, never who is alive now.

Now the registry itself fails. New instances cannot be found, but the catalog is still running. A caller that keeps its last list goes on working for hours. A caller that treats "no answer" as "no instances" stops everything at once. The first choice may use a few dead addresses. The second turns a small failure into a complete outage.

## 5. Trade-offs and misconceptions

- **"DNS already does this."** A name in DNS can point to several addresses, and for slowly changing services that is enough. But answers are cached at several levels, as Chapter 02 showed, and some programs keep the first answer until they restart.
- **An empty list needs suspicion.** Removing one of three instances is normal. All fifty vanishing in one second more likely means that the registry or the check is broken. Some systems then ignore the health information and use everyone they know.
- **Registered is not the same as ready.** An instance that adds itself before its cache or database connection works will receive calls it cannot answer.
- **The registry is shared by everything.** That makes it one of the few parts that can stop all services together. Run several copies, change it slowly, and try a restart of it before you need one.
- With three services that rarely move, stable names in front of a load balancer are enough. Add a registry when instances change faster than people can follow.

## 6. Knowledge Check

1. Change the settings to a 2 s heartbeat, expiry after 6 s and a refresh every 5 s. What is the longest time a caller can use a dead address, counted from the last heartbeat? What new problem might you see with a busy instance that pauses for 7 s?
2. An instance crashes, and at the same moment the registry becomes unreachable. Compare a caller that keeps its last list with one that empties it. Which one serves more customers in the next five minutes, and what does it need in order to cope with the dead address?
3. Fifty services are written in four languages. Which discovery design would you choose, and what do you accept in return?

## 7. Micro-exercise

Draw a timeline for a planned stop of one instance. It first leaves the registry, then waits, then stops. Use the settings from the table in Section 4. Calculate how long the wait must be so that no caller meets a closed address.

## 8. Feedback and correction

Send your timeline and answers with `READY`. The instructor will check that you add up every place where an old list can live, that the caller has its own plan for a dead address, and that an unreachable registry is not read as an empty one. Correct any step that assumes a crash is announced.
