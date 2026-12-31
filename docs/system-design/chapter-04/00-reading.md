---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 04 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — copies near the shopper

- **[How Netflix Works With ISPs Around the Globe to Deliver a Great Viewing Experience](https://about.netflix.com/en/news/how-netflix-works-with-isps-around-the-globe-to-deliver-a-great-viewing-experience)** — Netflix, 2016. **What happened.** Netflix copies files to servers inside internet providers during quiet hours, before viewers ask for them. **Why it matters here.** It is the push choice from this Lesson at a very large scale. **Look for** What lets Netflix predict which files to copy?
- **[Request Collapsing Demystified](https://www.fastly.com/blog/request-collapsing-demystified)** — Fastly, 2025. **What happened.** Fastly explains how many requests for one missing object can become a single request to the origin, and when that stops working. **Why it matters here.** A popular image that has just expired is the hard case. **Look for** What happens to the waiting requests if the response turns out not to be cacheable?
- **[Reduce latency and increase cache hits with Regional Tiered Cache](https://blog.cloudflare.com/introducing-regional-tiered-cache/)** — Cloudflare, 2023. **What happened.** A cache miss could travel to a distant upper layer. Cloudflare added a regional layer and saw 50 to 100 milliseconds of improvement in tail cache-hit response time. **Why it matters here.** An extra layer protects the origin and can also cost distance. **Look for** Where did a cache miss have to travel before the regional layer existed?
- **[Summary of June 8 outage](https://www.fastly.com/blog/summary-of-june-8-outage)** — Fastly, 2021. **What happened.** A valid customer setting triggered a hidden software bug. About 85% of Fastly's network returned errors. **Why it matters here.** Many edge locations can fail together when they run the same code. **Look for** How much time passed between shipping the bug and the outage?

## Lesson 02 — how long a copy may live

- **[HTTP Heuristic Caching (Missing Cache-Control and Expires Headers) Explained](https://paulcalvano.com/2018-03-14-http-heuristic-caching-missing-cache-control-and-expires-headers-explained/)** — Paul Calvano, 2018. **What happened.** The author found files sent with no lifetime at all and read browser source code to learn how long they would be kept. **Why it matters here.** It shows the guess a cache makes when you state no policy. **Look for** Why would two browsers keep the same file for different lengths of time?
- **[Caching Tutorial](https://www.mnot.net/cache_docs/)** — Mark Nottingham, 1998 and still online. **What happened.** The author explains browser and shared caches to site owners who fear losing control of their pages. **Why it matters here.** It gives a second plain explanation of freshness if this Lesson did not settle it. **Look for** What does the author say happens to a site that sets no policy?

## Lesson 03 — checking and serving old copies

- **[Keeping things fresh with stale-while-revalidate](https://web.dev/articles/stale-while-revalidate)** — Google, 2019. **What happened.** Browsers gained a way to show an old copy at once while they fetch a new one. **Why it matters here.** You can place each request on a timeline and name which copy it receives. **Look for** What happens when a request arrives after both time windows end?
- **[Introducing Smart Edge Revalidation](https://blog.cloudflare.com/introducing-smart-edge-revalidation/)** — Cloudflare, 2021. **What happened.** Cloudflare found that as many as 30% of cached objects lacked the headers a browser needs to ask "has this changed?" **Why it matters here.** Without a validator, an unchanged object is sent again in full. **Look for** Which two response headers make a cheap check possible?

## Lesson 04 — keys and private data

- **[Update on Christmas Issues](https://store.steampowered.com/oldnews/19852)** — Valve, 2015. **What happened.** During an attack, a new caching rule stored pages meant for signed-in Steam users. Requests from about 34,000 users may have been shown to other people. **Why it matters here.** The cache could not know that two shoppers needed different answers. **Look for** What changed in the cache settings during the second wave of traffic?
- **[Incident Report: March 30th, 2026 — Authenticated user data cached](https://blog.railway.com/p/incident-report-march-30-2026-accidental-cdn-caching)** — Railway, 2026. **What happened.** For 52 minutes, responses were cached for some domains whose owners had turned the CDN off. A signed-in user's page could reach someone else. **Why it matters here.** An application that relies on a cache being off has no second defence. **Look for** Which response header would have protected an affected page?
- **[Understanding Our Cache and the Web Cache Deception Attack](https://blog.cloudflare.com/understanding-our-cache-and-the-web-cache-deception-attack/)** — Cloudflare, 2017. **What happened.** An attacker adds a fake image name to the end of a private page's address and gets the victim to open it. **Why it matters here.** The cache and the origin can disagree about what one address means. **Look for** Which two settings must combine for the attack to work?

## Lesson 05 — releases that reach every browser

- **[This browser tweak saved 60% of requests to Facebook](https://engineering.fb.com/2017/01/26/web/this-browser-tweak-saved-60-of-requests-to-facebook/)** — Facebook, 2017. **What happened.** Facebook names each file by its contents, yet browsers still asked whether those files had changed. Work with Chrome and Firefox cut requests for such files by 60%. **Why it matters here.** It uses the versioned names from this Lesson and shows the cost that remained. **Look for** Why were those questions to the server always wasted?
- **[Caching best practices & max-age gotchas](https://jakearchibald.com/2016/caching-best-practices/)** — Jake Archibald, 2016. **What happened.** The author shows how a page, its styles and its script can come from different releases in one visit. **Why it matters here.** It shows the release problem from this Lesson on a real page. It also recommends two policies, so finish the Task first if you want no hints. **Look for** Why does a short lifetime on changing files cause trouble that is hard to reproduce?

## After the Tasks

- **[Cache-Control for Civilians](https://csswizardry.com/2019/03/cache-control-for-civilians/)** — Harry Roberts, 2019. **What happened.** The author explains each caching directive and then gives settings for common kinds of page. **Why it matters here.** Read it after the policy Task because it contains ready-made policies. **Look for** Where does your policy differ, and which of you has the better reason?
- **[Practical Web Cache Poisoning](https://portswigger.net/research/practical-web-cache-poisoning)** — PortSwigger, 2018. **What happened.** A researcher changed pages on well-known sites for other visitors by sending headers that the cache ignored and the application used. **Why it matters here.** It tests the key you chose from an attacker's side. **Look for** What makes an input dangerous when it is missing from the key?
- **[March 20 ChatGPT outage: Here's what happened](https://openai.com/index/march-20-chatgpt-outage/)** — OpenAI, 2023. **What happened.** Cancelled requests left shared connections to a cache in a bad state, so some users received another user's data. **Why it matters here.** The cache key was not the cause here, which makes it a useful contrast. **Look for** Which check on returned data did the team add?
