---
sidebar_position: 14
---
# Securing the API

[Authentication](authentication-and-security.md) answers "who are you?". This chapter covers the rest: stopping abuse.

---

## 1. Security headers with Helmet

```bash
npm install helmet express-rate-limit
```

```javascript
// src/app.js
import express from "express";
import helmet from "helmet";

const app = express();
app.use(helmet()); // sets safe headers and removes X-Powered-By
```

Helmet adds headers such as `Strict-Transport-Security`, `X-Content-Type-Options: nosniff` and a `Content-Security-Policy`.

---

## 2. Rate limiting

Without a limit, an attacker can try thousands of passwords per minute.

```javascript
// src/middlewares/rateLimit.middleware.js
import { rateLimit } from "express-rate-limit";

export const apiLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 300, // requests per IP per window
});

export const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 10,
  skipSuccessfulRequests: true, // only failed attempts count
  message: { success: false, message: "Too many attempts, try again later" },
});
```

```js
app.use("/api", apiLimiter);
router.route("/login").post(loginLimiter, loginUser);
```

> [!WARNING]
> Behind a proxy or load balancer every request seems to come from the proxy. Set `app.set("trust proxy", 1)` (the number of proxies in front of you) **only if every request must pass through them**; if clients can reach Express directly they can fake their IP. Otherwise list the proxy addresses. The default store is in memory, so with several servers use a shared store such as Redis.

---

## 3. CORS is not a firewall

CORS only tells **browsers** which other sites may read your responses. `curl` and scripts ignore it. It does not replace authentication.

- List exact origins. Never reflect whatever origin arrives while `credentials: true`.

---

## 4. CSRF (Cross-Site Request Forgery)

Browsers attach cookies automatically. A malicious page could make your user's browser send `POST /change-email` to your API, **with** their cookies.

Defences, use more than one:

1. **`sameSite: "strict"` or `"lax"`** cookies: not sent on cross-site requests.
2. **Check the `Origin` header** on requests that change data.
3. **CSRF token**, needed if you must use `sameSite: "none"`.
4. **Never change data in a `GET`**.

```javascript
// src/middlewares/origin.middleware.js
import { ApiError } from "../utils/ApiError.js";

const SAFE = new Set(["GET", "HEAD", "OPTIONS"]);

export const checkOrigin = (req, res, next) => {
  if (SAFE.has(req.method)) return next();

  const source = req.get("origin") ?? req.get("referer");

  // No source and no cookies: a script or mobile app, nothing to forge
  if (!source && !req.headers.cookie) return next();

  let origin;
  try {
    origin = new URL(source).origin;
  } catch {} // missing or "null"

  if (origin !== process.env.CORS_ORIGIN) {
    return next(new ApiError(403, "Cross-site request blocked"));
  }
  next();
};
```

Mount it before the routes: `app.use(checkOrigin)`. `lax` cookies are still sent when a user follows a link to your site, which is why a `GET` must never change data.

---

## 5. Injection

### NoSQL injection

```js
// If password is sent as { "$ne": null } this matches any password
await Account.findOne({ email: req.body.email, password: req.body.password });
```

Validate types first ([Request Validation](request-validation.md)), and never compare passwords in a query. Mongoose's `sanitizeFilter` option adds a second layer:

```js
mongoose.set("sanitizeFilter", true);
```

It also wraps **your own** operators, so mark those with `mongoose.trusted({ $ne: id })`.

### XSS

If your API stores text that a page later shows, the **page** must escape it. React does this unless you use `dangerouslySetInnerHTML`.

---

## 6. Revoking sessions

A JWT stays valid until it expires, even after logout. Options:

| Approach | How | Cost |
| :--- | :--- | :--- |
| Short access token + stored refresh token | Delete the refresh token to end the session | Access token still works for minutes |
| `tokenVersion` on the user | Put it in the token; increase it to kill all tokens | A database read per request (`verifyJWT` already does one) |
| Deny list | Store revoked token ids until they expire | Extra store |

```js
// user schema
tokenVersion: { type: Number, default: 0 },

// generateAccessToken
jwt.sign({ _id: this._id, v: this.tokenVersion }, secret, { expiresIn: "15m" });

// verifyJWT, after loading the user
if (decodedToken.v !== user.tokenVersion) throw new ApiError(401, "Session ended");

// "log out everywhere"
await User.updateOne({ _id: userId }, { $inc: { tokenVersion: 1 }, $unset: { refreshToken: 1 } });
```

---

## 7. Everyday checklist

- [ ] HTTPS everywhere
- [ ] Secrets in environment variables, never in Git
- [ ] `npm audit` and regular updates
- [ ] Passwords hashed (bcrypt), never logged
- [ ] Every "get by id" also checks **ownership**
- [ ] Error responses reveal no internals
