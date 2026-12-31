---
sidebar_position: 13
---
# Testing the Backend

Clicking through Postman after every change does not scale. Tests do it for you in seconds.

---

## 1. What to test

| Kind | Example | Needs |
| :--- | :--- | :--- |
| **Unit** | `ApiError` sets the right status; a schema rejects a bad email | Nothing |
| **Integration** | `POST /login` returns cookies | App + database |

For an API, integration tests give the most value: they exercise routes, middleware, controllers and queries together.

```bash
npm install -D supertest mongodb-memory-server
```

- **supertest** sends requests to your Express app without opening a port.
- **mongodb-memory-server** starts a real, temporary MongoDB. Your own data is never touched.

This is why `app.js` (builds the app) and `index.js` (connects and listens) are separate files.

---

## 2. A unit test

```js
// tests/validator.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { registerSchema } from "../src/validators/user.validator.js";

const valid = {
  fullName: "Tushar",
  userName: "Tushar_01",
  email: "T@Example.com",
  password: "password123",
};

test("normalises user name and email", () => {
  const data = registerSchema.parse(valid);
  assert.equal(data.userName, "tushar_01");
  assert.equal(data.email, "t@example.com");
});

test("rejects a short password", () => {
  assert.equal(registerSchema.safeParse({ ...valid, password: "123" }).success, false);
});

test("drops fields we did not ask for", () => {
  assert.equal("role" in registerSchema.parse({ ...valid, role: "admin" }), false);
});
```

---

## 3. An integration test

```js
// tests/auth.test.js
import "./env.js"; // first: sets the secrets the app reads
import { test, before, after, beforeEach } from "node:test";
import assert from "node:assert/strict";
import request from "supertest";
import mongoose from "mongoose";
import { MongoMemoryServer } from "mongodb-memory-server";
import app from "../src/app.js";
import { User } from "../src/models/user.model.js";

let db;

before(async () => {
  db = await MongoMemoryServer.create();
  await mongoose.connect(db.getUri());
});

after(async () => {
  await mongoose.disconnect();
  await db.stop();
});

beforeEach(async () => {
  await User.deleteMany({}); // every test starts clean
  await User.create({
    fullName: "Tushar",
    userName: "tushar",
    email: "t@example.com",
    avatar: "https://example.com/a.png",
    password: "password123",
  });
});

const login = (password) =>
  request(app).post("/api/v1/users/login").send({ email: "t@example.com", password });

test("login sets httpOnly cookies", async () => {
  const res = await login("password123").expect(200);
  const cookies = res.headers["set-cookie"].join(";");
  assert.match(cookies, /accessToken=/);
  assert.match(cookies, /HttpOnly/);
});

test("wrong password is rejected", async () => {
  await login("nope").expect(401);
});

test("a protected route needs a token", async () => {
  await request(app).get("/api/v1/users/current-user").expect(401);
});

test("a token gives access, without leaking the password", async () => {
  const agent = request.agent(app); // keeps cookies between requests
  await agent
    .post("/api/v1/users/login")
    .send({ email: "t@example.com", password: "password123" })
    .expect(200);

  const res = await agent.get("/api/v1/users/current-user").expect(200);
  assert.equal(res.body.data.userName, "tushar");
  assert.equal(res.body.data.password, undefined);
});
```

```js
// tests/env.js
process.env.ACCESS_TOKEN_SECRET = "test-access";
process.env.REFRESH_TOKEN_SECRET = "test-refresh";
process.env.CORS_ORIGIN = "http://localhost:5173";
```

> [!NOTE]
> The last test works over plain HTTP because the cookie options use `secure: process.env.NODE_ENV === "production"`, so cookies are not `secure` under `NODE_ENV=test`.

---

## 4. Running

```json
{
  "scripts": {
    "test": "NODE_ENV=test node --test"
  }
}
```

On Windows, install `cross-env` and use `cross-env NODE_ENV=test node --test`.

---

## 5. Don't call real services

Uploading to Cloudinary or sending email in a test is slow, costs money and fails without internet. Replace them: pass the function in, or use `vi.mock`, or `mock.module` (Node needs `--experimental-test-module-mocks`, and you must `await import()` the code under test afterwards).

## Checklist for each endpoint

- [ ] Success case
- [ ] Missing or wrong input → `400`
- [ ] No login → `401`
- [ ] Someone else's resource → `403`
- [ ] Missing resource → `404`
- [ ] Response contains no secrets
