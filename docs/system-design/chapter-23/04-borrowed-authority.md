---
sidebar_label: "04 · Borrowed authority"
mdx:
  format: md
---

# Lesson 04 — The request you did not mean to send

> **Chapter 23** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

Eleven buyers report that their returns were cancelled. The logs show valid sessions, correct owners and normal addresses. Lesson 02's guard said yes each time, correctly. All eleven buyers had also opened the same coupon site that afternoon, in another tab.

## 2. Why a valid session is not enough

A browser attaches cookies by itself. Unless the site asks for more, it looks at where a request is going, not at which page caused it. So another site can cause a request to PulseShop, and the buyer's cookie comes along.

For example, a hidden form on a coupon page can name `https://app.pulseshop.example/...` as its target and submit itself when the page loads. The buyer clicks nothing on PulseShop. Whether the cookie goes along depends on a cookie setting that section 5 describes.

Suppose your bank paid any cheque that carried your signature, and you had left a pile of signed blank cheques with your browser. Whoever can get the browser to fill one in can spend your money without ever holding your pen.

The coupon site could not sign in as the buyer. It did not need to. It borrowed the authority of someone who was already signed in. Security people call the tricked party a **confused deputy**. It has real power and uses it for someone else.

**Intent** is what the person meant to do. A valid session shows who the browser belongs to. It does not show that the owner of the browser wanted this particular request.

The question for this Lesson is "did the party with the power intend this request?"

## 3. Ask for proof of intent

In **cross-site request forgery**, or CSRF, another site makes the buyer's browser send a state-changing request. The defence is proof that the request started from your own page. A common proof is a **CSRF token**, a value that PulseShop writes into its own pages and expects back in the request body or a header. By default another site can cause a request to PulseShop but cannot read PulseShop's pages. It never learns the token.

The idea is that there are two different things the attacker would need: the cookie, which the browser sends by itself, and the token, which only a PulseShop page contains. The attacker can trigger the first and cannot obtain the second.

A **state-changing** request is one that alters something, such as cancelling a return. A request that only reads is not the worry here, as long as it really changes nothing and the other site cannot see the reply.

The token must belong to one session. Otherwise the attacker signs in as themselves, copies their own valid token and puts it in the forged form. One way to tie it down is an **HMAC**, a code computed from a message and a secret key that only the server holds. Shortened for reading, with invented codes, it looks like this.

It behaves like a wax seal made with a ring that only the server owns. Anyone can read the letter and see the seal. Nobody else can press a matching seal on a different letter.

```text
key: known only to the server
HMAC(key, "14")  ->  9c41…
HMAC(key, "15")  ->  07ee…     one character changed, unrelated code
```

A locker hall can hand out the tag `14.9c41…`. When a tag comes back, the server reads `14`, computes the code again with its key and compares the two codes. The tag needs no record on the server. A visitor who sees it cannot work out the code for locker 15. PulseShop computes its code over the session ID, so a token made for one session fails in every other.

So the server stores one secret key and no list of tags. To check a tag it repeats the computation and sees whether it gets the same code. Changing `14` to `15` by hand fails, because the old code does not match the new number.

Compare such codes with care. An ordinary comparison may stop at the first wrong character, so its running time hints at how much of a guess was right. A **constant-time comparison** examines every byte before answering. Node offers one called `timingSafeEqual`. Both inputs must have the same length, otherwise it throws. It does not make the code around it constant time.

**Running time** here means how long the comparison takes. If a guess with a correct first character takes slightly longer to reject, an attacker who measures many tries can learn the code one character at a time.

**Assumptions and limits.** A CSRF token assumes nobody can read your pages. Cross-site scripting from Lesson 03 breaks that, because a script running in your page reads the token as easily as your own code does.

## 4. Watch the coupon site try

**Theoretical example.** The buyer has a valid session. Another site holds a hidden form. At that time PulseShop set its cookie to `SameSite=None`, which allows cross-site use, because a partner showed the shop inside its own page. Lesson 02 shows the later setting.

![The coupon site makes the buyer's browser send a cancel request. The browser adds the session cookie by itself. PulseShop finds a valid session but no token and rejects the request.](../figures/23-04-csrf.svg "The cookie arrives without anybody asking the buyer. The token is missing because the coupon site has never seen a PulseShop page.")

Now the attacker improves the form four times. Each row is one attempt.

| Attempt | Session cookie | Token in the form | Tied to the session? | Result |
| --- | --- | --- | --- | --- |
| 1. No token | Buyer's | none | | Rejected |
| 2. Random text | Buyer's | `ffff…` | | Rejected, the code does not match |
| 3. Attacker's own token | Buyer's | Valid for the attacker | No | **Accepted** |
| 4. Attacker's own token | Buyer's | Valid for the attacker | Yes | Rejected |

**Reading the attempts.** The buyer's cookie is present every time, because the browser adds it. Attempts 3 and 4 send the same token. What differs is whether the server checks which session it belongs to.

Attempt 3 shows why "the token is genuine" is the wrong test. The right test is "genuine for this session".

## 5. Trade-offs and misconceptions

- **`SameSite` cookies help.** This setting tells the browser to leave the cookie out of many cross-site requests. `Strict` leaves it out of all of them. `Lax` still sends it when the whole tab moves to PulseShop with a reading method such as `GET`, by a link or by a script. Neither protects against your own subdomains. `promo.pulseshop.example` counts as the same site as `app.pulseshop.example`. OWASP advises treating the setting as an extra layer beside a token.
- **The server can also check where a request started.** Browsers add the headers `Origin` and `Sec-Fetch-Site`, which a page cannot forge. Refusing state changes from other origins is another layer.
- **Never change state with `GET`.** A plain link can cause one, and `Lax` lets its cookie through.
- **"We have a JSON API, so CSRF does not apply."** Ask whether the browser attaches the proof of identity on its own. A cookie is automatic. A value your script adds to a header is not.
- **Use what your framework provides.** Many web frameworks include CSRF protection. A hand-written version is a lesson, not a product.

## 6. Knowledge Check

1. In attempt 3 the token was issued by PulseShop and never altered. Explain what the server failed to ask and why adding a longer random value would not help.
2. A mobile app keeps its credential in memory and adds it to an `Authorization` header itself. Compare its CSRF risk with the website's and give your reason.
3. The app sends the token only in a second cookie and checks that the cookie exists. Walk through the coupon site's attack and say what the server sees.
4. An attacker controls an old page at `promo.pulseshop.example`. The session cookie is set to `Strict`. Which of the defences in this Lesson still help, and which one does not?

## 7. Micro-exercise

Redraw the three-step trace for attempts 3 and 4, adding a line for what the server reads from the token, what it computes and what it compares.

## 8. Feedback and correction

Send your trace and answers with `READY`. The instructor will check that you name the party whose authority was borrowed and that your defence proves intent instead of identity.
