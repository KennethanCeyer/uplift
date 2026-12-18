# Module `app.context`

Source: `src/app/context.up`

Request/response Context abstraction for uplift's ergonomic `@route.group`, `@get`/`@post`, `@middleware`, and `@interceptor` handlers.

## Classes

### `Context`

```up
class Context
```

Unified request and response context passed to every uplift route handler and middleware function.

#### Fields

| Field | Declaration |
| --- | --- |
| `req` | `req: HttpRequest` |
| `res` | `res: HttpResponse` |
| `clientFd` | `clientFd: int` |
| `cancelHandle` | `cancelHandle: int` |
| `appConfig` | `appConfig: Map<str,str>` |
| `locals` | `locals: Map<str,str>` |
| `aborted` | `aborted: bool` |
| `written` | `written: bool` |
| `detached` | `detached: bool` |
| `upstreamFd` | `upstreamFd: int` |
| `keepAlive` | `keepAlive: bool` |
| `hasError` | `hasError: bool` |
| `errMsg` | `errMsg: str` |

#### `init`

```up
func init(req: HttpRequest, res: HttpResponse, clientFd: int, cancelHandle: int, appConfig: Map<str,str>)
```

Initializes a request context for either live socket execution (`clientFd >= 0`) or in-process testing (`clientFd == -1`).

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP/1.1 request. |
| `res` | Outbound fluent HTTP response builder. |
| `clientFd` | Connected client socket descriptor, or `-1` in zero-socket test mode. |
| `cancelHandle` | Native cancellation token handle, or `0`. |
| `appConfig` | Shared key-value configuration map attached to `UpliftApp`. |

#### `method`

```up
func method() -> str
```

Returns the uppercase HTTP request verb (`GET`, `POST`, etc.).

**Returns:** HTTP method string.

#### `path`

```up
func path() -> str
```

Returns the normalized request path without query string.

**Returns:** URL path string.

#### `rawQuery`

```up
func rawQuery() -> str
```

Returns the raw URL query string without leading `?`.

**Returns:** Raw query string.

#### `param`

```up
func param(name: str) -> str
```

Returns matched dynamic path parameter `name` (e.g. `:id` or `*filepath`), or empty string when absent.

| Parameter | Description |
| --- | --- |
| `name` | Parameter name without leading `:` or `*`. |

**Returns:** Matched parameter value.

#### `paramOr`

```up
func paramOr(name: str, fallback: str) -> str
```

Returns matched dynamic path parameter `name`, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `name` | Parameter name. |
| `fallback` | Fallback value. |

**Returns:** Matched parameter value or `fallback`.

#### `query`

```up
func query(name: str, fallback: str) -> str
```

Returns query string parameter `name`, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `name` | Query parameter key. |
| `fallback` | Default string value. |

**Returns:** Decoded query value or `fallback`.

#### `header`

```up
func header(name: str) -> str
```

Returns request header `name` case-insensitively, or empty string when absent.

| Parameter | Description |
| --- | --- |
| `name` | Header field name. |

**Returns:** Header value string.

#### `headerOr`

```up
func headerOr(name: str, fallback: str) -> str
```

Returns request header `name` case-insensitively, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `name` | Header field name. |
| `fallback` | Default string value. |

**Returns:** Header value string or `fallback`.

#### `body`

```up
func body() -> str
```

Returns the raw HTTP request payload body.

**Returns:** Request body string.

#### `jsonBody`

```up
func jsonBody() -> Json
```

Parses the request body as a `Json` value tree.

**Returns:** Parsed `Json` value.

#### `cookies`

```up
func cookies() -> Map<str,str>
```

Parses all incoming request cookies from the `Cookie` header.

**Returns:** Map of cookie names to values.

#### `cookie`

```up
func cookie(name: str, fallback: str) -> str
```

Returns the value of incoming request cookie `name`, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `fallback` | Default value when cookie is missing. |

**Returns:** Cookie value or `fallback`.

#### `setCookie`

```up
func setCookie(name: str, val: str, opts: CookieOptions) -> Context
```

