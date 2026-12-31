---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 08 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — patterns

- **[Regular Expressions, chapter 9 of POSIX](https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap09.html)** — The Open Group, 2024. **What happened.** This standard says what a pattern means, so that tools from different makers agree. **Why it matters here.** Your small language is a part of the "Basic Regular Expressions" there. **Look for** what a `*` means as the first letter.
- **[Regex Performance](https://blog.codinghorror.com/regex-performance/)** — Jeff Atwood, 2006. **What happened.** A developer of a large mail service had reported that some texts make patterns extremely slow. The author measured it, letter by letter, with a very short pattern. **Why it matters here.** It is a good step from Lesson 01 to Lesson 03. **Look for** the pattern, and say in words what it asks for.

## Lesson 02 — matching

- **[Don't Block the Event Loop](https://nodejs.org/learn/asynchronous-work/dont-block-the-event-loop)** — Node.js project. **What happened.** The makers explain which work in Node keeps all others waiting. **Why it matters here.** You write servers in this language, and patterns are one of their examples. **Look for** the part about REDOS and its example pattern.
- **[Regular expression Denial of Service](https://owasp.org/www-community/attacks/Regular_expression_Denial_of_Service_-_ReDoS)** — OWASP. **What happened.** A group for web security has collected forms of patterns that explode. **Why it matters here.** You can follow each example with the method of this Lesson. **Look for** what they call an "evil" pattern, and check your own projects for it.

## Lesson 03 — backtracking

- **[Details of the Cloudflare outage on July 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/)** — Cloudflare, 2019. **What happened.** One new pattern used up the processors in a worldwide network within seconds. The service was down for 27 minutes. **Why it matters here.** The appendix counts steps, as you do in the Experiment. **Look for** everything that went wrong **besides** the pattern.
- **[Outage Postmortem, July 20, 2016](https://stackstatus.tumblr.com/post/147710624694/outage-postmortem-july-20-2016)** — Stack Exchange, 2016. **What happened.** A post with about 20,000 spaces in a row stopped Stack Overflow for 34 minutes. **Why it matters here.** The pattern has a single star-like sign, and no star behind another. **Look for** the second choice that the matcher has here.

## Lesson 04 — sets of places

- **[RE2](https://github.com/google/re2)** — Google. The text below the list of files. **What happened.** Google wanted to accept patterns from strangers and wrote a library for it. **Why it matters here.** It is the question of the design Task. **Look for** the features that are missing on purpose.
- **[ripgrep is faster than …](https://burntsushi.net/ripgrep/)** — Andrew Gallant, 2016. **What happened.** The author of a search tool measured it against others and explains each difference. **Why it matters here.** It begins where your `grep` ends. **Look for** what the tool does with the fixed letters of a pattern before the real matching.

## After the Tasks

- **[A Regular Expression Matcher](https://www.cs.princeton.edu/courses/archive/spr09/cos333/beautiful.html)** — Brian Kernighan about code by Rob Pike, 2007. **What happened.** Pike wrote a matcher for a book in an hour or two, about 30 lines. **Why it matters here.** It is your Task 1. **Look for** the order of its questions, and for what it does with the star.
- **[Regular Expression Matching Can Be Simple And Fast](https://swtch.com/~rsc/regexp/regexp1.html)** — Russ Cox, 2007. **What happened.** The author shows that popular languages use the slow method, although the fast one has been known since the 1960s. **Why it matters here.** It is your Task 3, with brackets and `|`. **Look for** the two diagrams, and read the units on their axes.
