---
sidebar_label: "01 · Model from access patterns"
mdx:
  format: md
---

# Lesson 01 — Shape data around the questions

> **Chapter 12** · **Phase 1** · **Estimated time**: 30 min

## 1. PulseShop incident

A buyer opens an old receipt to return a lamp. The receipt says $49. They paid $35. Last week the catalog team raised the price, and the receipt page reads the price from the product record.

The same week, a seller renamed their shop. The new name appeared on half of their products. The other half kept the old one. The first bug came from storing a fact in too few places. The second came from storing a fact in too many.

## 2. Why shape comes before a database product

A database stores **records**, groups of named values that belong together. The hard decision is which values belong in which record. You can answer it only when you know what the application asks for.

A **database** is a program that keeps data and finds it again for other programs. In the incident, the receipt page asked it for the product and showed whatever price it held today.

An **access pattern** is one read or write the application performs, written down with its input, its result and how often it happens. "Show a product" is too vague to design for. This is an access pattern: "given a product ID, return the title, the price, the shop name and the 10 newest reviews, 400 times a second."

Each part of that sentence affects the design. The **input** says what you already know when you ask. The **result** says which facts must be gathered. The **frequency** says how much it matters if gathering them is slow.

Writing the list is mostly a matter of walking through the screens. A product page reads a product and its reviews. A checkout writes an order. A seller's settings page writes a shop name, rarely. A monthly report reads thousands of orders, once. The same data serves all four, but their sizes and frequencies differ so much that they pull the design in different directions.

Without that list, people copy the shape of a screen or the shape of a class. Both change more often than the facts underneath.

## 3. Two ways to place a fact

**Normalization** means storing each fact once and pointing to it from elsewhere. A pointer is a stored ID, often called a **reference**.

```text
shops     { id: "s7", name: "Oak & Co" }
products  { id: "p1", title: "Lamp",  shop: "s7" }
products  { id: "p2", title: "Shelf", shop: "s7" }
```

Read the records like this. Each line is one record in a named group. `shop: "s7"` does not contain the shop. It only says which shop record to look up, much as a library card gives a shelf number instead of holding the book.

Renaming the shop changes one record. Showing a product with its shop name needs two records.

**Embedding** means storing related data inside the record that needs it.

```text
products  { id: "p1", title: "Lamp",  shop: { id: "s7", name: "Oak & Co" } }
products  { id: "p2", title: "Shelf", shop: { id: "s7", name: "Oak & Co" } }
```

Showing a product needs one record. Renaming the shop changes one record per product, and readers can see a mixture until the last change finishes.

![On the left two products point to one shop record. Renaming the shop changes that one record. On the right each product carries its own copy of the shop name. In the middle of a rename one copy says the new name and the other still says the old one.](../figures/12-01-rename.svg "A rename in progress. Left, one record to change. Right, one change per product, and the second has not happened yet.")

Three questions decide most cases:

1. **Are they read together?** If every read of A also needs B, embedding saves work.
2. **Does the nested part have a limit?** Five delivery options fit inside a product. An unlimited list of reviews makes the record grow with every review, and every read carries the growth.
3. **Is it the same fact or a copy taken at a moment?** The current price belongs to the product. The price paid belongs to the purchase. They were equal once. They are different facts, so storing both is not duplication.

A copy taken at a moment is often called a **snapshot** of the value. (Lesson 05 uses the same word for something related: the state a transaction is allowed to see.)

The third question explains the receipt. The purchase needed its own price, because history must not follow the catalog.

**The incident, redrawn.** The order line should record what was agreed when the buyer paid:

```text
products     { id: "p1", title: "Lamp", price: 49 }
order_lines  { order: "o88", product: "p1", title: "Lamp", pricePaid: 35 }
```

The product's price can change tomorrow. The order line must not. Keeping the title too means the receipt still reads correctly if the seller renames the product.

This model assumes you can list the important access patterns. A new product with unknown questions should favor the shape that is easiest to change, which is usually the normalized one.

## 4. Count the work

**Theoretical estimate** with synthetic numbers. A shop has 3,000 products. Product pages are read 400 times per second in total. The shop changes its name twice a year. Assume one unit of work for each record read or written, and ignore record size and caching.

| Shape | Records per page view | Records read per second | Records written per rename |
| --- | --- | --- | --- |
| Reference to the shop | 2 | 800 | 1 |
| Shop name embedded | 1 | 400 | 3,000 |

**Where the numbers come from.** With a reference, one page view reads the product and then the shop, so `400 × 2 = 800` record reads per second. With embedding it reads one record, so 400. A rename writes one shop record in the first shape and each of the 3,000 product records in the second.

The embedded shape saves 400 record reads every second. It costs 2,999 extra writes twice a year. On count alone it wins easily.

Now add what the table leaves out. The 3,000 writes can fail halfway, which is how one shop had two names. Somebody must write the code that finds every copy and finishes the job. If the shop name were a legal seller name on an invoice, a mixture could be unacceptable for even a minute.

The count tells you what a shape costs. The business rule tells you whether the cost is allowed.

## 5. Trade-offs and misconceptions

"Normalized is slow" is too simple. A database that supports **joins**, reads that combine records through their references, can fetch the product and its shop in one request. The extra record is often already in memory. Measure before you copy facts around.

"Embedding avoids inconsistency because it is one record" is true only inside that record. The moment the same fact sits in two records, you own the job of keeping them equal.

"The database will tell us when a copy is stale" is false. An old copy is a perfectly valid value. Nothing looks broken until a person compares two screens.

Many real systems do both. They keep one normalized record as the **source of truth**, the copy that wins any disagreement, and build embedded copies from it for busy reads. That works when someone has written down how each copy is refreshed and how old it may be.

**A way to decide, in order.** First list the reads and writes and how often each happens. Start normalized. Then, for a read that is measured to be too slow or too frequent, copy the one or two facts it needs, and write down who updates the copy and how old it may be. Copies added without a measured reason are cost with no known benefit.

## 6. Knowledge Check

1. PulseShop stores a delivery address with each account. A buyer moves house while a parcel is on its way. Where should the address on that parcel live, and which of the three questions decides it?
2. In the table, the shop starts renaming itself 10 times per hour during a promotion. Compare extra writes with saved reads over that hour. Does the count alone still favor embedding?
3. Someone proposes to embed all reviews in the product record, because every product page shows reviews. Use the access pattern in section 2 to argue against it, and offer a shape that still makes the page cheap.
4. Half of the products show an old shop name. No error was logged. Why did the database not notice?

## 7. Micro-exercise

Pick a parcel tracking screen you have used. Write three access patterns for it, each with input, result and a guessed frequency. Draw the records you would store. Mark one fact you copied on purpose. Next to it, write the rule that keeps the copy correct, or explain why it must never change.

## 8. Feedback and correction

Send your answers, your three patterns and your drawing with READY; the instructor checks that every record is justified by a pattern and that you separated a stale copy from a deliberate snapshot of the past.
