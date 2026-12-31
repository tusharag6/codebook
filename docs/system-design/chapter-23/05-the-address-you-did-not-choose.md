---
sidebar_label: "05 · The address you did not choose"
mdx:
  format: md
---

# Lesson 05 — The address you did not choose

> **Chapter 23** · **Phase 1** · **Estimated time**: 25 min

## 1. PulseShop incident

Sellers can add a product photo by pasting its address. The app server downloads the photo. One seller's upload fails with the message "Not an image. The page is titled Refund console". That console is an internal page. Nobody outside the company network can open it. The app server just did.

So a visitor types an address, and a machine inside PulseShop's network opens it. An **internal** page is one that only machines inside that network can reach.

## 2. Why is your own server the target?

In Lesson 04 another site used the buyer's browser. Here a visitor uses your server. It is the confused deputy again, and this deputy is much stronger. It sits inside your network and can reach machines that no visitor can.

This is **server-side request forgery**, or SSRF. A visitor supplies an address, and your server makes the request with its own reach. The visitor never needs a password for the internal page if that page trusts everybody inside the network.

A feature as harmless as "add a photo from a link" is enough. So are link previews and any field where a visitor gives a callback address.

![A seller outside the network cannot reach the refund console. The seller gives an address to the app server, which is inside the network, and the app server opens the refund console or the metadata service.](../figures/23-05-deputy.svg "The wall stops the seller. It does not stop the app server, and the seller chooses where the app server goes.")

## 3. Decide where your server may go

The best defence is that visitors do not supply addresses at all. If photos live in one known store, accept only a photo ID and build the address yourself. If a few partners host photos, keep a list of their exact names.

A list of allowed names is called an **allowlist**. It is the deny-by-default rule of Lesson 02 applied to addresses.

Sometimes any public address must work. Then these steps belong together, because each one closes a gap that the others leave.

A **host name** is the readable name in an address, such as `cups.example`. Looking it up in DNS, as in Chapter 02, gives numeric **IP addresses**, in the IPv4 form such as `10.0.0.8` or the IPv6 form such as `::1`.

1. Allow only addresses that start with `http` or `https`. Other kinds can read local files or talk to other programs.
2. Look up the host name yourself and check every address it returns.
3. Refuse any address that is not **public**, meaning not reachable from the open internet. The table lists the usual ones.
4. Connect to the address you just checked, not to the name. Keep the original name for the HTTPS certificate check.
5. Do not follow a **redirect**, a reply that sends the caller to another address. If you must, repeat all steps for it.

| Refuse | Example | What is there |
| --- | --- | --- |
| Loopback | `127.0.0.1`, `::1` | The server itself |
| Private | `10.0.0.8` | Machines inside your network |
| Link-local and cloud addresses | `169.254.169.254`, on AWS also `fd00:ec2::254` | The cloud's **metadata service**, which can hand a machine its own **credentials**, the proof of identity that lets their holder act as that machine |
| IPv4 written inside IPv6 | `::ffff:127.0.0.1` | Any of the above in another spelling |

**Assumptions and limits.** This is a teaching list, not the complete set of special addresses. Use a maintained library for the classification. Also limit time and size, and block the downloading machine from internal addresses in the network itself. Then a mistake in the code reaches nothing.

## 4. Four addresses against a simple check

**Theoretical example.** The first version of the app reads the text of the address and refuses `localhost` and anything that begins with `10.`. The names are invented.

| Submitted address | Simple check | Where the server ends up |
| --- | --- | --- |
| `http://10.0.0.8/` | Refused | Nowhere |
| `http://cups.example/a.jpg`, and the name points to 10.0.0.8 | Accepted | Refund console |
| `http://mugs.example/a.jpg`, a public server that redirects to 169.254.169.254 | Accepted | Metadata service |
| `http://pots.example/a.jpg`, whose address changes | Accepted | Refund console |

The text of an address does not say where it leads. The last row survives even a check of the looked-up address, if the app looks it up twice.

**Reading the times.** The first lookup is used for the check and the second for the connection, 50 ms later. The owner of `pots.example` answers them differently. This trick is often called **DNS rebinding**.

```text
12:00:00.000  check      pots.example -> 203.0.113.20   public, accepted
12:00:00.050  connect    pots.example -> 10.0.0.8       private, too late
```

The owner of a name decides what it points to, and may change the answer between two questions. Step 4 removes the second question.

Now go through the table with the five steps. Row two stops at step 3. Row three stops at step 5. Row four stops at step 3 or connects to the public address it checked, because of step 4.

## 5. Trade-offs and misconceptions

- **"Only our own staff can use this form."** One stolen staff session then reaches everything that the server can reach.
- **"We never show the reply, so nothing leaks."** The time a request takes, or a different error message, can still reveal which internal machines exist. A request can also change something.
- **A strict list costs flexibility.** Each new partner needs a change. That is a good price when there are five partners and a bad one when there are five thousand.
- **Removing the feature is a real option.** A photo sent directly from the browser needs no download by your server.
- **Internal pages should ask who is calling.** Being inside the network is not proof of permission, as Lesson 01 said.

## 6. Knowledge Check

1. PulseShop wants to preview any web page a seller links to. Who is the deputy, what can it reach that the seller cannot, and which response from Lesson 01 would you consider before writing any checks?
2. A teammate checks the looked-up address, then passes the original link to a download library. Which two rows of the table can still succeed? Explain what the library does that the check did not see.
3. A photo host is on your list of partners. Name one way in which a request to it could still end at an internal machine.

## 7. Micro-exercise

Draw the steps for a seller who submits `http://10.0.0.8/admin` as a product photo address, then mark who has the power, who wrote the address and the earliest step at which your code could refuse.

## 8. Feedback and correction

Send your drawing and answers with `READY`. The instructor will give you one new address and ask which step stops it.
