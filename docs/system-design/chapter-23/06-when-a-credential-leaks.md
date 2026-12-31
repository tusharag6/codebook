---
sidebar_label: "06 · When a credential leaks"
mdx:
  format: md
---

# Lesson 06 — Assume one key will leak

> **Chapter 23** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

An engineer shares a debug log to ask for help. One line contains a database password. The log sat in a public channel for eleven minutes. The team has two questions. Who used the password, and what could they do with it? The honest answers are "we cannot tell" and "everything", because all nine services sign in with the same administrator account.

A **debug log** is detailed output that a program writes to help find a fault. It easily picks up values that were never meant to be read by people.

## 2. Why plan for the leak itself?

The earlier Lessons try to stop an attacker at a boundary. This one assumes that an attempt succeeded. A **credential** is anything that proves identity to a system, such as a password, an API key or a session cookie. A stolen one works exactly like the original.

Think of a lost house key. You care about how soon the lock can be changed, and about how many doors the key opens.

Two properties, both chosen long before the leak, decide how bad the day becomes. How **long** does the credential work after you want it dead? How **far** does it reach while it works? This Lesson is about making both numbers small.

## 3. Shorten the time, shrink the reach

**Time.** Ask how you would switch a credential off.

PulseShop's session ID from Lesson 02 is only a name for a record on the server. Delete the record and the cookie is dead on the next request. The price is one lookup per request.

**Revoking** a credential means making it stop being accepted. Here it is immediate because every request asks the server's record. There is nothing in the cookie that could be trusted on its own.

A **signed token** works the other way. The server writes facts into the token and signs them, so any service with the right key can check it without a lookup. The signature works like the code in Lesson 04. It shows who wrote the facts and that nobody changed them. A **JSON Web Token**, or JWT, is a common format. Its contents look like this.

Compare a ticket with a printed date and an official stamp with a name on a list at the door. The doorman can check the stamp without phoning anyone. For the same reason, the doorman cannot learn that the ticket was cancelled an hour ago.

```json
{ "iss": "https://login.pulseshop.example", "sub": "c-7",
  "aud": "pulseshop-orders", "exp": 1767225600 }
```

`iss` says who issued the token, `sub` says whom it describes, `aud` says which service it is for and `exp` says when it ends, in seconds since 1970. A signed JWT is encoded, not hidden, so whoever holds it can read it. Nobody stores it, so there is nothing to delete. It works until `exp` unless every service also checks a list of cancelled tokens, which brings the lookup back. The verifier must fix which signing methods it accepts, check the signature with a key it trusts for that `iss`, and check `aud` and `exp`. A few seconds of clock difference may be allowed. The token must never choose the rules.

**Encoded, not hidden** means that anyone holding the token can turn it back into the readable text above without any key. So a signed token must not carry secrets.

For keys between services, **rotation** replaces a key with a new one. If the target accepts two keys for a while, add the new key, move every user, then revoke the old one. Because both keys work during the move, no service is cut off in the middle.

**Reach.** **Least privilege** means each identity can do only what its job needs. In PostgreSQL an account is called a **role**, and rights are granted one by one.

A cleaner gets a key to the offices and no key to the safe. The cleaner is not suspected of anything. The point is what happens if the key is copied.

```sql
GRANT SELECT ON bookings TO reminder_service;
GRANT UPDATE (reminded_at) ON bookings TO reminder_service;
```

`GRANT` gives a right. The first line allows reading the table, and the second allows changing only the column named in parentheses. This role can read bookings and change a single column. Assuming it has been given no other rights, it cannot delete a booking or see the payments table.

**Assumptions and limits.** A small reach still includes something. Rotation ends future use and undoes nothing. A short lifetime is no help against a thief who can keep asking for new tokens.

## 4. Two properties, two comparisons

**Time. Theoretical example.** An agent is dismissed at 10:00.

| | Session record | Signed token with `exp` 10:15 |
| --- | --- | --- |
| What the team does | Deletes the record | Nothing to delete |
| Request at 10:01 | Refused | Accepted |
| Request at 10:16 | Refused | Refused |
| Cost on each request | One lookup | None |

The 15 minutes come from the two times: the token ends at 10:15 and the dismissal is at 10:00. A shorter lifetime narrows the gap and makes users fetch new tokens more often.

**Reach. Theoretical example.** PulseShop's label service prints addresses. Its credential leaks at 09:00 and is noticed at 14:00. All numbers are invented.

![An agent is dismissed at 10:00. The session record is deleted and stops working at once. The signed token still works until 10:15.](../figures/23-06-after-dismissal.svg "Theoretical example. The orange stretch is the price of checking a token without a lookup.")

| | Shared administrator account | One role for the label service |
| --- | --- | --- |
| Can read | All 2,400,000 customer rows | Addresses of unshipped orders, about 300 at a time |
| Can change | Every table | The `label_printed_at` column |
| Services to update when it is revoked | 9 | 1 |
| Records afterwards | Nine services share one name | Queries by the label role from 09:00 to 14:00 |

The second column still describes a real incident. Five hours of addresses may have been copied, and customers may need to be told. It is a smaller incident with a question you can answer.

The five hours run from the leak at 09:00 to the discovery at 14:00. Finding leaks sooner shortens that number, and it does nothing to the reach.

The order of the response matters. First revoke or rotate, because deleting the log line does not disable the password. Then read the access records. Then remove the copies. Then find out how the value reached a log.

**Evidence** matters here: copy the access records somewhere safe before the normal log clean-up deletes them.

## 5. Trade-offs and misconceptions

- **"We deleted the commit."** Assume a published secret was copied. Rotate it.
- **"A JWT is more secure than a session."** They move the state to different places. Prefer a session when you need to end access quickly. Consider a short-lived token when many services must check a caller without calling one shared store.
- **An unused key is not a harmless key.** If nobody knows what it does, nobody notices when it is used. Keep a list with an owner for each.
- **Keep secrets where access is recorded.** A **secret store** hands a value to a running service and logs who asked. An environment variable keeps the value out of source code, and a crash report can still print it.
- **Nine roles cost more than one.** Someone must review nine sets of grants, and a missing right can break a release. Start by separating read from write, and customer data from everything else.

## 6. Knowledge Check

1. Tokens for agents now last one hour, and no list is checked. An agent is dismissed ten minutes after signing in. Say how long they can still act. Then propose a list check and calculate its lookups per minute for 12 agents who each send 20 requests per minute.
2. A key was public for eleven minutes and the access records show nothing unusual. Would you rotate it? State the assumption behind your answer.
3. The label service needs a one-off cleanup that deletes rows. Compare granting its role `DELETE` permanently with one alternative, including what the alternative costs.
4. A teammate shortens every session to five minutes and leaves the shared administrator account alone. Which of the two properties improved, for which credentials, and what is unchanged for the incident above?

## 7. Micro-exercise

List the secrets that one small project of yours needs to run, without their values. For each, record where copies exist, what it can reach and who owns it. Then write how many minutes you would need to replace it today.

## 8. Feedback and correction

Send the list and your answers with `READY`. The instructor will check the reach of each identity and test whether your replacement steps would actually disable a stolen copy.
