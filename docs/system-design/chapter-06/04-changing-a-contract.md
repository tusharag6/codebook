---
sidebar_label: "04 · Changing a contract"
mdx:
  format: md
---

# Lesson 04 — Changing a contract without breaking anyone

> **Chapter 06** · **Phase 1** · **Estimated time**: 35 min

## 1. PulseShop incident

A developer renames `total` to `total_amount` because it reads better. All tests pass. The next morning three partners report orders worth ₹0. Their code reads `total`, finds nothing and carries on. PulseShop reverts the change, and now the one partner that had already adapted breaks.

## 2. Why can't you just change it everywhere?

It is like changing the shape of a wall socket. In your own home you can swap socket and plug the same afternoon. If millions of people own plugs, you cannot.

Inside one program you rename a field, fix every use and deploy. Across companies there is no such moment. Forty partners deploy on forty schedules, and some have nobody left who understands the code. For a while, old and new callers will talk to the same server. The question is how to let both be right during that time.

## 3. Additive or breaking

An **additive** change gives callers something new and leaves the old parts as they were. A **breaking** change can make a correct existing caller fail.

```text
today       {"id":"O42", "total":499}
additive    {"id":"O42", "total":499, "currency":"INR"}
breaking    {"id":"O42", "total_amount":499}
breaking    {"id":"O42", "total":"499"}
breaking    {"id":"O42", "total":49900}      same name, now in paise
```

The last line is the worst. The first two breaking lines often cause an error somebody notices. The third one produces an invoice that is 100 times too high, and every program involved is content.

Requests follow the opposite logic. Accepting something new is additive. Demanding something new is breaking, and so is refusing something you used to accept.

| Change | Usually |
| --- | --- |
| New endpoint (address and method), new optional request field, new response field | Additive, if callers ignore fields they do not know |
| Remove or rename a field, change its type or its unit | Breaking |
| Make an optional request field required, tighten a limit | Breaking |
| Add a new value to a status list | Depends. Code that handles every known value may fail on a new one. |

A quick test for any change: **picture a partner whose program was written last year and never touched since.** Does it still do the right thing? If you cannot say yes, treat the change as breaking.

A **paisa** is one hundredth of a rupee, so ₹499 is 49,900 paise. Storing money as a whole number of the smallest unit avoids rounding errors.

## 4. Moving a field in four steps

Most breaking changes can be cut into additive ones. The pattern is **expand, move, contract**. Contract is a verb here and means shrink: the old field is removed.

**Illustrative trace.** PulseShop wants whole paise in `totalPaise` instead of rupees in `total`. Usage figures are invented.

| Step | Response contains | Partners reading `total` | What allows the next step |
| --- | --- | ---: | --- |
| 1. Before | `total` | 40 | |
| 2. Expand | `total` and `totalPaise` | 40 | New field is documented, both are correct |
| 3. Move | both | 40, then 12, then 0 | Each partner confirms, or their traffic shows it |
| 4. Contract | `totalPaise` | 0 | |

During step 3 each caller is right, whichever field it reads. The work is mostly not programming. You need to know who still depends on the old field. The server cannot see which response fields a caller reads. Ask partners to name the fields or the version they want in the request, or let them confirm in writing.

![Four steps. The field total exists in steps 1 to 3. The field totalPaise exists in steps 2 to 4. The number of partners reading total stays at 40 until step 3, where it falls to 0. Only then is total removed.](../figures/06-04-expand.svg "The two fields overlap in the middle. That overlap is the time your partners have to move.")

If a change cannot be cut up, run two contracts side by side. This is **versioning**.

| Place | Example | Consequence |
| --- | --- | --- |
| Path | `/v2/orders` | Visible in every log and simple to route. The same order now has two addresses. |
| Header | `Api-Version: 2026-12-01` | Addresses stay the same. Easy to forget, so decide what a missing header means. |
| Fixed per account | Set on the partner's first call | Partners do nothing. The server must translate for each old date. |

**Where the model breaks.** Expanding does not help when the meaning of the whole operation changes, such as an order that may now have several payments. Two shapes of the same data can be kept in step. Two different ideas often cannot.

Why not do it in one deploy? Because the partners' code changes on their schedule, not yours. In step 2 an old partner reads `total` and still works. A new partner reads `totalPaise` and works. Neither has to do anything at the same moment as you.

## 5. Trade-offs and misconceptions

Every version you keep must be run, tested and secured until its last caller has left. Every version you remove moves work to your partners. Neither side is free, so the end date is a business decision and not a technical one.

- **A new version does not move anyone.** Partners move when they have a reason and a date. Announce the end, count remaining calls per partner and contact the last ones by name.
- **Most changes need no version.** A version number for each small addition teaches partners to ignore them.
- **Behaviour is contract, too.** A new sort order, a lower page limit or a different page method can break a caller although the fields look the same.
- **Callers rely on things you never promised.** If a list has always been sorted by date, somebody depends on it. Say early what is not guaranteed.
- **A short trial switch-off helps.** Turn the old version off for an hour, on an announced day. It finds the forgotten callers while you can still turn it back on.

## 6. Knowledge Check

1. PulseShop adds the status `partly_shipped`. The documentation always said the list might grow. One partner's import crashes. Is the change additive? Who should act, and what would have prevented it?
2. In the four-step trace, somebody jumps from step 1 to step 4 and tells all partners a week before. Name two things that can still go wrong even if everyone reads the message.
3. `giftNote` may be 200 characters long. The printer cuts off at 120. Is lowering the limit breaking, and how could you do it in steps?

## 7. Micro-exercise

Pick one field of an order you would like to rename or split. Write the response at each of the four steps as JSON. For each step, state what you would measure before going on, and what you would do if one large partner never moves.

## 8. Feedback and correction

Send your steps and answers with `READY`. The instructor will play the partner whose developer left two years ago. Revise the plan if it works only when every partner acts on time.
