---
sidebar_position: 16
---
# Running in Production

"Works on my machine" is the start. A production service must tell you what it is doing, survive restarts, and be easy to deploy.

---

## 1. Fail fast on missing configuration

```javascript
// src/config/env.js
const required = ["MONGODB_URI", "ACCESS_TOKEN_SECRET", "REFRESH_TOKEN_SECRET", "CORS_ORIGIN"];

export function checkEnv(env = process.env) {
  const missing = required.filter((name) => !env[name]);
  if (missing.length) throw new Error(`Missing environment variables: ${missing.join(", ")}`);
}
```

Call it in `index.js` right after `import "dotenv/config"`. A crash at startup is far better than a failure at the first login.

---

## 2. Logging

`console.log` gives plain text that is hard to search. **Structured logs** (JSON) can be filtered by field.

```bash
npm install pino pino-http
```

```javascript
// src/utils/logger.js
import pino from "pino";

export const logger = pino({
  level: process.env.LOG_LEVEL || "info",
  redact: ["req.headers.authorization", "req.headers.cookie", 'res.headers["set-cookie"]'],
});
```

```js
// src/app.js
import { pinoHttp } from "pino-http";
app.use(pinoHttp({ logger })); // one line per request: method, url, status, time
```

- Log levels: `error`, `warn`, `info`, `debug`.
- Never log passwords, tokens or full card numbers.

---

## 3. Health checks

The platform that runs your app asks whether it is healthy.

```javascript
// src/routes/health.routes.js
import { Router } from "express";
import mongoose from "mongoose";

const router = Router();

// Liveness: is the process running?
router.get("/healthz", (req, res) => res.json({ status: "ok" }));

// Readiness: can it serve traffic right now?
router.get("/readyz", (req, res) => {
  const ready = mongoose.connection.readyState === 1; // 1 = connected
  res.status(ready ? 200 : 503).json({ status: ready ? "ready" : "not ready" });
});

export default router;
```

---

## 4. Graceful shutdown

On every deploy your process receives `SIGTERM`. Stop taking new requests, finish the current ones, then close the database.

```javascript
// src/utils/shutdown.js
import mongoose from "mongoose";

export function handleShutdown(server, timeout = 10_000) {
  let closing = false;
  const shutdown = () => {
    if (closing) return; // a second signal changes nothing
    closing = true;

    // Don't wait forever for a stuck connection
    setTimeout(() => process.exit(1), timeout).unref();

    server.close(async () => {
      try {
        await mongoose.disconnect();
        process.exit(0);
      } catch (error) {
        console.error(error);
        process.exit(1);
      }
    });
  };

  process.on("SIGTERM", shutdown);
  process.on("SIGINT", shutdown); // Ctrl+C
}
```

```js
// src/index.js
const server = app.listen(PORT);
handleShutdown(server);
```

---

## 5. Deployment

| Option | Good for |
| :--- | :--- |
| Platform services (Render, Railway, Fly.io) | Small projects: push and it runs |
| Containers (Docker) | The same environment everywhere |
| A virtual machine | Full control, more work |

A small `Dockerfile`:

```dockerfile
FROM node:24-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY src ./src
RUN mkdir temp && chown node:node temp
ENV NODE_ENV=production
USER node
CMD ["node", "src/index.js"]
```

Start it with `node`, not `npm start`, so `SIGTERM` reaches your program. Add `node_modules` and `.env` to `.dockerignore`, and pass secrets at run time.

---

## Before you ship

- [ ] `NODE_ENV=production`
- [ ] HTTPS in front of the app
- [ ] Database backups, and you have **tried restoring** one
- [ ] Errors are reported somewhere you will see them
- [ ] Rate limits and security headers ([API Security](api-security.md))
- [ ] Tests run in CI before every deploy ([Testing](testing-apis.md))