Sets an outbound `Set-Cookie` header using structured `CookieOptions`.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `val` | Cookie value. |
| `opts` | Cookie attribute options (`Path`, `HttpOnly`, `Secure`, `SameSite`, `Max-Age`). |

**Returns:** This `Context` for fluent chaining.

#### `clearCookie`

```up
func clearCookie(name: str, path: str) -> Context
```

Expires an outbound cookie immediately (`Max-Age=0`).

| Parameter | Description |
| --- | --- |
| `name` | Cookie name to clear. |
| `path` | Cookie path scope (defaults to `/` when empty). |

**Returns:** This `Context` for fluent chaining.

#### `setSignedCookie`

```up
func setSignedCookie(name: str, val: str, secret: str, opts: CookieOptions) -> Context
```

Sets an HMAC-SHA256 signed `Set-Cookie` header so tampering is detected on subsequent requests.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `val` | Plain cookie value. |
| `secret` | Server signing secret. |
| `opts` | Cookie attribute options. |

**Returns:** This `Context` for fluent chaining.

#### `signedCookie`

```up
func signedCookie(name: str, secret: str, fallback: str) -> str
```

Reads and verifies an HMAC-SHA256 signed incoming cookie, returning `fallback` when absent or tampered.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `secret` | Server signing secret. |
| `fallback` | Default value on missing or invalid signature. |

**Returns:** Verified plain cookie value or `fallback`.

#### `setEncryptedCookie`

```up
func setEncryptedCookie(name: str, val: str, secret: str, opts: CookieOptions) -> Context
```

Encrypts and authenticates a cookie value (Encrypt-then-MAC) and appends the `Set-Cookie` header.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `val` | Sensitive plaintext cookie value. |
| `secret` | Server encryption secret. |
| `opts` | Cookie attribute options. |

**Returns:** This `Context` for fluent chaining.

#### `encryptedCookie`

```up
func encryptedCookie(name: str, secret: str, fallback: str) -> str
```

Authenticates and decrypts an incoming encrypted cookie, returning `fallback` when missing or tampered.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `secret` | Server encryption secret. |
| `fallback` | Default value on missing or invalid cookie. |

**Returns:** Decrypted plaintext value or `fallback`.

#### `formValues`

```up
func formValues() -> Map<str,str>
```

Parses an `application/x-www-form-urlencoded` request body into a decoded field map.

**Returns:** Map of form field keys to decoded values.

#### `formValue`

```up
func formValue(key: str, fallback: str) -> str
```

Returns a single URL-encoded form field value, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `key` | Form field name. |
| `fallback` | Default string value. |

**Returns:** Decoded form value or `fallback`.

#### `multipart`

```up
func multipart() -> MultipartForm
```

Parses an RFC 7578 `multipart/form-data` request body into fields and uploaded files.

**Returns:** Parsed `MultipartForm`.

#### `multipartStrict`

```up
func multipartStrict(limits: MultipartLimits) -> MultipartStreamParser
```

Parses a `multipart/form-data` request body enforcing `limits` (size caps, file count, MIME allowlist, filename sanitization).
Automatically populates an RFC 7807 `413`/`415`/`400` response and sets `aborted = true` on violation.

| Parameter | Description |
| --- | --- |
| `limits` | Active `MultipartLimits` security configuration. |

**Returns:** `MultipartStreamParser` containing parsed form or error details.

#### `validate`

```up
func validate(schema: RequestSchema) -> ValidationResult
```

Validates this request against a declarative `RequestSchema`; on failure populates RFC 7807 `422 Unprocessable Entity` with field errors and aborts.

| Parameter | Description |
| --- | --- |
| `schema` | Declarative `RequestSchema` for Path, Query, Header, and JSON Body. |

**Returns:** `ValidationResult` (`ok == true` when all rules passed).

#### `formFile`

```up
func formFile(name: str) -> MultipartPart?
```

Returns the first uploaded file part matching `name` from a `multipart/form-data` request, or `nil`.

| Parameter | Description |
| --- | --- |
| `name` | Form input field name. |

**Returns:** Matching `MultipartPart`, or `nil`.

#### `bearerToken`

