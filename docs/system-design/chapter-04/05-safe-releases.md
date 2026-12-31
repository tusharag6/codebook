---
sidebar_label: "05 · Safe releases"
mdx:
  format: md
---

# Lesson 05 — How do you replace a file people already have?

> **Chapter 04** · **Phase 1 (Learn-First Gate)** · **Estimated time**: 35 min

## 1. PulseShop incident

A stylesheet ships with a mistake that hides the Buy button. The fix goes out in four minutes and the team clears the CDN. Support still hears from shoppers who cannot find the button. Their phones load the page quickly and never contact PulseShop for the stylesheet. What did the team forget?

## 2. Why clearing one cache is not enough

Imagine you posted printed leaflets and then found a mistake. You can swap the stack in the shop. You cannot reach the ones already in people's bags.

Lesson 01 put copies in two places, the edge and the shopper's browser. The team can reach only the first. **Invalidation**, often called a **purge**, asks a cache to stop using an entry. A CDN offers that as a button. A shopper's phone does not.

![The team can purge the CDN edge. The shopper's browser still holds the old stylesheet for a day and never asks the edge, so the purge cannot reach it.](../figures/04-05-purge-reach.svg "A purge reaches the edge. The phone has permission to reuse its copy, so it does not ask anyone.")

If the old response said “reuse me for one day,” the browser may do exactly that. You cannot take the permission back from a browser that has no reason to ask. The decision that hurts you was made when the old file was sent.

## 3. Change the name, not the contents

If you cannot take the old copy back, ask for something the browser does not have. A cache looks up by address (Lesson 04), so a new address cannot hit an old copy.

A **versioned URL** contains something that changes whenever the file's contents change, such as `/shop.42.css`. The contents behind one name never change. A new release uses a new name.

This splits your resources into two kinds.

| Kind | Example | How it can be cached |
| --- | --- | --- |
| Named by version | `/shop.42.css` | For a long time, because the bytes behind the name are fixed |
| Fixed name, changing contents | `/` or `/sale` | Briefly, or validated before reuse, because it decides which versions load |

In practice the page contains a line that names the file:

```text
old page:  <link rel="stylesheet" href="/shop.41.css">
new page:  <link rel="stylesheet" href="/shop.42.css">
```

The page that points at the files now controls the release. A browser that receives the new page asks for `/shop.42.css`. It has never seen that name, so no old copy can answer.

This rests on two assumptions. Nobody edits a versioned file in place, and the page itself does not have a long lifetime.

## 4. Follow one release across two caches

```text
09:00  A browser stores /shop.41.css for a day.
09:10  The publisher uploads /shop.42.css and checks that it can be fetched.
09:11  The publisher changes the page so that it references /shop.42.css.
09:12  One browser still shows the old page. Another fetches the new page.
```

The safe order, as steps:

1. Upload the new file under its new name.
2. Check that it can be fetched.
3. Change the page to point at it.
4. Keep the old file until no cached page can still mention it.

At 09:12 both browsers need a working file. The first still depends on version 41. If someone deletes it at 09:11 to tidy up, a shopper who has the old page but no usable copy of the stylesheet can load it without styles.

![The new stylesheet is uploaded at 09:10. The page switches from version 41 to version 42 at 09:11. The old stylesheet stays available the whole time because some browsers still show the old page.](../figures/04-05-release.svg "The new file exists before anything points at it, and the old file outlives the last page that mentions it. Not to scale.")

The order at 09:10 and 09:11 matters as well. If the page changes first, a fast shopper asks for `/shop.42.css` before it exists. The edge may even store that error for a while.

A rollback is now a change to one page. It points back at `/shop.41.css`, which is still there.

**Which cache answered?** Open the browser's Network panel. A response taken from the browser's own cache is marked as such, and no request leaves the device. A response from the edge does arrive over the network, usually with an `Age` header and often with a provider header such as `Cache-Status` or `X-Cache` (with a value like `HIT`). The edge's logs show a request only in the second case.

### Why the page itself stays on a short leash

The page is the pointer. If a browser may keep the old page for an hour, it keeps asking for the old file names for an hour, whatever you uploaded. So the pair works like this: **files with versioned names live long, and the page that names them lives briefly or is validated.**

## 5. Trade-offs and failure modes

- **Old files pile up.** Keep each version for longer than any page that mentions it can survive. Storage is cheap compared with a broken checkout, but “forever” is not a plan either.
- **`immutable` is a promise.** It tells a browser that the file will not change while it is fresh. Use it only for a URL whose contents you keep fixed. It does not set a lifetime by itself, and it does not stop a cache from discarding the file.
- **A purge can go wrong.** If it runs before the corrected file is ready at the origin, the next miss fills the edge with the old contents again. A partial purge can leave some variants (other versions of the same address, such as the French one) behind.
- **Some names cannot change.** A shared link or a file that another company loads needs a stable name. For those, choose a short lifetime or validation in advance, because you will not get a second chance after they are cached.
- **A purge still has a use.** It can remove something harmful from the edge quickly. Treat it as the emergency tool, not as the normal release process.

## 6. Knowledge Check

1. Why could a returning browser still show the broken styling after a successful purge of the whole CDN? What evidence would separate a browser hit from an edge hit?
2. The page is updated at 09:11, but `/shop.42.css` is not uploaded until 09:13. Describe what a new visitor sees at 09:12, and one way the problem could last beyond 09:13.
3. A teammate gives the sale page itself a one-day browser lifetime “because it is fast.” What does that do to your next release and to your next rollback?

## 7. Micro-exercise

Draw a release timeline for a public manual and its versioned diagrams. Include a page that was opened before the release, a new visitor and a rollback. Mark the first moment at which deleting an old diagram could leave a reader with a broken page, and write what you would need to know before deleting it.

## 8. Feedback and correction

Submit the timeline and `READY`. The instructor will pick one browser on your timeline and ask which file it uses at each step and why. If your plan depends on a purge reaching a browser, revise the plan. Evidence for this Lesson
