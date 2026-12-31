---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 23 — Further reading

Read one article after each Lesson and answer its question in your own words. Optional, never required for READY.

## Lesson 01 — threats and trust boundaries

- **[How we threat model](https://github.blog/engineering/platform-security/how-we-threat-model/)** — GitHub, 2020. **What happened.** GitHub's security team wanted feature teams to find design problems before release. They hold one-hour sessions around a drawing of the system. **Why it matters here.** They use STRIDE, as you did, on a schedule and before large changes. **Look for** Who has to be in the room, and why is the security team not enough?
- **[Moving Fast and Securing Things](https://slack.engineering/moving-fast-and-securing-things/)** — Slack, 2018. **What happened.** Slack shipped changes faster than a security team could review them. Developers now answer a short questionnaire that ranks the risk of a feature. **Why it matters here.** It shows how to rank threats when there is no time for a full review of everything. **Look for** Which answers send a feature to a human reviewer?
- **[Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)** — OWASP, undated. **What happened.** Teams ask how to start without a heavy process. This guide builds everything on four questions. **Why it matters here.** They are the four questions from Section 2. **Look for** What does it say you should do after choosing a response?

## Lesson 02 — identity and permission

- **[USPS Site Exposed Data on 60 Million Users](https://krebsonsecurity.com/2018/11/usps-site-exposed-data-on-60-million-users/)** — Brian Krebs, 2018. **What happened.** An API of the United States Postal Service let any signed-in user look up the account details of other users. **Why it matters here.** It is the PulseShop incident at national scale. Login worked and the object check was missing. **Look for** Which kind of search made the exposure larger than one record at a time?
- **[Security Update](https://about.fb.com/news/2018/09/security-update/)** — Facebook, 2018. **What happened.** Attackers used a flaw in the "View As" feature to take access tokens. Facebook reset the tokens of almost 50 million accounts. **Why it matters here.** A feature about seeing a page as another person ended up handing out that person's identity. **Look for** What did the reset cost ordinary users?
- **[API1:2023 Broken Object Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/)** — OWASP, 2023. **What happened.** OWASP ranks this risk first for APIs and gives short example scenarios. **Why it matters here.** Each example changes one identifier, just like order 1042. **Look for** Which example does not involve reading a web page at all?

## Lesson 03 — data that becomes instructions

- **[GitHub's CSP journey](https://github.blog/engineering/platform-security/githubs-csp-journey/)** — GitHub, 2016. **What happened.** GitHub tightened its Content Security Policy step by step because output encoding alone could still fail somewhere. **Why it matters here.** It shows the second layer from Section 5 and how much work it takes to maintain. **Look for** How could something as harmless as an image address leak data?
- **[What is SQL Injection?](https://portswigger.net/web-security/sql-injection)** — PortSwigger, undated. **What happened.** The guide explains how visitor text changes the meaning of a query and what parameters do about it. **Why it matters here.** It covers the first interpreter in this Lesson in more depth. **Look for** Where can injected text cause harm long after it was stored?
- **[Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)** — OWASP, undated. **What happened.** Teams encode a value once and assume that it is safe everywhere. The guide lists different rules for different places in a page. **Why it matters here.** Section 3 says each defence protects one position. This is the detailed version. **Look for** Which places should never receive a visitor's value at all?

## Lesson 04 — cross-site requests

- **[Cross-Site Request Forgery](https://words.filippo.io/csrf/)** — Filippo Valsorda, 2025. **What happened.** The author reviewed the known defences as background for a new protection in the Go language's standard library. **Why it matters here.** It explains headers that modern browsers send and that can replace a token in some designs. **Look for** What does the browser tell the server that the coupon site cannot forge?
- **[SameSite cookies explained](https://web.dev/articles/samesite-cookies-explained?hl=en)** — Google web.dev, undated. **What happened.** Browsers used to attach cookies to every cross-site request. The setting gives site owners a choice. **Why it matters here.** It draws the cases behind `Lax` in Section 5. **Look for** Which ordinary visit would feel broken with the strictest value?

## Lesson 05 — server-side requests

- **[What We Can Learn from the Capital One Hack](https://krebsonsecurity.com/2019/08/what-we-can-learn-from-the-capital-one-hack/)** — Brian Krebs, 2019. **What happened.** A misconfigured firewall was tricked into relaying requests to an internal service that returned cloud credentials. Those credentials could list and read stored files. **Why it matters here.** The firewall was the deputy. It had reach that the visitor lacked. **Look for** Which second mistake turned one relayed request into a very large leak?
- **[Add defense in depth against open firewalls, reverse proxies, and SSRF vulnerabilities with enhancements to the EC2 Instance Metadata Service](https://aws.amazon.com/blogs/security/defense-in-depth-open-firewalls-reverse-proxies-ssrf-vulnerabilities-ec2-instance-metadata-service/)** — AWS, 2019. **What happened.** The internal service that hands out cloud credentials answered any simple request from the machine. The new version requires a session first. **Why it matters here.** It protects the target when the deputy has already been tricked. **Look for** Which request types can a tricked proxy usually not send?

## Lesson 06 — leaked credentials

- **[Thanksgiving 2023 security incident](https://blog.cloudflare.com/thanksgiving-2023-security-incident/)** — Cloudflare, 2024. **What happened.** One token and three service account credentials were not rotated after an earlier leak at a supplier. An attacker used them weeks later. **Why it matters here.** They were missed because the team believed that they were unused. **Look for** What stopped the attacker from reaching further?
- **[Jan 4, 2023 security incident report](https://circleci.com/blog/jan-4-2023-incident-report/)** — CircleCI, 2023. **What happened.** Malware on an engineer's laptop stole a session that had already passed two-factor login. The attacker then took customer keys and tokens. **Why it matters here.** A copied session skips the login completely, however strong the login was. **Look for** What could that one engineer's account create, and why?
- **[We updated our RSA SSH host key](https://github.blog/news-insights/company-news/we-updated-our-rsa-ssh-host-key/)** — GitHub, 2023. **What happened.** A private key appeared briefly in a public repository. GitHub replaced it although it saw no sign of abuse. **Why it matters here.** Compare their decision with your answer to question 2. **Look for** What did the replacement break for users?
- **[Catching Compromised Cookies](https://slack.engineering/catching-compromised-cookies/)** — Slack, 2024. **What happened.** Stolen session cookies look valid. Slack looks for one cookie being used from two devices at once. **Why it matters here.** It adds a third question to time and reach, which is how you would notice. **Look for** Why does an innocent user sometimes look like a thief?

## After the Tasks

- **[Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)** — OWASP, undated. This page shows code close to Task 3, so finish that Task first. **What happened.** Unsigned token patterns kept failing when an attacker could set a cookie. **Why it matters here.** It describes the production version of your token. **Look for** Which part of their message do you also sign, and which part did Task 3 leave out?
- **[Critical vulnerabilities in JSON Web Token libraries](https://auth0.com/blog/critical-vulnerabilities-in-json-web-token-libraries/)** — Auth0, 2015. This article shows how to choose a verification method, so read it after Task 3. **What happened.** Several libraries let the token itself name the method used to check it. **Why it matters here.** A verifier must decide its rules before it reads the token. **Look for** How did a public key become useful for forging?
- **[Behind GitHub's new authentication token formats](https://github.blog/engineering/platform-security/behind-githubs-new-authentication-token-formats/)** — GitHub, 2021. **What happened.** Old tokens looked like any other hex text, so leaked ones were hard to find. GitHub added a prefix and a checksum. **Why it matters here.** You also chose a token format. Theirs is designed to be recognised after a leak. **Look for** Why does a checksum help the scanner more than the server?
