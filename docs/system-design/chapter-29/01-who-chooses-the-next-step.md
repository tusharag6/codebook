---
sidebar_label: "01 · Who chooses the next step"
mdx:
  format: md
---

# Lesson 01 — Twenty-six calls for one return

> **Chapter 29** · **Phase 1** · **Estimated time**: 40 min

## 1. PulseShop incident

A shopper writes "my kettle is faulty, sort it out". The assistant looks up orders, reads the policy, then looks up orders again and again. After 26 model calls it says it will check the order. The bill is ₹29 and nothing happened.

## 2. Why can software now wander?

So far a model only produced text. It can also be given **tools**: functions of your program, each with a name, a description and the arguments it takes.

```json
{ "name": "findOrder",
  "description": "Look up one order of the signed-in shopper by its number.",
  "arguments": { "orderId": "string" } }
```

The model never runs anything. It only **asks**. Your code decides whether to run the function, and puts the result back into the prompt. One full turn looks like this:

```text
prompt    instructions + tool list + "my kettle is faulty"
model     asks: findOrder({ "orderId": "1042" })
your code runs it, gets { "item": "kettle", "delivered": "3 March" }
prompt    everything above + the request + the result
model     asks another tool, or writes a reply to the shopper
```

Think of a new employee on the phone who cannot touch the computer: they say what to look up, and you type it.

## 3. Fixed path or free choice

An **agent** repeats that turn: the model looks at the results and chooses the next step, until it says it is done. Anthropic draws the line this way: in a **workflow** your code fixes the path; in an agent the model directs it.

```text
workflow   code:   find order -> check window -> ask shopper -> create return
           model:  only understands the message and words the reply

agent      model:  chooses any tool, in any order, any number of times
```

![Above, a workflow: four fixed steps in a row. Below, an agent: the model in the middle picks among the same tools again and again until it decides to stop.](../figures/29-01-paths.svg "In the workflow the code decides what comes next.")

A workflow is like a recipe. It is predictable, cheap and testable: you know every path. An agent is like a cook who improvises. It handles requests you did not plan, and pays for that with more calls, more delay and paths you never tested.

### The cost compounds

The model has no memory between calls. Every call **resends the whole history**, so each call is larger than the one before. Assume 2,000 input tokens at first and 800 more per step.

```text
step    1      2      3      4     ...    10
tokens  2,000  2,800  3,600  4,400 ...  9,200

total = average × steps = (2,000 + 9,200) ÷ 2 × 10 = 56,000 input tokens
```

Ten steps of the first size would be 20,000. The history makes it 56,000.

## 4. Stop on purpose

An agent needs **stopping conditions**, and your **code** must enforce them, not the model:

- a maximum number of steps,
- a budget of tokens or money, and a time limit,
- the same tool with the same arguments twice in a row,
- a tool that keeps failing.

A model can dodge the repeat rule by changing an argument slightly (`1042`, then `order 1042`), so keep the step limit as well.

On stopping, say what was done and what was not, and hand over to a person **with the history**: the shopper's message, each tool call with its result, and why it stopped. A silent stop leaves the shopper to guess and the support person to start again.

Record every step with its tool, arguments and result under one request id (Chapter 24). Without that record you cannot tell why an agent took 26 calls.

### Choosing

For a return the steps are known in advance. That points to a workflow with the model at the edges: understand the message, phrase the answer. Use an agent where you cannot list the steps beforehand and a wrong step is cheap to undo.

**Assumptions and limits.** A step limit bounds cost, not harm. One single step can be the harmful one, which Lesson 02 takes up.

### One run, step by step

The shopper writes: "My kettle from last week stopped working."

```text
step 1  model asks  listOrders()
        code runs   -> [ {orderId: "1042", item: "kettle", delivered: "3 March"} ]
step 2  model asks  getWarranty("1042")
        code runs   -> { covered: true, months: 12 }
step 3  model asks  getReturnWindow("1042")
        code runs   -> { open: false, closed: "2 April" }
step 4  model writes "The return window has closed, but the warranty covers it. ..."
```

Nobody wrote this order of steps. The model picked each one after reading the result before it. That is the gain: a different message ("it arrived dented") can lead to different steps without new code. It is also the difficulty: you cannot list in advance every path you need to test.

The four steps are four calls. With the sizes used above, 2,000 tokens first and 800 more each time:

```text
2,000 + 2,800 + 3,600 + 4,400 = 12,800 input tokens
12,800 × ₹200 ÷ 1,000,000     = ₹2.56, before the output
```

### What the tool result does

Everything a tool returns goes into the next prompt. A tool that returns the whole order record, with 40 fields, makes every later call bigger and shows the model data it does not need. Return the few fields the task needs. On errors, return a short plain message such as `order not found` that the model can act on, not a page of internal error text.

### Bad arguments are normal

The model writes the arguments as text, so it can write `"order 1042"`, a date in another form, or a number that does not exist. Treat them like input from a web form: check the type and range in code, and reject with a clear message. The model then gets one more step to correct itself, which counts against the step limit.

### A workflow for the same message

The fixed path could be: one model call reads the message and returns the kind of problem (`fault`, `return`, `delivery`); code then runs the steps written for that kind; one last call words the reply. That is two model calls, each small compared with a growing history, and every branch can be tested with ordinary tests. A message that fits no kind goes to a person. You give up the unplanned cases and get a system whose behaviour you can list on one page. A common middle way is a workflow for the frequent kinds and a small agent, with read-only tools, for the rest.

## 5. Trade-offs and misconceptions

- **"Agents are smarter."** They have more freedom, and freedom is also more ways to be wrong.
- **"The model knows when it is done."** It says so. Code should check the result, for example that a return record exists.
- **"Tools are only functions."** Their names and descriptions are what the model reads to choose. A vague description gives wrong calls.
- **"A higher step limit helps."** It raises the worst bill and the longest wait.

## 6. Knowledge Check

1. With 1,000 tokens at first and 500 more per step, how many input tokens do four steps send in total?
2. For each, choose workflow or agent and say why: resetting a password, investigating why one shipment is stuck across three systems.
3. An agent has a limit of 10 steps and each of its steps may issue a coupon. What does the limit not protect?
4. An agent says "return created". Which check would you run before showing that sentence?

## 7. Micro-exercise

Write the steps of booking a doctor's appointment as a workflow, then mark the one step where a model's free choice would help and give a stopping condition for it.

## 8. Feedback and correction

Send your answers and workflow with `READY`. The instructor will break one tool and ask what your system says to the patient.