```up
func bearerToken() -> str
```

Extracts the Bearer token from `Authorization: Bearer <token>`, or returns `""` when absent.

**Returns:** Bearer token string.

#### `basicAuth`

```up
func basicAuth() -> BasicCredentials
```

Parses HTTP Basic authentication credentials from the `Authorization` header.

**Returns:** Decoded `BasicCredentials` (`valid == true` on valid Basic auth).

#### `clientIp`

```up
func clientIp() -> str
```

Resolves the originating client IP address, honoring `X-Forwarded-For` / `X-Real-IP` when `useTrustProxy(true)` is active.

**Returns:** Client IP address string.

#### `scheme`

```up
func scheme() -> str
```

Resolves the effective request URL scheme (`"https"` or `"http"`) from TLS state and optional trusted proxy headers.

**Returns:** `"https"` or `"http"`.

#### `host`

```up
func host() -> str
```

Resolves the effective request authority host, honoring `X-Forwarded-Host` when `useTrustProxy(true)` is active.

**Returns:** Host authority string.

#### `isSecure`

```up
func isSecure() -> bool
```

Reports whether this request arrived over HTTPS (either native TLS termination or trusted proxy `X-Forwarded-Proto: https`).

**Returns:** True if the effective scheme is `"https"`.

#### `accepts`

```up
func accepts(mediaType: str) -> bool
```

Reports whether the client's `Accept` header permits `mediaType`.

| Parameter | Description |
| --- | --- |
| `mediaType` | Target MIME type such as `application/json` or `text/html`. |

**Returns:** True if accepted.

#### `config`

```up
func config(key: str, fallback: str) -> str
```

Reads an application-level configuration value set via `UpliftApp.set(key, val)`.

| Parameter | Description |
| --- | --- |
| `key` | Configuration key. |
| `fallback` | Fallback string when unset. |

**Returns:** Configuration value or `fallback`.

#### `setLocal`

```up
func setLocal(key: str, val: str) -> Context
```

Stores a request-scoped local value (e.g. authenticated user identity from middleware).

| Parameter | Description |
| --- | --- |
| `key` | Local key name. |
| `val` | Local string value. |

**Returns:** This `Context` for fluent chaining.

#### `local`

```up
func local(key: str, fallback: str) -> str
```

Retrieves a request-scoped local value set by earlier middleware, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `key` | Local key name. |
| `fallback` | Default string value. |

**Returns:** Local value or `fallback`.

#### `status`

```up
func status(code: int) -> Context
```

Sets the HTTP response status code.

| Parameter | Description |
| --- | --- |
| `code` | Standard HTTP status code. |

**Returns:** This `Context` for fluent chaining.

#### `setHeader`

```up
func setHeader(key: str, val: str) -> Context
```

Appends a custom HTTP response header.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `val` | Header field value. |

**Returns:** This `Context` for fluent chaining.

#### `cacheControl`

```up
func cacheControl(directive: str) -> Context
```

Sets the `Cache-Control` response header directive (for example `public, max-age=3600` or `no-store`).

| Parameter | Description |
| --- | --- |
| `directive` | Cache-Control directive string. |

**Returns:** This `Context` for fluent chaining.

#### `json`

```up
func json(payload: str) -> Context
```

Sets an `application/json` response payload.

| Parameter | Description |
| --- | --- |
| `payload` | Serialized JSON string. |

**Returns:** This `Context` for fluent chaining.

#### `created`

```up
func created(payload: str) -> Context
```

Sets a `201 Created` JSON response payload.

| Parameter | Description |
| --- | --- |
| `payload` | Serialized JSON string. |

**Returns:** This `Context` for fluent chaining.

#### `problem`

```up
func problem(statusCode: int, title: str, detail: str) -> Context
```

Sets an RFC 7807 / RFC 9457 Problem Details (`application/problem+json`) structured error response.
Automatically populates `instance` with the request path and includes `requestId` when `X-Request-Id` is active.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP error status code. |
| `title` | Short human-readable summary of the problem type. |
| `detail` | Specific explanation for this occurrence. |

**Returns:** This `Context` for fluent chaining.

