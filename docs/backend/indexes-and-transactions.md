---
sidebar_position: 15
---
# Indexes & Transactions

Two database skills that matter once you have real data: finding it quickly, and keeping it consistent.

---

## 1. What is an index?

Without an index, MongoDB reads **every** document to find a match (a **collection scan**). An index is a sorted structure that points straight to the matching documents, like the index of a book.

```js
videoSchema.index({ owner: 1, createdAt: -1 }); // one owner's videos, newest first
userSchema.index({ email: 1 }, { unique: true }); // also enforces uniqueness
```

`1` is ascending, `-1` descending. `_id` is indexed automatically.

### The cost

Every index must be updated on each insert, update and delete, and uses memory. Index the queries you **actually run**.

---

## 2. Compound indexes: the ESR rule

Order the fields in a compound index as:

1. **E**quality: fields matched exactly (`owner`, `isPublished`)
2. **S**ort: the sort field (`createdAt`)
3. **R**ange: `$gt`, `$lt` (`views`)

```js
// Query: Video.find({ owner, views: { $gt: 100 } }).sort({ createdAt: -1 })
videoSchema.index({ owner: 1, createdAt: -1, views: 1 });
```

An index on `{ a, b, c }` also serves queries on `a` and on `a, b`, but not on `b` alone.

---

## 3. Check with `explain()`

```js
const plan = await Video.find({ owner: userId }).sort({ createdAt: -1 }).explain("executionStats");
```

| In the plan | Meaning |
| :--- | :--- |
| `IXSCAN` | An index was used |
| `COLLSCAN` | Every document was read |
| `totalDocsExamined` far above `nReturned` | The index is a poor fit |
| `SORT` stage | Sorted in memory, not by the index |

> [!TIP]
> In production, build indexes deliberately (a migration or `Model.syncIndexes()` run once, with care) and set `mongoose.set("autoIndex", false)`.

For long lists, pair an index with [cursor pagination](aggregation-and-pagination.md): `skip()` still walks over every skipped document.

---

## 4. Transactions

A single document update is already **atomic**. A **transaction** makes several writes succeed or fail **together**.

Example: moving credits between two wallets. If the program crashes between the two updates, money disappears.

```javascript
// src/services/wallet.service.js
import mongoose from "mongoose";
import { Wallet } from "../models/wallet.model.js";
import { ApiError } from "../utils/ApiError.js";

export const transfer = async (fromId, toId, amount) => {
  if (!Number.isInteger(amount) || amount <= 0) throw new ApiError(400, "Invalid amount");

  await mongoose.connection.transaction(async (session) => {
    // The balance condition is part of the update, so it can't be raced
    const debit = await Wallet.updateOne(
      { _id: fromId, balance: mongoose.trusted({ $gte: amount }) }, // see API Security: sanitizeFilter
      { $inc: { balance: -amount } },
      { session }
    );
    if (debit.modifiedCount !== 1) throw new ApiError(400, "Insufficient balance");

    const credit = await Wallet.updateOne({ _id: toId }, { $inc: { balance: amount } }, { session });
    if (credit.modifiedCount !== 1) throw new ApiError(404, "Receiver not found");
  });
};
```

- Throwing inside the callback **rolls back** everything.
- Pass `{ session }` to **every** operation, or it runs outside the transaction.
- Run the operations one after another, not with `Promise.all`.
- The callback may be retried, so don't send emails or call other services inside it.

> [!NOTE]
> Transactions need a **replica set**. MongoDB Atlas is one already; a plain local `mongod` is not.

### When you don't need one

If the data fits in one document, design it that way. One atomic update is simpler and faster than a transaction.
