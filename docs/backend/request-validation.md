---
sidebar_position: 11
---
# Request Validation

Everything that arrives in a request (`req.body`, `req.params`, `req.query`, headers) is typed by someone else. **Validate it at the door**, so the rest of your code can trust it.

---

## 1. Why `if (!field)` is not enough

```javascript
const { email, password } = req.body;
if (!email || !password) throw new ApiError(400, "All fields are required");
```

This still lets through:

| Input | What goes wrong |
| :--- | :--- |
| `"email": 42` | `email.toLowerCase()` throws, the client gets a 500 |
| `"email": {"$ne": null}` | Can turn a query into "match any user" (NoSQL injection) |
| `"password": "a"` | Accepted, although far too weak |
| `"role": "admin"` | Extra fields slip into `User.create(req.body)` |

A **schema** describes the exact shape you accept. We use [Zod](https://zod.dev).

```bash
npm install zod
```

---

## 2. Writing schemas

```javascript
// src/validators/user.validator.js
import { z } from "zod";

export const registerSchema = z.object({
  fullName: z.string().trim().min(1, "Full name is required"),
  userName: z
    .string()
    .trim()
    .toLowerCase()
    .regex(/^[a-z0-9_]{3,20}$/, "3-20 letters, numbers or underscores"),
  email: z.string().trim().toLowerCase().pipe(z.email("Invalid email")),
  password: z
    .string()
    .min(8, "At least 8 characters")
    .refine((p) => Buffer.byteLength(p, "utf8") <= 72, "At most 72 bytes"),
});

export const listQuerySchema = z.object({
  page: z.coerce.number().int().min(1).default(1),
  limit: z.coerce.number().int().min(1).max(50).default(10),
});
```

- `z.object` **removes unknown keys**, so `role: "admin"` is dropped.
- Query values are always strings; `z.coerce.number()` converts them.
- bcrypt only reads the first 72 **bytes** of a password, and one character can be up to 4 bytes, so we count bytes, not characters.

---

## 3. One middleware for every route

```javascript
// src/middlewares/validate.middleware.js
import { ApiError } from "../utils/ApiError.js";

export const validate =
  (schema, source = "body") =>
  (req, res, next) => {
    const result = schema.safeParse(req[source] ?? {});

    if (!result.success) {
      const errors = result.error.issues.map((issue) => ({
        field: issue.path.join("."),
        message: issue.message,
      }));
      return next(new ApiError(400, "Validation failed", errors));
    }

    // Express 5 makes req.query read-only, so keep parsed values separately
    req.validated = { ...req.validated, [source]: result.data };
    next();
  };
```

### Using it

```javascript
// src/routes/user.routes.js
import { Router } from "express";
import { validate } from "../middlewares/validate.middleware.js";
import { registerSchema } from "../validators/user.validator.js";
import { upload, removeTempFiles } from "../middlewares/multer.middleware.js";
import { registerUser } from "../controllers/user.controller.js";

const router = Router();

router.route("/register").post(
  removeTempFiles,
  upload.fields([
    { name: "avatar", maxCount: 1 },
    { name: "coverImage", maxCount: 1 },
  ]),
  validate(registerSchema), // after Multer, which fills req.body
  registerUser
);
```

In the controller, read `req.validated.body` instead of `req.body`:

```javascript
const { fullName, userName, email, password } = req.validated.body;
```

> [!NOTE]
> For file uploads (`multipart/form-data`), `req.body` is filled by Multer. So `validate` must come **after** `upload.fields(...)`.

The error reaches the [global error handler](express-and-middlewares.md), and the client gets:

```json
{
  "success": false,
  "message": "Validation failed",
  "errors": [{ "field": "email", "message": "Invalid email" }]
}
```

---

## 4. Validating ids

A badly formed id makes Mongoose throw a `CastError`, which ends up as a 500. Check it first.

```javascript
// src/validators/common.validator.js
import { z } from "zod";

export const objectId = z.string().regex(/^[a-f\d]{24}$/i, "Invalid id");

export const videoParamsSchema = z.object({ videoId: objectId });
```

```javascript
router.route("/:videoId").get(validate(videoParamsSchema, "params"), getVideoById);
```

---

## 5. Schema validation vs Mongoose validation

| | Request schema (Zod) | Mongoose schema |
| :--- | :--- | :--- |
| Checks | What the **client sent** | What gets **saved** |
| Runs | Before the controller | On `save()` / `create()` |
| Errors | Friendly, per field | `ValidationError` |

Keep both. The first protects your API, the second protects your data.