#### `problemWithType`

```up
func problemWithType(statusCode: int, typeUri: str, title: str, detail: str) -> Context
```

Sets an RFC 7807 / RFC 9457 Problem Details response with an explicit `type` URI.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP error status code. |
| `typeUri` | Problem type URI reference. |
| `title` | Short human-readable summary of the problem type. |
| `detail` | Specific explanation for this occurrence. |

**Returns:** This `Context` for fluent chaining.

#### `badRequest`

```up
func badRequest(detail: str) -> Context
```

Sets a `400 Bad Request` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `unauthorized`

```up
func unauthorized(detail: str) -> Context
```

Sets a `401 Unauthorized` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `forbidden`

```up
func forbidden(detail: str) -> Context
```

Sets a `403 Forbidden` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `notFound`

```up
func notFound(detail: str) -> Context
```

Sets a `404 Not Found` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `conflict`

```up
func conflict(detail: str) -> Context
```

Sets a `409 Conflict` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `payloadTooLarge`

```up
func payloadTooLarge(detail: str) -> Context
```

Sets a `413 Payload Too Large` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `unprocessable`

```up
func unprocessable(detail: str) -> Context
```

Sets a `422 Unprocessable Entity` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Validation error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `tooManyRequests`

```up
func tooManyRequests(detail: str) -> Context
```

Sets a `429 Too Many Requests` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Rate limit explanation. |

**Returns:** This `Context` for fluent chaining.

#### `internalError`

```up
func internalError(detail: str) -> Context
```

Sets a `500 Internal Server Error` RFC 7807 problem response.

| Parameter | Description |
| --- | --- |
| `detail` | Error detail explanation. |

**Returns:** This `Context` for fluent chaining.

#### `abortProblem`

```up
func abortProblem(statusCode: int, title: str, detail: str) -> Context
```

Aborts remaining middleware and handlers with an RFC 7807 `application/problem+json` response.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP error status code. |
| `title` | Short human-readable summary of the problem type. |
| `detail` | Specific explanation for this occurrence. |

**Returns:** This `Context` for fluent chaining.

#### `text`

```up
func text(payload: str) -> Context
```

Sets a `text/plain` response payload.

| Parameter | Description |
| --- | --- |
| `payload` | Plain text string. |

**Returns:** This `Context` for fluent chaining.

#### `html`

```up
func html(payload: str) -> Context
```

Sets a `text/html` response payload.

| Parameter | Description |
| --- | --- |
| `payload` | HTML document string. |

**Returns:** This `Context` for fluent chaining.

#### `noContent`

```up
func noContent() -> Context
```

Configures a `204 No Content` empty response.

**Returns:** This `Context` for fluent chaining.

#### `redirect`

```up
func redirect(location: str, code: int) -> Context
```

Configures an HTTP redirect response (`301`, `302`, `307`, `308`).

| Parameter | Description |
| --- | --- |
| `location` | Destination URL or path. |
| `code` | Redirect status code. |

**Returns:** This `Context` for fluent chaining.

#### `file`

```up
func file(filePath: str) -> Context
```

Configures a zero-copy file download response backed by `sendfile(2)`.

| Parameter | Description |
| --- | --- |
| `filePath` | Readable filesystem path. |

**Returns:** This `Context` for fluent chaining.

#### `download`

```up
func download(filePath: str, filename: str) -> Context
```

Configures a browser attachment download with `Content-Disposition: attachment; filename="..."`.

| Parameter | Description |
| --- | --- |
| `filePath` | Readable filesystem path. |
| `filename` | Suggested download filename presented by the browser. |

**Returns:** This `Context` for fluent chaining.

#### `sendFile`

```up
func sendFile(rootDir: str, relPath: str) -> Context
```

Streams a static file safely under `rootDir` directly to `clientFd` using zero-copy `sendfile(2)`.

| Parameter | Description |
| --- | --- |
| `rootDir` | Canonical static root directory. |
| `relPath` | Relative path inside `rootDir`. |

**Returns:** This `Context` for fluent chaining.

#### `sse`

