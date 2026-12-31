---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 29 — Further reading

Pick one entry after the Lesson it belongs to and read it with the question in mind. Optional, never required for READY.

## Lesson 01 — look first

- **[A debugging manifesto](https://jvns.ca/blog/2022/12/08/a-debugging-manifesto/)** — Julia Evans, 2022. **What happened.** The author worked on a booklet about debugging, and noticed that the hardest thing to explain was the right attitude. The result was eight short rules. **Why it matters here.** Rule 1 is this Lesson. **Look for** the exception from rule 1, and compare it with your two minutes.
- **[Guidelines for Evidence Collection and Archiving](https://www.rfc-editor.org/rfc/rfc3227.html)** — Dominique Brezinski and Tom Killalea, 2002. **What happened.** People who examine break-ins kept destroying their own evidence. Two of them wrote down an order. **Why it matters here.** It is the table of section 3, made for a different enemy. **Look for** the section "Things to avoid", and find the rule that your own Fieldkit fulfils.

## Lesson 02 — ideas that can lose

- **[Effective Troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)** — Chris Jones, Google SRE book. **What happened.** Google's engineers describe how they search for faults, with a real case at the end. **Why it matters here.** In this case, everybody first followed something that only happened at the same time. **Look for** the section "Negative Results Are Magic", and one reason why a refuted idea helps other people.
- **[Why don't schools teach debugging?](https://danluu.com/teach-debugging/)** — Dan Luu. **What happened.** In a hard course, half of the students struggled, and in the last project the author did too. Nobody had shown them how to search. **Why it matters here.** The text says that the basic idea needs half an hour. **Look for** what this idea is, and whether it is the one from the Lesson.

## Lesson 03 — the question first

- **[Performance Analysis Methodology](https://www.brendangregg.com/methodology.html)** — Brendan Gregg. **What happened.** An engineer collected not only good methods, but also bad ones, and gave them names. **Why it matters here.** You will recognise at least one of them. **Look for** the "Problem Statement Method", and ask its questions about Report 1.
- **[Postmortem of database outage of January 31](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/)** — GitLab, 2017. **What happened.** A tool stood still in silence. An engineer looked at it with `strace` and saw a call to `poll`. That was normal, but nobody there knew it. Some time later, about 300 GB of the real data were deleted. **Why it matters here.** They had the answer to "for what does it wait?", and not to the next question. **Look for** the sentence that explains what the tool was really waiting for.

## Lesson 04 — without blame

- **[Example Postmortem](https://sre.google/sre-book/example-postmortem/)** — Google SRE book. **What happened.** A new poem by Shakespeare is found, and the search for Shakespeare breaks down. The incident is invented, the form is real. **Why it matters here.** You can use it as a pattern for your own. **Look for** the section "Where we got lucky", and write one such line about `gate-02`.
- **[How Complex Systems Fail](https://how.complexsystems.fail/)** — Richard I. Cook, 1998. **What happened.** A doctor who studied accidents put this experience into 18 short points. **Why it matters here.** Point 7 is about the root cause, and it may surprise you. **Look for** the point about hindsight, and check your timeline for it.
- **[Summary of the Amazon S3 Service Disruption](https://aws.amazon.com/message/41926/)** — Amazon, 2017. **What happened.** One command with a wrong input removed too many servers, and a part of the internet stood still for hours. **Why it matters here.** It mentions a person once and then talks about the tool. **Look for** what the tool cannot do any more since that day.

## After the Tasks

- **[Details of the Cloudflare outage on July 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/)** — John Graham-Cumming, Cloudflare. **What happened.** One pattern in one rule kept every processor busy, all over the world, for 27 minutes. **Why it matters here.** It joins your Chapter 08 with your Report 5. **Look for** the list of things that went wrong, and count how many of them are about the pattern itself.
- **[Reading postmortems](https://danluu.com/postmortem-lessons/)** — Dan Luu. **What happened.** The author has read a great number of reports and describes what comes back again and again. **Why it matters here.** One of the groups fits Report 3 very well. **Look for** the share of faults that came from simply ignoring an error.
- **[A list of postmortems](https://github.com/danluu/post-mortems)** — collected by Dan Luu and others. **What happened.** A long list of public reports, sorted by kind. **Why it matters here.** You can practise with real nights. **Look for** one from the group "Time", and draw its timeline.
