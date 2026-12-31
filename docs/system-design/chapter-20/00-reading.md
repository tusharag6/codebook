---
sidebar_label: "Further reading"
mdx:
  format: md
---

# Chapter 20 — Further reading

Choose one question after its Lesson, with all reading optional and never required for READY.

## Lesson 01 — What the buyer saw

- **[Service Level Objectives](https://sre.google/sre-book/service-level-objectives/)** — Google SRE, 2017. **What happened.** Google teams built dependencies around the unusually reliable behaviour of Chubby, a shared lock service. **Why it matters here.** The stated target can differ from the experience other teams come to expect. **Look for** Which assumption did the planned outage expose?

- **[SLO Engineering Case Studies](https://sre.google/workbook/slo-engineering-case-studies/)** — Google SRE Workbook, 2018. **What happened.** Evernote wanted to check its service from outside its own environment. **Why it matters here.** Where a check starts determines which losses it can see. **Look for** What could a check inside the application miss?

## Lesson 02 — Shared failures

- **[Details of the Cloudflare outage on July 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/)** — Cloudflare, 2019. **What happened.** One new firewall rule consumed CPU across Cloudflare’s network. **Why it matters here.** Machines in different buildings can still share one cause of failure. **Look for** What made the change reach so many sites together?

- **[Cloudflare outage on July 17, 2020](https://blog.cloudflare.com/cloudflare-outage-on-july-17-2020/)** — Cloudflare, 2020. **What happened.** A routing change sent backbone traffic towards Atlanta and overwhelmed a router. Some locations kept working. **Why it matters here.** One global percentage can hide a regional outage. **Look for** Which sites escaped the failure and why?

## Lesson 03 — Deciding when to pause

- **[Embracing Risk](https://sre.google/sre-book/embracing-risk/)** — Google SRE, 2017. **What happened.** Google weighed rapid changes at YouTube against different reliability expectations for enterprise products. **Why it matters here.** Choosing a target requires a judgement about what a miss costs. **Look for** Which product decision changes the value of another nine?

- **[Example Error Budget Policy](https://sre.google/workbook/error-budget-policy/)** — Google SRE Workbook, 2018. **What happened.** Google published a sample policy for teams whose preceding four weeks contain too many errors. **Why it matters here.** A budget can change which releases go ahead. **Look for** Which changes can still proceed during a freeze?

## After the Tasks

- **[Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)** — Google SRE Workbook, 2018. **What happened.** Google compares alert rules that miss slow damage or wake people for brief spikes. **Why it matters here.** This covers calculation details related to the Task, so read it after your attempt. **Look for** Why pair two observation windows?

- **[Implementing health checks](https://aws.amazon.com/builders-library/implementing-health-checks/)** — Amazon Builders’ Library, 2019. **What happened.** Amazon describes the risk of removing many healthy servers when a shared service fails. **Why it matters here.** Compare the calculator’s assumed alternatives with the servers a router will actually use. **Look for** What prevents one bad signal from withdrawing the entire fleet?
