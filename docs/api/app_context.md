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

#### `json`

```up
func json(payload: str) -> Context
```

Sets an `application/json` response payload.

| Parameter | Description |
| --- | --- |
| `payload` | Serialized JSON string. |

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

Streams `count` Server-Sent Events using a stackful `side` coroutine directly to `clientFd`.

| Parameter | Description |
| --- | --- |
| `topic` | Event topic name. |
| `count` | Number of events to stream. |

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

