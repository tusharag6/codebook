---
sidebar_label: "04 · Cache keys"
mdx:
  format: md
---

# Lesson 04 — Who can safely reuse a copy?

> **Chapter 04** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 35 min

## 1. PulseShop incident

A shopper requests the French returns policy and gets the English page. A colleague suggests adding every request header to the cache key. Another wants the same policy for receipts. Decide what would make reuse correct before trying to improve the hit ratio.

## 2. Why freshness alone fails

A response can be one second old and already wrong for the next visitor. Being fresh says nothing about **who** it was made for.

### How a cache looks things up

A cache is a set of labelled boxes. When a request arrives, the cache builds a label from the request and looks in that box. Whatever is inside goes to whoever produced that label. The label is the **cache key**.

So two requests with the same key are treated as **the same question**, even if two different people sent them.

For a cacheable `GET`, start with the method and target URL. Check every input that changes which representation the origin selects. Some managed CDNs ignore query parameters or headers unless configured to include them.

Ask a precise question. If two requests match this key at the same instant, can either user safely receive the other's status, headers and body?

## 3. Identify variations and private data

**Same URL, different page.** The origin can choose a page by the language the browser asks for.

| Request | Origin selects | Hazard with a URL-only key |
| --- | --- | --- |
| `GET /returns` with `Accept-Language: en` | English | May fill the shared entry |
| `GET /returns` with `Accept-Language: fr` | French | May receive English on a hit |

`Accept-Language` is a request header in which the browser says which languages the reader prefers.

With a URL-only key, both requests build the same label. Whoever arrives first fills the box, and the second gets that content.

The response header `Vary: Accept-Language` tells an HTTP cache to look at that request header too. Some CDNs need a setting of their own for it. Passing a header on to the origin does not put it into the key. These are two separate settings. Browsers send language lists in many forms, so separate addresses such as `/fr/returns` are often simpler and create fewer copies.

**Same URL, private page.** Account pages, carts and checkout replies must not be read from a shared cache and must not be written to it. Send them with `Cache-Control: no-store`. Then check the result, because a CDN setting can win over your header. In Amazon CloudFront (a widely used CDN), for example, a minimum lifetime above zero can override `private` and `no-store`.

### Headers to watch

First, two more words. A **session** is the site's way of remembering that you signed in. **Credentials** are the proof you send with a request.

Two headers deserve attention.

- **`Set-Cookie`.** A **cookie** is a small value that a site asks the browser to store and send back; the browser returns it in a `Cookie` request header. It often identifies a signed-in visitor. A response that sets one can still be cached, unless you forbid it.
- **`Authorization`.** This request header carries credentials. Normally a shared cache may not reuse the answer to such a request. `public`, `s-maxage` and `must-revalidate` lift that protection, as [RFC 9111 section 3.5](https://www.rfc-editor.org/rfc/rfc9111.html#section-3.5) says. Section 4 shows how one word then leaks a discount.

The browser is a cache too. Test what a shopper sees right after signing in, when an anonymous copy may still be fresh. Test again after signing out, and work out what each earlier response allowed the browser to keep.

## 4. Follow a leak, one request at a time

The offers page shows normal prices to visitors and lower prices to members. A developer adds `public, max-age=300` to every response because “the page is mostly the same.” The edge uses only the URL as its key.

| Step | Request to the edge | What the edge does | Who sees what |
| --- | --- | --- | --- |
| 1 | A member asks for `/offers` with `Authorization` | Miss. The origin returns member prices marked `public`, so the edge may store them. | The member sees member prices |
| 2 | A visitor asks for `/offers` without `Authorization` | Hit. The key matches. | The visitor sees **member prices** |
| 3 | Another member asks for `/offers` | Hit | Correct prices, which hides the bug from this test |

Now reverse the order. If the visitor arrives first, members lose their discount for five minutes. The same mistake shows a different symptom depending on who arrives first, so one test account cannot prove that the policy is safe.

### How to check a policy yourself

1. Ask as a member, then as a visitor, on the same address. Compare the prices.
2. Empty the cache, then do it in the opposite order.
3. Look at the response headers for `Cache-Control`, `Vary`, `Age` and any provider cache header. A positive `Age` shows that some cache was involved, not which one; a fresh hit can even show `Age: 0`. The provider's cache status header and the edge and origin logs tell you more.

![A signed-in member asks the edge for the offers page. It misses, and the origin returns member prices marked public. The edge stores them under the URL alone. A visitor without sign-in then asks for the same URL and receives the member prices.](../figures/04-04-leak.svg "The edge did what it was told. The key had no room for who was asking.")

Why did it happen? Three things lined up:

1. `public` gave permission to store an answer to a signed-in request.
2. The key was only the URL, so "who is asking" was not part of the label.
3. The edge served the box to the next request with that label.

Adding the member's identity to the key would stop the mix-up, and it would also store one private page per member in a shared place. For personal content, not storing is the simpler rule.

## 5. Trade-offs and failure modes

- **Too few inputs in the key** hand one person's answer to another. **Too many** split one answer into copies that are never reused. The first is a correctness bug and the second is a cost. Fix them in that order.
- **A static-looking path is no guarantee of public data.** A downloadable receipt can be as private as a checkout page.
- **A key is not access control.** Putting an account number in the URL or the key does not stop someone else from requesting it.
- **An input the cache ignores can still change the page.** If the origin reads a header that is not in the key, one visitor's header can shape what everyone else receives.

## 6. Knowledge Check

1. An edge forwards a language header on misses but ignores it in the cache key. Give a two-request sequence that exposes the problem.
2. `/offers` now has a separate cache entry for each language. A tester signs in using French, signs out and opens the same address again. Which two places could still hand back a member price, and how would you tell them apart?
3. A personalized PDF has a versioned filename and a Set-Cookie header. What still makes shared reuse unsafe?

## 7. Micro-exercise

A library site shows opening hours in two languages and a “your loans” box for signed-in readers, all on one URL. List every input that changes the response. Then choose between one policy for the whole page and splitting it into two requests, and show the key and storage rule for each part.

## 8. Feedback and correction

Submit your list, your policy and `READY`. If the policy rests on one header alone, identify which storage layers obey it and how the instructor could check the resulting behavior with two different users. Evidence for this Lesson