```up
func sse(topic: str, count: int) -> Context
```

Streams `count` Server-Sent Events using a stackful `side` coroutine directly to `clientFd`, automatically honoring `Last-Event-ID` resumption when present.

| Parameter | Description |
| --- | --- |
| `topic` | Event topic name. |
| `count` | Number of events to stream. |

**Returns:** This `Context` for fluent chaining.

#### `lastEventId`

```up
func lastEventId() -> int
```

Returns the parsed client `Last-Event-ID` integer header (`0` when absent or invalid).

**Returns:** Last received SSE event ID, or `0`.

#### `sseEvents`

```up
func sseEvents(events: List<SseEvent>, retryMs: int) -> Context
```

Emits an optional SSE `retry` hint and a batched list of `SseEvent` frames in a single write (or populates `res.eventStream` in zero-port `TestApp` mode).

| Parameter | Description |
| --- | --- |
| `events` | Ordered list of `SseEvent` records to transmit. |
| `retryMs` | Optional client reconnection hint in milliseconds (`<= 0` to omit). |

**Returns:** This `Context` for fluent chaining.

#### `markWritten`

```up
func markWritten(keepOpen: bool) -> Context
```

Marks the response as already streamed directly to `clientFd` (e.g. from a streaming proxy or custom writer).

| Parameter | Description |
| --- | --- |
| `keepOpen` | True if the socket may remain open for HTTP/1.1 Keep-Alive. |

**Returns:** This `Context` for fluent chaining.

#### `detach`

```up
func detach() -> int
```

Detaches ownership of the raw `clientFd` socket from the worker event loop so a background `up` task can stream long-lived responses (such as SSE or upstream proxies) without blocking the reactor.
The caller becomes responsible for calling `net.closeFd(fd)` once streaming finishes.

**Returns:** Raw client socket descriptor (`-1` in zero-socket test mode).

#### `pipeUpstream`

```up
func pipeUpstream(ufd: int) -> Context
```

Registers a connected upstream TCP socket `ufd` with the worker epoll reactor so upstream response bytes stream non-blockingly directly to `clientFd` without spawning threads or blocking the event loop.
Both `ufd` and `clientFd` are closed automatically when either peer finishes or disconnects.

| Parameter | Description |
| --- | --- |
| `ufd` | Connected upstream socket descriptor (request already written). |

**Returns:** This `Context` for fluent chaining.

#### `writeRaw`

```up
func writeRaw(wireBytes: str) -> Context
```

Writes raw wire bytes directly to `clientFd` and marks the response as written.

| Parameter | Description |
| --- | --- |
| `wireBytes` | Complete HTTP response bytes. |

**Returns:** This `Context` for fluent chaining.

#### `abort`

```up
func abort(statusCode: int, jsonBody: str) -> Context
```

Aborts remaining middleware and route handlers and writes a JSON error response with `statusCode`.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP error status code (`400`, `401`, `403`, `429`, etc.). |
| `jsonBody` | Serialized JSON error body. |

**Returns:** This `Context` for fluent chaining.

#### `statusCode`

```up
func statusCode() -> int
```

Returns the current HTTP response status code.

**Returns:** HTTP status code integer.

#### `responseBody`

```up
func responseBody() -> str
```

Returns the current buffered HTTP response body string (useful inside `@interceptor` `after` hooks).

**Returns:** Buffered response body string.

#### `error`

```up
func error() -> str
```

Returns the error message captured from a thrown handler exception, or empty string when none.

**Returns:** Captured error message.

#### `hasErr`

```up
func hasErr() -> bool
```

Reports whether an unhandled handler error is currently recorded on this context.

**Returns:** True if an error is pending.

#### `setError`

```up
func setError(msg: str) -> Context
```

Records an error message on this context so `@interceptor` `onError` hooks can inspect or transform it.

| Parameter | Description |
| --- | --- |
| `msg` | Error message text. |

**Returns:** This `Context` for fluent chaining.

#### `clearError`

```up
func clearError() -> Context
```

Marks the pending error as handled while preserving `c.error()` text for response formatting.

**Returns:** This `Context` for fluent chaining.

