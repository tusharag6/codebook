---
sidebar_label: "02 · Interfaces and composition"
mdx:
  format: md
---

# Lesson 02 — What checkout can promise

> **Chapter 00** · Phase 1 · **Estimated time**: 25 min

## 1. An order arrives ₹98.01 short

PulseShop shows ₹99 for shipping. A courier adapter returns `99`, and checkout adds **99 paise** to the order. Both sides accepted a TypeScript `number`. The shopper pays ₹0.99 for shipping. A second courier joins next week.

Before reading on, decide who should know which units a courier uses. Imagine changing courier without changing the order total.

## 2. The missing agreement

Lesson 01 protected rules inside a wallet. Now two pieces of code have to agree at their boundary. A **caller** requests work. A **provider** performs it. Their **contract** specifies acceptable inputs, promised outputs, observable changes and failures.

A precondition is what the caller must supply. A postcondition is what the provider promises afterward. A caller can depend on both the value and its meaning. A number alone cannot say which currency, unit or rounding rule applies.

## 3. Separate the shape from the promises

An **interface** describes the operations a caller can use. This fictional quote uses an already loaded rate table, so the lookup is synchronous. It either returns immediately or throws an error.

```ts
interface ShippingQuote {
  feePaise(weightGrams: number): number
}
```

Give that signature a behavioral contract.

| Boundary | Promise |
| --- | --- |
| Input | A whole number of grams from 1 through 20,000 |
| Success | A non-negative safe integer in paise, including any fees |
| Failure | Throw a RangeError for invalid weight, never signal failure with a free quote |
| Side effects | Quoting neither books a shipment nor changes the cart |

A **safe integer** is a whole number that JavaScript can represent distinctly from adjacent integers in the range ±(2⁵³ − 1). Lesson 01 used small balances. Real money code must also check ranges and arithmetic results.

TypeScript checks **structure**. An object with a compatible public method can satisfy this interface without naming it. The compiler cannot prove that the result is in paise or that no shipment was booked. Its interface disappears when the code runs. Validate external data where it enters the program.

An **adapter** translates one provider's vocabulary into the contract that checkout understands. Here is the one that was missing from the opening incident.

```ts
const rupeeCourier = { feeRupees: (_grams: number) => 99 }

const courierQuote: ShippingQuote = {
  feePaise: (grams) => rupeeCourier.feeRupees(grams) * 100,   // the adapter
}
```

The courier still speaks rupees. Checkout still receives paise. Only the adapter knows both. This short version shows the unit change only. A real adapter also checks the weight and the converted fee against the contract table.

![The courier returns 99 rupees. The adapter multiplies by 100. Checkout receives 9,900 paise. A dashed line shows the unadapted path, where checkout reads 99 as paise and charges 99 paise.](../figures/00-02-adapter.svg "The number 99 is the same on both paths. Only the adapter knows that it means rupees.")

**Composition** means building behavior from separate objects that use each other. Checkout *uses* a quote provider. It does not become one.

**Dependency injection** means the code that assembles checkout hands that provider over as an argument. Checkout never creates its own courier, so a test or a second courier can be passed in instead.

## 4. Follow the same call twice

```ts
function showDelivery(weightGrams: number, quote: ShippingQuote) {
  return { feePaise: quote.feePaise(weightGrams) }
}

const pickup = { feePaise: (_grams: number) => 0 }
showDelivery(500, pickup)
```

The pickup object is a **test double**, a substitute used for a specific example. It is adequate for this valid input. A 0 g parcel would expose a missing part of the contract.

| Call with 500 g | Returned number | Meaning to checkout |
| --- | ---: | --- |
| Pickup double | 0 | Free pickup |
| Courier passing through a rupee amount | 99 | ₹0.99 |
| Courier quoting the same price in paise | 9,900 | ₹99 |

All three providers could pass a shape check. Only a behavioral check exposes the unit mistake. Ask what observation would expose an accidental booking as well.

## 5. When to use inheritance

**Inheritance** lets a new class extend an existing class, inheriting its behavior and possibly replacing methods. It can suit a stable family whose members honor the same promises. Suppose a subclass accepts only parcels over 5 kg. A caller entitled to send 500 g now fails. Even if the code compiles, substitution has broken.

```ts
// Inheritance. Each new combination needs another class.
class ExpressHolidayCourier extends ExpressCourier { /* ... */ }

// Composition. Each choice is a separate object, paired where checkout is assembled.
const checkout = createCheckout(expressQuote, holidayDiscount)
```

Composition keeps independent choices separate. Two couriers and three discount rules could require six combined subclasses. With composition you write two quote providers and three discount policies, then pair them at assembly time. The gap grows with each choice. A third courier costs three more subclasses, or one more object. The cost is extra wiring and more places to trace a request. A fixed calculation with no varying collaborator can remain one plain function. Start with a concrete reason to introduce a boundary.

![Two couriers and three discounts need six classes with inheritance, but only two courier objects and three discount objects with composition.](../figures/00-02-combinations.svg "A third courier adds three orange boxes on the left and one blue box on the right.")

Read further in [Type Compatibility](https://www.typescriptlang.org/docs/handbook/type-compatibility.html) and [Fowler on injection](https://martinfowler.com/articles/injection.html).

## 6. Knowledge Check

1. Both couriers return the number 99. What must you establish before deciding whether either one met the agreement?
2. Why can the pickup double compile and still violate the invalid-weight requirement? Give an observation that would reveal it.
3. A subclass refuses all parcels under 5 kg. Which promise did it change, and which caller would notice?
4. A new holiday surcharge applies to every courier. What would you keep separate, and what cost does that introduce?

## 7. Micro-exercise

In three minutes, write three lines for a tax quote. Specify one input with units, one successful result and one forbidden side effect. Invent a provider that has the right shape but breaks one line.

## 8. Feedback and correction

Submit your answers and the tax quote for review. We will trace the first point where the caller could observe a broken promise. Correct that example before using `READY` for Lesson 03.
