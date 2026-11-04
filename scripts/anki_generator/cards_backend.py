"""
Backend Engineering Flashcards Collection.
Curated from docs/backend/ covering:
- Architecture, Runtimes & Folder Structure (architecture-and-setup.md, backend.md)
- HTTP Protocol, Security Headers & Status Codes (http-crash-course.md)
- Express Pipeline & Middlewares (express-and-middlewares.md)
- Database Connection Patterns & Resilience (database-connection.md)
- Data Modeling, BSON vs JSON & Mongoose Schemas (data-modeling-and-mongoose.md)
- Standardized API Architecture, asyncHandler & ApiError (api-handling-and-errors.md)
- Authentication, JWT Dual-Token Strategy & Bcrypt (authentication-and-security.md)
- File Upload Architecture with Multer & Cloudinary (file-uploads-multer-cloudinary.md)
- MongoDB Aggregation Pipelines & Pagination (aggregation-and-pagination.md)
- Controllers, Routing & Mongoose CRUD (controllers-routing-and-crud.md)
"""

BACKEND_CARDS = [
    # --- ARCHITECTURE & FOUNDATIONS ---
    {
        "deck": "Web Tech::Backend::Architecture & Setup",
        "topic": "Backend Architecture",
        "question": "What are the 3 Core Pillars of modern backend engineering, and why does the client never communicate directly with the database?",
        "answer": """
<p><b>The 3 Core Pillars:</b></p>
<ol>
  <li><b>Data Management & Business Logic:</b> Modeling schemas, enforcing domain constraints, running aggregation pipelines, and atomic transactions.</li>
  <li><b>File & Media Handling:</b> Handling multipart form data, local disk caching, cloud CDN storage (Cloudinary/S3), and cleanup.</li>
  <li><b>Third-Party Services:</b> Consuming payment gateways, external REST/gRPC APIs, webhooks, and background workers.</li>
</ol>
<div class="callout callout-warning">
  <b>Why Clients Never Connect Directly to Databases:</b>
  1. <b>Credential Exposure:</b> Would require exposing database passwords/secrets in client-side code.
  2. <b>Zero Business Logic / Authorization:</b> Malicious users could execute arbitrary queries, delete tables, or tamper with permissions.
  3. <b>Denial of Service:</b> Client crashes or network shifts could exhaust database connection pools.
</div>
""",
        "tags": ["backend", "architecture", "security", "database"]
    },
    {
        "deck": "Web Tech::Backend::Architecture & Setup",
        "topic": "Directory Structure",
        "question": "What is the standard production directory structure for an Express/Node.js backend, and what is the responsibility of each folder?",
        "answer": """
<pre><code>src/
├── controllers/   # Request-response logic & orchestration
├── db/            # Database connection setup & pool lifecycle
├── middlewares/   # Pipeline filters (auth, upload, rate-limit, error)
├── models/        # Mongoose schemas, indexes & domain methods
├── routes/        # URL endpoint definitions & middleware bindings
├── utils/         # Reusable helpers (asyncHandler, ApiError, ApiResponse)
├── app.js         # Express app config (cors, json parser, router mounting)
└── index.js       # Entry point (connects DB and starts HTTP server)</code></pre>
""",
        "tags": ["backend", "architecture", "folder-structure", "express"]
    },
    {
        "deck": "Web Tech::Backend::Architecture & Setup",
        "topic": "Modules",
        "question": "What is the difference between <b>CommonJS (CJS)</b> and <b>ECMAScript Modules (ESM)</b> in Node.js?",
        "answer": """
<table>
  <tr><th>Feature</th><th>CommonJS (CJS)</th><th>ECMAScript Modules (ESM)</th></tr>
  <tr><td><b>Syntax</b></td><td><code>const pkg = require('pkg')</code><br/><code>module.exports = ...</code></td><td><code>import pkg from 'pkg'</code><br/><code>export default ...</code></td></tr>
  <tr><td><b>Loading</b></td><td><b>Synchronous</b> at runtime</td><td><b>Asynchronous</b> static analysis before evaluation</td></tr>
  <tr><td><b>Tree-Shaking</b></td><td>Difficult/Impossible</td><td>Supported natively by modern bundlers</td></tr>
  <tr><td><b>Activation</b></td><td>Default in Node.js</td><td>Add <code>\"type\": \"module\"</code> to <code>package.json</code></td></tr>
  <tr><td><b>Top-level <code>await</code></b></td><td>Not supported in regular files</td><td>Supported natively</td></tr>
</table>
""",
        "tags": ["backend", "nodejs", "esm", "commonjs", "modules"]
    },

    # --- HTTP & SECURITY HEADERS ---
    {
        "deck": "Web Tech::Backend::HTTP & Headers",
        "topic": "HTTP Protocol",
        "question": "What is the difference between a <b>URI</b>, a <b>URL</b>, and a <b>URN</b>?",
        "answer": """
<ul>
  <li><b>URI (Uniform Resource Identifier):</b> The overarching umbrella term for all resource identifiers.</li>
  <li><b>URL (Uniform Resource Locator):</b> A URI that identifies a resource <i>by specifying how to access/locate it</i> (includes protocol, host, port, path):
    <pre><code>https://api.codebook.dev/v1/users?page=1</code></pre>
  </li>
  <li><b>URN (Uniform Resource Name):</b> A URI that identifies a resource <i>by persistent name</i> without specifying its location or access protocol:
    <pre><code>urn:isbn:0451450523</code></pre>
  </li>
</ul>
<p><i>Rule:</i> All URLs and URNs are URIs, but not all URIs are URLs.</p>
""",
        "tags": ["backend", "http", "uri", "url", "urn"]
    },
    {
        "deck": "Web Tech::Backend::HTTP & Headers",
        "topic": "HTTP Methods",
        "question": "Which HTTP methods are <b>Safe</b> and which are <b>Idempotent</b>?",
        "answer": """
<table>
  <tr><th>HTTP Method</th><th>Safe? (Does not alter server state)</th><th>Idempotent? (N requests === 1 request state)</th></tr>
  <tr><td><b>GET</b></td><td><b>Yes</b></td><td><b>Yes</b></td></tr>
  <tr><td><b>HEAD</b></td><td><b>Yes</b></td><td><b>Yes</b></td></tr>
  <tr><td><b>OPTIONS</b></td><td><b>Yes</b></td><td><b>Yes</b></td></tr>
  <tr><td><b>PUT</b></td><td>No</td><td><b>Yes</b> (completely replaces resource)</td></tr>
  <tr><td><b>DELETE</b></td><td>No</td><td><b>Yes</b> (deleting an already deleted resource leaves state identical)</td></tr>
  <tr><td><b>POST</b></td><td>No</td><td><b>No</b> (submitting twice creates two distinct records)</td></tr>
  <tr><td><b>PATCH</b></td><td>No</td><td><b>No</b> (can append or increment data, e.g. counter)</td></tr>
</table>
""",
        "tags": ["backend", "http", "idempotency", "rest-api"]
    },
    {
        "deck": "Web Tech::Backend::HTTP & Headers",
        "topic": "Status Codes",
        "question": "Explain the difference between HTTP Status Codes <b>401 Unauthorized</b> and <b>403 Forbidden</b>.",
        "answer": """
<ul>
  <li><b>401 Unauthorized (Unauthenticated):</b> The client has either <b>provided no credentials</b> or provided <b>invalid/expired credentials</b> (e.g., missing JWT, expired Access Token). The client can authenticate and retry.</li>
  <li><b>403 Forbidden:</b> The server <b>knows who the client is</b> (the identity is verified and authenticated), but the client <b>lacks the necessary authorization/permissions</b> to access the requested resource (e.g., a standard user trying to access <code>DELETE /api/v1/admin/users</code>). Retrying with the same credentials will fail.</li>
</ul>
""",
        "tags": ["backend", "http", "status-codes", "auth"]
    },

    # --- EXPRESS & MIDDLEWARES ---
    {
        "deck": "Web Tech::Backend::Express & Middlewares",
        "topic": "Middleware Architecture",
        "question": "What is an Express <b>Middleware</b> function, and what happens if <code>next()</code> is omitted without ending the response?",
        "answer": """
<p>A middleware is a function that has access to the Request object (<code>req</code>), the Response object (<code>res</code>), and the <code>next</code> function in the application’s request-response cycle:</p>
<pre><code>function myMiddleware(req, res, next) {
  // 1. Execute custom logic (auth check, logging, body validation)
  // 2. Modify req or res
  // 3. Pass control to next handler:
  next();
}</code></pre>
<div class="callout callout-warning">
  <b>What happens if <code>next()</code> is omitted?</b>
  If a middleware neither calls <code>next()</code> nor terminates the request with a response (e.g. <code>res.json()</code> or <code>res.end()</code>), <b>the request hangs indefinitely</b> until the client or gateway times out (HTTP 504).
</div>
""",
        "tags": ["backend", "express", "middlewares", "architecture"]
    },
    {
        "deck": "Web Tech::Backend::Express & Middlewares",
        "topic": "Express Configuration",
        "question": "Why is <code>express.json({ limit: \"16kb\" })</code> configured with an explicit limit in production?",
        "answer": """
<p>Without an explicit payload size limit, an attacker can launch a <b>Denial of Service (DoS)</b> or buffer overflow attack by sending massive multi-megabyte JSON payloads to standard API endpoints.</p>
<div class="callout">
  Parsing enormous JSON bodies ties up Node.js's single-threaded event loop CPU, starving legitimate requests and crashing server memory. Setting <code>{ limit: "16kb" }</code> safely caps JSON payloads to normal form sizes while blocking malicious payload bombs.
</div>
""",
        "tags": ["backend", "express", "security", "dos", "json"]
    },

    # --- DATABASE CONNECTION & RESILIENCE ---
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "Database Connection",
        "question": "What are the <b>Two Golden Rules</b> of database connectivity in backend engineering?",
        "answer": """
<ol>
  <li><b>Database Operations Can Always Fail:</b> Network latency, bad credentials, cluster failover, or server restarts can break connection. <b>Always wrap connection logic in <code>try...catch</code></b> or handle rejected promises.</li>
  <li><b>The Database Is in Another Continent:</b> Database servers reside across network boundaries (separate machines, Docker networks, or cloud regions). Every single database call takes time and is asynchronous. <b>Always use <code>async/await</code></b>.</li>
</ol>
<pre><code>const connectDB = async () => {
  try {
    const conn = await mongoose.connect(`${process.env.MONGODB_URI}/${DB_NAME}`);
    console.log(`MongoDB Connected: ${conn.connection.host}`);
  } catch (error) {
    console.error("MongoDB Connection Failed:", error);
    process.exit(1); // Immediate fail-fast shutdown
  }
};</code></pre>
""",
        "tags": ["backend", "database", "mongodb", "resilience"]
    },
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "Mongoose Internals",
        "question": "What is <b>Connection Pooling</b> in Mongoose, and why is creating new connections per request an anti-pattern?",
        "answer": """
<p><b>Connection Pooling:</b> When Mongoose connects, it opens a pool of persistent TCP sockets (default size: 5–10) and maintains them open.</p>
<ul>
  <li>When an Express controller executes a query, Mongoose leases an available connection from the pool, runs the query, and immediately returns the connection back to the pool.</li>
  <li><b>Anti-Pattern:</b> Opening and closing connections inside individual route handlers incurs enormous TCP/TLS handshake latency on every HTTP request and quickly exhausts database connection limits, crashing the server under load.</li>
</ul>
""",
        "tags": ["backend", "database", "pooling", "performance"]
    },

    # --- DATA MODELING & MONGOOSE ---
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "MongoDB & BSON",
        "question": "Compare <b>JSON</b> and <b>BSON</b>. What are 3 data types BSON supports that JSON does not?",
        "answer": """
<table>
  <tr><th>Feature</th><th>JSON</th><th>BSON (Binary JSON)</th></tr>
  <tr><td><b>Encoding</b></td><td>Human-readable plain text</td><td>Binary-encoded format</td></tr>
  <tr><td><b>Storage Efficiency</b></td><td>Inefficient for numbers & dates</td><td>Fast parsing with indexed field lengths</td></tr>
  <tr><td><b>Max Document Size</b></td><td>No inherent limit</td><td>Strict <b>16 Megabytes</b> limit in MongoDB</td></tr>
</table>
<p><b>Data Types BSON supports that JSON lacks:</b></p>
<ol>
  <li><code>ObjectId</code> (12-byte unique identifier)</li>
  <li><code>Date</code> (64-bit integer timestamp)</li>
  <li>Binary Data (<code>BinData</code> for buffers, encryption hashes)</li>
  <li>64-bit Integers (<code>Long</code>) and 128-bit Decimals (<code>Decimal128</code>)</li>
</ol>
""",
        "tags": ["backend", "mongodb", "bson", "json"]
    },
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "Data Modeling",
        "question": "When should you <b>Embed</b> documents versus <b>Reference</b> documents in MongoDB?",
        "answer": """
<ul>
  <li><b>Embed (Denormalized / Subdocuments):</b>
    <ul>
      <li>1-to-few relationships (e.g. User has 2–3 delivery addresses).</li>
      <li>Data that is always retrieved and updated together with the parent document.</li>
      <li>Requires atomic updates inside a single document.</li>
    </ul>
  </li>
  <li><b>Reference (Normalized / <code>ObjectId</code> with <code>ref</code>):</b>
    <ul>
      <li>1-to-many with unbounded growth (e.g., User has 100,000 comments or followers).</li>
      <li>Many-to-Many relationships.</li>
      <li>Preventing documents from hitting MongoDB's <b>16MB limit</b>.</li>
      <li>Data updated frequently and independently by multiple actors.</li>
    </ul>
  </li>
</ul>
""",
        "tags": ["backend", "mongodb", "mongoose", "data-modeling"]
    },
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "Data Modeling Case Study",
        "question": "Why is storing an array of subscriber IDs inside a User document a severe anti-pattern for a YouTube clone, and how does a <b>Junction Collection</b> solve it?",
        "answer": """
<div class="callout callout-warning">
  <b>Why Embedding Subscribers Fails:</b>
  1. <b>16MB Limit:</b> A popular channel with millions of subscribers will quickly exceed MongoDB's hard 16MB document cap.
  2. <b>Write Concurrency & Contention:</b> Hundreds of users subscribing simultaneously lock the exact same User document, creating severe database write bottlenecks.
</div>
<p><b>Solution: The Subscription Junction Collection:</b></p>
<pre><code>const subscriptionSchema = new Schema({
  subscriber: { type: Schema.Types.ObjectId, ref: "User" }, // Who is subscribing
  channel:    { type: Schema.Types.ObjectId, ref: "User" }, // Channel being subscribed to
}, { timestamps: true });</code></pre>
<p>Each subscription is an independent, lightweight document. Scales infinitely with zero write contention!</p>
""",
        "tags": ["backend", "mongodb", "mongoose", "junction-collection", "scaling"]
    },

    # --- API ARCHITECTURE & ERROR HANDLING ---
    {
        "deck": "Web Tech::Backend::API Architecture & Errors",
        "topic": "Error Handling",
        "question": "How does the <b><code>asyncHandler</code></b> higher-order function work in Express, and why is it used?",
        "answer": """
<p><code>asyncHandler</code> wraps asynchronous route controllers to catch rejected promises and forward errors to Express's global error handler automatically, removing repetitive <code>try...catch</code> boilerplate:</p>
<pre><code>const asyncHandler = (requestHandler) => {
  return (req, res, next) => {
    Promise.resolve(requestHandler(req, res, next)).catch((err) => next(err));
  };
};

// Usage:
export const getUserProfile = asyncHandler(async (req, res) => {
  const user = await User.findById(req.params.id);
  if (!user) throw new ApiError(404, "User not found");
  res.json(new ApiResponse(200, user, "Fetched successfully"));
});</code></pre>
""",
        "tags": ["backend", "express", "async-handler", "error-handling"]
    },
    {
        "deck": "Web Tech::Backend::API Architecture & Errors",
        "topic": "Error Handling",
        "question": "How does Express distinguish a standard middleware from an <b>Error-Handling Middleware</b>?",
        "answer": """
<p>Express checks the <b>function arity (number of declared arguments via <code>fn.length</code>)</b>:</p>
<ul>
  <li>Standard Middleware: Exactly <b>3 parameters</b>: <code>(req, res, next)</code></li>
  <li>Error-Handling Middleware: Exactly <b>4 parameters</b>: <code>(err, req, res, next)</code></li>
</ul>
<div class="callout callout-warning">
  <b>Crucial Gotcha:</b> You <i>must</i> declare all 4 parameters—even if you do not explicitly use <code>next</code> inside the function. If you omit <code>next</code>, <code>fn.length</code> becomes 3 and Express treats it as a standard middleware, bypassing it when errors occur!
</div>
""",
        "tags": ["backend", "express", "error-handler", "middlewares"]
    },
    {
        "deck": "Web Tech::Backend::API Architecture & Errors",
        "topic": "API Design Contracts",
        "question": "What standard properties should custom <code>ApiError</code> and <code>ApiResponse</code> classes provide?",
        "answer": """
<pre><code>class ApiError extends Error {
  constructor(statusCode, message = "Something went wrong", errors = [], stack = "") {
    super(message);
    this.statusCode = statusCode;
    this.data = null;
    this.success = false;
    this.errors = errors;
    if (stack) this.stack = stack;
    else Error.captureStackTrace(this, this.constructor);
  }
}

class ApiResponse {
  constructor(statusCode, data, message = "Success") {
    this.statusCode = statusCode;
    this.data = data;
    this.message = message;
    this.success = statusCode &lt; 400;
  }
}</code></pre>
""",
        "tags": ["backend", "api-architecture", "api-response", "api-error"]
    },

    # --- AUTHENTICATION & SECURITY ---
    {
        "deck": "Web Tech::Backend::Auth & Security",
        "topic": "Password Security",
        "question": "How do you securely hash passwords in Mongoose using a <code>pre('save')</code> hook?",
        "answer": """
<pre><code>userSchema.pre("save", async function(next) {
  // CRITICAL: Only hash if password field was modified (new user or password reset)
  if (!this.isModified("password")) return next();

  this.password = await bcrypt.hash(this.password, 10);
  next();
});</code></pre>
<div class="callout callout-warning">
  <b>Two Fatal Traps to Avoid:</b>
  1. <b>Never use an arrow function:</b> Arrow functions do not bind <code>this</code>. Mongoose needs <code>this</code> to reference the user document being saved.
  2. <b>Always check <code>isModified('password')</code>:</b> If omitted, updating a user's avatar or email will re-hash the already hashed password, permanently locking the user out!
</div>
""",
        "tags": ["backend", "auth", "bcrypt", "mongoose-hooks", "passwords"]
    },
    {
        "deck": "Web Tech::Backend::Auth & Security",
        "topic": "JWT Architecture",
        "question": "What is the anatomy of a <b>JSON Web Token (JWT)</b>?",
        "answer": """
<p>A JWT consists of 3 Base64Url-encoded strings separated by dots: <code>header.payload.signature</code></p>
<ol>
  <li><b>Header:</b> Specifies the token type (<code>JWT</code>) and cryptographic signing algorithm (e.g. <code>HS256</code>).</li>
  <li><b>Payload:</b> Contains user claims/metadata (e.g. <code>_id</code>, <code>email</code>, <code>username</code>, <code>exp</code>). <i>Warning: Base64Url is encoded, NOT encrypted! Never store passwords or secrets here.</i></li>
  <li><b>Signature:</b> Computed by taking the encoded header, encoded payload, and signing them with a server secret key:
    <pre><code>HMACSHA256(base64Url(header) + "." + base64Url(payload), secret)</code></pre>
  </li>
</ol>
""",
        "tags": ["backend", "jwt", "tokens", "security"]
    },
    {
        "deck": "Web Tech::Backend::Auth & Security",
        "topic": "JWT Strategy",
        "question": "Explain the <b>Dual-Token (Access Token + Refresh Token)</b> strategy.",
        "answer": """
<table>
  <tr><th>Feature</th><th>Access Token</th><th>Refresh Token</th></tr>
  <tr><td><b>Lifespan</b></td><td>Short (15 minutes – 1 hour)</td><td>Long (7 – 10 days)</td></tr>
  <tr><td><b>Storage</b></td><td>Memory or client auth header</td><td>Stored in Database (<code>User.refreshToken</code>) & <code>httpOnly</code> cookie</td></tr>
  <tr><td><b>Purpose</b></td><td>Sent with API requests for stateless auth verification</td><td>Sent exclusively to <code>/api/v1/users/refresh-token</code> to mint new access tokens</td></tr>
</table>
<div class="callout">
  <b>Why Dual Tokens?</b>
  If a stateless access token is intercepted, the attacker's window is limited to minutes.
  The server retains total control over sessions because revoking a user simply requires clearing their refresh token in the database.
</div>
""",
        "tags": ["backend", "jwt", "auth", "tokens", "refresh-token"]
    },
    {
        "deck": "Web Tech::Backend::Auth & Security",
        "topic": "Cookie Security",
        "question": "What do the cookie options <code>httpOnly: true</code>, <code>secure: true</code>, and <code>sameSite: 'strict'</code> protect against?",
        "answer": """
<ul>
  <li><b><code>httpOnly: true</code>:</b> Prevents client-side scripts from reading the cookie via <code>document.cookie</code>. Completely neutralizes token theft via <b>Cross-Site Scripting (XSS)</b> attacks.</li>
  <li><b><code>secure: true</code>:</b> Enforces that the browser will only transmit the cookie over encrypted <b>HTTPS</b> connections (never over unencrypted HTTP).</li>
  <li><b><code>sameSite: 'strict' | 'lax'</code>:</b> Controls whether cookies are sent with cross-site requests. Mitigates <b>Cross-Site Request Forgery (CSRF)</b> attacks by refusing to attach cookies when requests originate from external websites.</li>
</ul>
""",
        "tags": ["backend", "security", "cookies", "xss", "csrf"]
    },

    # --- FILE UPLOADS WITH MULTER & CLOUDINARY ---
    {
        "deck": "Web Tech::Backend::File Uploads",
        "topic": "Multer & Cloudinary",
        "question": "Describe the architecture of <b>Server-Mediated File Uploads</b> and why the local file must always be unlinked.",
        "answer": """
<ol>
  <li>Client submits multipart form data.</li>
  <li><b>Multer</b> intercepts request and writes file temporarily to local disk storage (e.g. <code>public/temp</code>).</li>
  <li>Custom utility uploads the temporary file from local disk to <b>Cloudinary</b>.</li>
  <li>Upon completion (or failure), the temporary local file <b>must be deleted</b> using <code>fs.unlinkSync(localFilePath)</code>.</li>
</ol>
<div class="callout callout-warning">
  <b>Critical Hard Disk Rule:</b>
  If local files are not unlinked inside a <code>try...finally</code> or error block, failed uploads will silently fill the server’s hard drive, causing complete server filesystem lockup.
</div>
""",
        "tags": ["backend", "multer", "cloudinary", "file-uploads"]
    },
    {
        "deck": "Web Tech::Backend::File Uploads",
        "topic": "Multer Upload Modes",
        "question": "Compare Multer's upload methods: <code>upload.single()</code>, <code>upload.array()</code>, and <code>upload.fields()</code>.",
        "answer": """
<ul>
  <li><b><code>upload.single(fieldName)</code>:</b> Accepts 1 file from a single field. Populates <b><code>req.file</code></b>.
    <pre><code>upload.single("avatar")</code></pre>
  </li>
  <li><b><code>upload.array(fieldName, maxCount)</code>:</b> Accepts multiple files under the <i>same</i> field name. Populates <b><code>req.files</code></b> as an Array.
    <pre><code>upload.array("photos", 5)</code></pre>
  </li>
  <li><b><code>upload.fields(fieldsArray)</code>:</b> Accepts a mix of different fields, each with its own max count. Populates <b><code>req.files</code></b> as an Object mapping field names to arrays.
    <pre><code>upload.fields([
  { name: "avatar", maxCount: 1 },
  { name: "coverImage", maxCount: 1 }
])</code></pre>
  </li>
</ul>
""",
        "tags": ["backend", "multer", "file-uploads", "express"]
    },

    # --- AGGREGATION & PAGINATION ---
    {
        "deck": "Web Tech::Backend::Aggregation & Pagination",
        "topic": "MongoDB Aggregation",
        "question": "What is the <b>MongoDB Aggregation Pipeline</b> mental model, and what do the <code>$match</code>, <code>$lookup</code>, <code>$group</code>, and <code>$project</code> stages do?",
        "answer": """
<p><b>Mental Model:</b> Documents flow through a multi-stage data processing pipeline (like an assembly line) where each stage transforms the stream of documents.</p>
<ul>
  <li><b><code>$match</code>:</b> Filters documents matching query criteria (acts like <code>find()</code>; utilizes indexes if placed first).</li>
  <li><b><code>$lookup</code>:</b> Performs a left outer join to an external collection in the same database to import related documents.</li>
  <li><b><code>$group</code>:</b> Groups input documents by a specified identifier expression (<code>_id</code>) and computes accumulators (<code>$sum</code>, <code>$avg</code>, <code>$push</code>).</li>
  <li><b><code>$project</code>:</b> Reshapes documents by specifying which fields to include (<code>1</code>), exclude (<code>0</code>), or compute anew.</li>
</ul>
""",
        "tags": ["backend", "mongodb", "aggregation", "pipeline"]
    },
    {
        "deck": "Web Tech::Backend::Aggregation & Pagination",
        "topic": "MongoDB Aggregation",
        "question": "What does the <b><code>$unwind</code></b> aggregation stage do?",
        "answer": """
<p><code>$unwind</code> deconstructs an array field from the input documents to output a document for <b>each element</b> in the array.</p>
<pre><code>// Input document:
{ _id: 1, item: "Chai", tags: ["hot", "spiced"] }

// After stage: { $unwind: "$tags" }
{ _id: 1, item: "Chai", tags: "hot" }
{ _id: 1, item: "Chai", tags: "spiced" }</code></pre>
<p>Commonly used after a <code>$lookup</code> when joining a 1-to-1 relationship to convert the 1-element array returned by <code>$lookup</code> into a direct subdocument object.</p>
""",
        "tags": ["backend", "mongodb", "aggregation", "unwind"]
    },

    # --- CONTROLLERS & CRUD ---
    {
        "deck": "Web Tech::Backend::Controllers & CRUD",
        "topic": "Mongoose CRUD",
        "question": "Why are the options <code>{ new: true, runValidators: true }</code> critical when calling <code>Model.findByIdAndUpdate()</code>?",
        "answer": """
<pre><code>const updatedUser = await User.findByIdAndUpdate(
  userId,
  { $set: { fullName: req.body.fullName } },
  { new: true, runValidators: true }
);</code></pre>
<ol>
  <li><b><code>{ new: true }</code>:</b> By default, Mongoose returns the <i>pre-modification original document</i>! Passing <code>{ new: true }</code> forces Mongoose to return the newly updated document.</li>
  <li><b><code>{ runValidators: true }</code>:</b> By default, Mongoose schema validators (e.g. <code>required</code>, <code>minlength</code>, custom validators) only execute during <code>.save()</code>. Updates bypass validation unless <code>runValidators: true</code> is explicitly passed!</li>
</ol>
""",
        "tags": ["backend", "mongoose", "crud", "validation", "gotchas"]
    },
    {
        "deck": "Web Tech::Backend::Controllers & CRUD",
        "topic": "Mongoose Queries",
        "question": "How do you exclude sensitive fields like passwords from Mongoose query results?",
        "answer": """
<p>Use the <b><code>.select()</code></b> query projection method with a minus sign (<code>-</code>) preceding the field names:</p>
<pre><code>// Exclude password and refreshToken:
const user = await User.findById(userId).select("-password -refreshToken");

// Or explicitly mark it in the schema definition:
const userSchema = new Schema({
  password: {
    type: String,
    required: true,
    select: false, // Excluded by default from all queries!
  }
});

// If select: false is used, retrieve it explicitly when verifying password:
const userWithPass = await User.findOne({ email }).select("+password");</code></pre>
""",
        "tags": ["backend", "mongoose", "queries", "security", "passwords"]
    },

    # --- ADVANCED BACKEND EXPANSIONS ---
    {
        "deck": "Web Tech::Backend::HTTP & Headers",
        "topic": "CORS Architecture",
        "question": "What triggers a <b>CORS Preflight (<code>OPTIONS</code>)</b> request, and what headers are exchanged?",
        "answer": """
<p>A browser automatically sends a preflight <code>OPTIONS</code> request before the actual request if the request is <b>NOT a Simple Request</b>.</p>
<div class="callout callout-warning">
  <b>Preflight Triggers:</b>
  1. Using methods other than <code>GET</code>, <code>HEAD</code>, or <code>POST</code> (e.g., <code>PUT</code>, <code>DELETE</code>, <code>PATCH</code>).
  2. Setting custom headers (e.g., <code>Authorization</code>, <code>X-Custom-Header</code>).
  3. Setting <code>Content-Type</code> to anything other than <code>application/x-www-form-urlencoded</code>, <code>multipart/form-data</code>, or <code>text/plain</code> (e.g. <b><code>application/json</code></b>).
</div>
<p><b>Server Preflight Response Headers:</b></p>
<ul>
  <li><code>Access-Control-Allow-Origin: https://frontend.com</code></li>
  <li><code>Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS</code></li>
  <li><code>Access-Control-Allow-Headers: Content-Type, Authorization</code></li>
  <li><code>Access-Control-Allow-Credentials: true</code></li>
</ul>
""",
        "tags": ["backend", "cors", "http", "security", "preflight"]
    },
    {
        "deck": "Web Tech::Backend::Architecture & Setup",
        "topic": "Node.js Event Loop",
        "question": "Compare <code>process.nextTick()</code> and <code>setImmediate()</code> in Node.js.",
        "answer": """
<table>
  <tr><th>Method</th><th>Queue / Phase</th><th>Execution Timing</th></tr>
  <tr><td><b><code>process.nextTick()</code></b></td><td><code>nextTickQueue</code> (Microtask-level)</td><td>Fires <b>immediately</b> after the current operation finishes on the call stack, <i>before</i> the event loop moves to any other phase or microtask. Can cause I/O starvation if called recursively.</td></tr>
  <tr><td><b><code>setImmediate()</code></b></td><td><b>Check Phase</b> of the Node.js Event Loop</td><td>Fires on the subsequent turn of the event loop inside the dedicated <b>Check phase</b> (after I/O polling).</td></tr>
</table>
""",
        "tags": ["backend", "nodejs", "event-loop", "nextTick", "setImmediate"]
    },
    {
        "deck": "Web Tech::Backend::Auth & Security",
        "topic": "Token Rotation & Reuse Detection",
        "question": "What is <b>Refresh Token Rotation with Reuse Detection</b>, and how does it prevent token theft?",
        "answer": """
<p><b>Refresh Token Rotation:</b> Every time a client exchanges a refresh token for a new access token, the server issues a <b>brand new refresh token</b> and invalidates the old one.</p>
<div class="callout callout-warning">
  <b>Automatic Reuse Detection:</b>
  If an attacker steals a refresh token and uses it <i>after</i> the legitimate user has already rotated it:
  1. The server detects that an <b>already-consumed (invalidated) refresh token</b> is being presented.
  2. The server recognizes this as active token theft!
  3. The server immediately <b>revokes all refresh tokens and sessions for that entire user</b>, forcing immediate re-authentication and locking out the attacker.
</div>
""",
        "tags": ["backend", "auth", "jwt", "refresh-token", "token-rotation", "security"]
    },
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "Mongoose Indexing",
        "question": "What are <b>Compound Indexes</b> and <b>TTL (Time-To-Live) Indexes</b> in MongoDB/Mongoose?",
        "answer": """
<ul>
  <li><b>Compound Index:</b> An index on two or more fields simultaneously. Supports queries that filter or sort by the indexed prefix:
    <pre><code>// Compound index on channel and subscriber:
subscriptionSchema.index({ channel: 1, subscriber: 1 }, { unique: true });</code></pre>
    <i>Benefit:</i> Prevents a user from subscribing to the same channel twice (unique constraint) and speeds up dual-field queries.
  </li>
  <li><b>TTL Index:</b> Automatically deletes documents after a specified duration:
    <pre><code>// Auto-delete OTP verification codes after 10 minutes:
otpSchema.index({ createdAt: 1 }, { expireAfterSeconds: 600 });</code></pre>
  </li>
</ul>
""",
        "tags": ["backend", "mongodb", "mongoose", "indexing", "ttl-index"]
    },
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "Mongoose Virtuals",
        "question": "What are <b>Mongoose Virtuals</b>, and how do you include them in <code>res.json()</code> output?",
        "answer": """
<p><b>Virtuals</b> are document properties that you can get and set but that are <b>NOT persisted in MongoDB storage</b> (computed dynamically on the fly):</p>
<pre><code>userSchema.virtual("fullName").get(function() {
  return `${this.firstName} ${this.lastName}`;
});</code></pre>
<div class="callout callout-warning">
  <b>Critical Gotcha for API Responses:</b>
  By default, Mongoose does NOT include virtuals when converting documents to JSON.
  You must enable them in the schema options:
  <pre><code>const userSchema = new Schema({ ... }, {
  toJSON: { virtuals: true },
  toObject: { virtuals: true }
});</code></pre>
</div>
""",
        "tags": ["backend", "mongoose", "virtuals", "schema", "json"]
    },
    {
        "deck": "Web Tech::Backend::Database & Mongoose",
        "topic": "Transactions",
        "question": "How do you run an <b>ACID Multi-Document Transaction</b> in MongoDB with Mongoose?",
        "answer": """
<p>Transactions ensure that multiple database writes succeed together or abort completely:</p>
<pre><code>const session = await mongoose.startSession();
session.startTransaction();

try {
  // Pass { session } to all database operations:
  await Account.findByIdAndUpdate(senderId, { $inc: { balance: -100 } }, { session });
  await Account.findByIdAndUpdate(receiverId, { $inc: { balance: 100 } }, { session });

  await session.commitTransaction(); // Commit changes atomically
} catch (error) {
  await session.abortTransaction();  // Rollback on any failure!
  throw error;
} finally {
  session.endSession();
}</code></pre>
""",
        "tags": ["backend", "mongodb", "transactions", "acid", "mongoose"]
    }
]
