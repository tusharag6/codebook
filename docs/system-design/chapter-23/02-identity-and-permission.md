---
sidebar_label: "02 · Identity and permission"
mdx:
  format: md
---

# Lesson 02 — Signed in is not allowed in

> **Chapter 23** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

Buyer c-7 opens `/orders/1041` to see a receipt. Out of curiosity they change the number to `1042`. The page loads. It shows a stranger's name, address and birthday present. Every login check worked. The buyer really was signed in.

A **login check** asks whether the person is signed in. It passed here because the question it asks was answered correctly. Nothing asked whether order 1042 belongs to that person.

## 2. Why two questions, not one

**Authentication** answers "who is making this request?" **Authorization** answers "may this caller do this action to this object?" The first can be settled once, at the start of a request. The second depends on the object, so the app can only answer it after it knows which order is involved.

At an airport, showing your passport proves who you are. The boarding pass decides which plane you may board. A valid passport does not get you onto any flight you like.

OWASP calls the incident **broken object level authorization**. It is first in their 2023 list of API risks. The app took an identifier from the caller and looked it up without asking whose it was.

The names are easy to mix up, so say them in full. **Authentication** checks identity. **Authorization** checks permission.

## 3. A rule compares three things

Start with how the app knows the caller. After a correct password, PulseShop creates a new **session ID** and stores a small record under it. The ID must be impossible to guess, so it comes from a generator made for secrets, such as 16 bytes from Node's `randomBytes`, never `Math.random()`. It is always new at login. If the browser kept an ID from before, somebody who had planted that ID would now share the login.

A **cookie** is a small value that a website asks the browser to store and send back with later requests. The session ID works like a numbered wristband at an event: the band says nothing by itself, and the organiser looks the number up.

```text
session record   "k3x9…f1"  ->  { kind: "customer", id: "c-7" }
Set-Cookie: session=k3x9…f1; HttpOnly; Secure; SameSite=Lax
```

`HttpOnly` stops scripts in the page from reading the cookie. `Secure` sends it only over HTTPS. Lesson 04 explains `SameSite`.

**HTTPS** is HTTP sent over an encrypted connection. Without it, anyone on the path, for example on a shared Wi-Fi network, could read the cookie and use it.

The browser returns the cookie on later requests. The app looks up the record and now has a **principal**, the verified identity behind this request. That finishes authentication. Nothing has been allowed yet.

An authorization rule then compares the **principal**, the **action** and the **object**.

In words: the **principal** is who, the **action** is what they want to do, such as read or cancel, and the **object** is the particular thing, such as order 1042.

```ts
// Allowed to read a parcel? Compare the caller with this parcel.
principal.kind === "courier" && parcel.courierId === principal.id
```

Read it as two conditions joined by "and": the caller is a courier, and this parcel is assigned to that very courier. If either is false, the rule does not match.

Every value in that comparison must come from a place the caller cannot edit. The principal comes from the session record. The owner comes from the database row. A `customerId` in the query string is only a claim made by a stranger.

**Deny by default** means the code grants access only when a named rule matches. The opposite style lists who is forbidden, and every forgotten case becomes a door.

It works like a guest list. A name that is not on it stays out, including names that nobody thought about when the list was written.

**Assumptions and limits.** The principal is only as good as the login. If someone copied the cookie, the app sees a normal buyer and the rule happily says yes. Lesson 06 returns to that problem.

## 4. One request, two gates

**Theoretical example.** Buyer c-7 asks for order 1042, which belongs to c-8.

| Step | Question | Evidence used | Result |
| --- | --- | --- | --- |
| 1 | Who is calling? | Session record for the cookie | Customer c-7 |
| 2 | Does order 1042 exist? | Database row | Yes, owner is c-8 |
| 3 | Does any rule let customer c-7 read it? | Owner is c-8, not c-7 | No rule matches |
| 4 | What should the caller learn? | Policy | The same answer as for a missing order |

HTTP has a status code for each outcome. `401` means the request lacks valid proof of identity. `403` means the server understood the request and refuses it. `404` means not found. A server may also send `404` to avoid admitting that something exists.

A **status code** is the three-digit number at the start of an HTTP reply. The first digit gives the kind: 2 for success, 4 for a problem with the request.

The choice in step 4 matters. Suppose foreign orders give `403` and missing ones give `404`. A script tries 1000 to 1999 and sorts the replies.

![A request for order 1042 with a cookie passes the first gate, which finds customer c-7 in the session record. At the second gate the rule compares c-7 with the order's owner c-8 from the database and refuses.](../figures/23-02-two-gates.svg "The first gate says yes, correctly. Only the second one looks at the order. Both dashed facts come from places the caller cannot edit.")

```text
1040 -> 403   real order, someone else's
1041 -> 200   mine
1042 -> 403   real order, someone else's
1043 -> 404   no such order
```

It has read nobody's receipt. It has still learned how many orders PulseShop took this week.

Sorting replies to learn which things exist is called **enumeration**. Giving `404` for both a missing and a foreign order removes the difference that the script relies on.

A **role** is a named group of permissions, such as "customer" or "support". Roles alone would not have saved PulseShop. Both buyers have the role "customer". The rule has to compare the caller with this particular order.

A real rule often asks both: may this role do this kind of action, and is this caller tied to this object? A courier role may read parcels. Only the assigned courier may read this one.

## 5. Trade-offs and misconceptions

- **"Use random order IDs and the problem goes away."** Long random IDs are hard to guess. They still leak through emails, screenshots and logs. Use them if you like, and keep the check.
- **"The gateway already checked the login."** A **gateway** is a server in front of the app that handles shared work. It answered question one. It usually has no idea who owns order 1042.
- **"The Cancel button is hidden for agents."** The page is a suggestion. The server must refuse the request that the button would have sent.
- **Identical `404` replies cost clarity.** A buyer signed in to the wrong account sees "not found" and calls support. Log the real reason on the server so support can explain it.
- **Checks spread across endpoints get forgotten.** One shared function is easier to test. It helps only on the endpoints that call it, so list the endpoints and check each one.

## 6. Knowledge Check

1. A list endpoint returns orders for the `customerId` in the query string. The caller is signed in. Predict what goes wrong, and say where the value should come from instead.
2. An agent should handle only assigned cases. Explain why the rule "role is support, so allow" passes every test written by the agent's own team and still fails the buyers.
3. A new endpoint `/orders/1042/invoice.pdf` was added by a different team. The guard on `/orders/1042` is perfect. What would you check, and what evidence would convince you?
4. Describe a caller for whom a plain `403` is more helpful than `404` and reveals nothing new to them.

## 7. Micro-exercise

An owner may read and cancel. An assigned agent may only read. Make a table with five callers: owner, other customer, assigned agent, unassigned agent and nobody signed in. Give it one column for read and one for cancel, and fill in each status code. Circle the cells where the reply must match the reply for a missing order.

## 8. Feedback and correction

Send the table and answers with `READY`. The instructor will look for rules that compare the caller with the object, and will ask what happens to a caller type your table never mentions.
