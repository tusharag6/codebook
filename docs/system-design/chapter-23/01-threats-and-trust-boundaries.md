---
sidebar_label: "01 · Threats and trust boundaries"
mdx:
  format: md
---

# Lesson 01 — Who wrote this byte?

> **Chapter 23** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

PulseShop adds returns. A buyer fills in a form, a support agent reads it, and the warehouse prints a label. On day three the finance report shows a refund of 9,000.00 for a 12.00 mug. The browser form has no refund field. Somebody sent one anyway, and the server believed it.

A request is made of a **path**, which says what is being asked for, **headers**, which are named values about the request, and a **body**, which carries the data. Your page normally fills these in. Any other program can fill them in differently.

## 2. Why draw threats before writing checks?

A web page is a suggestion. Anyone can send the server a request with any path, header and body, without opening your page at all. A check that lives only in the browser helps honest buyers fix mistakes. It stops nobody else.

For example, a form may allow a quantity from 1 to 10. The server will still receive `999999` if somebody sends it directly, so the server has to check it again.

Reading code line by line for "security problems" gives you no stopping point. A **threat** is something bad that someone could make the system do. A **threat model** is a short written answer to four questions, taken from OWASP, a non-profit group that publishes web security guidance. What are we working on? What can go wrong? What are we going to do about it? Did we do a good enough job? The answers tell you which checks matter and which place in the system must own them.

## 3. Trust changes at a boundary

An **asset** is something worth protecting, such as money, personal data or the ability to print a label. A **trust boundary** is a line where data or control passes between parties that you trust differently. Browser to app is one. App to database is another. So is a queue message written last year by a version of the code that no longer exists.

Think of a building. The assets are what is inside. A trust boundary is a door where someone's standing changes, such as from the street to the lobby, and from the lobby to the staff rooms. Each door is a place to ask who is coming through.

At each crossing ask who could have written this byte. Then ask what the receiver will do because of it.

For example, a buyer types a note that a support agent later reads on a web page. Who could have written it? A buyer. What will the receiver do with it? The agent's browser will read it as part of a page. Those two answers together are the threat.

**STRIDE** is a list of six prompts, first developed at Microsoft. It helps you look at one crossing from several sides.

The name is made of their first letters: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service and Elevation of privilege.

| Prompt | Plain question | Returns example |
| --- | --- | --- |
| Spoofing | Can someone pretend to be another person or service? | A stranger submits as buyer c-7 |
| Tampering | Can someone change data they should not? | The body carries its own refund amount |
| Repudiation | Could someone deny an action with no record to settle it? | "I never approved that refund" |
| Information disclosure | Can someone read what is not theirs? | Order numbers reveal another buyer's address |
| Denial of service | Can someone use up a limited resource? | A return with two million lines |
| Elevation of privilege | Can someone gain a power they lack? | A buyer reaches the agent's approve action |

**Assumptions and limits.** STRIDE is a set of prompts, not proof of completeness. The model describes the system you drew. A forgotten admin script or an undocumented endpoint sits outside it. Redraw the model when the design changes.

An **undocumented endpoint** is an address that the server answers although no list or document mentions it.

## 4. Follow one return across four crossings

**Theoretical example.** The numbers are invented.

![A browser, an app, a database and a support page in a row. The body crosses from browser to app, values cross from app to database, a stored note crosses from database to support page, and the approve request crosses from the support page back to the app.](../figures/23-01-crossings.svg "Each dashed line is a trust boundary. The text typed at the far left is still the stranger’s text when it arrives at the far right.")

1. **Browser to app.** The body says `refundCents: 900000`. Nobody promised this field would exist. The app must accept only the fields it documented and take the price from its own order record.
2. **App to database.** The values are now shaped correctly. They still came from a stranger. How they are handed to the database is Lesson 03.
3. **Database to support page.** The note was typed by a buyer three days ago. Storage did not clean it. This crossing is easy to miss because the data looks internal.
4. **Support page to app.** The approve request arrives from a browser again. Seeing the approve button is not the same as being allowed to use it. Lesson 02 separates the two.

The same four crossings exist in most web applications, so this list is a good first pass on any feature: from the user to the app, from the app to storage, from storage to another reader, and from that reader back to the app.

Rank what you find. A simple start is impact times how easily it can happen. Suppose the refund field could move 9,000.00 per request and takes one minute to try. The label printer can be tricked into wasting one 0.10 label. Fix the first today. The second may be a written, accepted risk.

The estimate is rough on purpose. Its job is to put the list in order, so that the first afternoon of work goes to the right place.

For each threat you keep, choose one response. **Mitigate** it with a **control**, a check or limit that makes the threat harder or less harmful. **Remove** the feature that creates it. **Transfer** it, for example to a payment provider. **Accept** it, with a name and a reason beside the decision.

For the refund field: **mitigate** by ignoring the client's amount. **Remove** would mean having no such field at all. **Accept** would mean writing down that somebody can set their own refund, which no business would sign.

## 5. Trade-offs and misconceptions

- **"It is an internal service, so it is trusted."** One compromised internal machine then controls everything it can reach. Being inside a network says where a request came from. It does not say who sent it or whether it is allowed.
- **"HTTPS protects us."** It protects bytes in transit between two endpoints. The attacker can be one of the endpoints. A forged body arrives perfectly encrypted.
- **Strict checks cost something.** Rejecting unknown fields catches the refund trick and also catches an older mobile app that sends an extra field. You need clear errors and a plan for changing the contract.
- **More controls are not automatically safer.** Every control needs an owner, a test and a way to notice when it stops working. A control that answers no written threat is hard to maintain and hard to remove.

## 6. Knowledge Check

1. A teammate says the refund bug is fixed because the page no longer shows the field. Which crossing did they change, and which one still accepts the value?
2. The warehouse reads return requests from a queue that only PulseShop services can write to. Name two ways a harmful value could still arrive there.
3. Pick one STRIDE prompt that has no obvious answer for the mug refund. Explain what evidence you would look for before writing "not applicable".
4. The team accepts the wasted label risk. What could change next month that should reopen that decision?

## 7. Micro-exercise

Draw the crossings for one feature you use daily, such as changing a delivery address, then write one threat per crossing, the asset it touches and your response from mitigate, remove, transfer or accept.

## 8. Feedback and correction

Send your drawing and answers with `READY`. The instructor will check that every arrow has a named writer and receiver, and that each response belongs to the side of the boundary that can enforce it.
