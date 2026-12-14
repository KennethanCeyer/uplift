# Module `middleware.middleware`

Source: `src/middleware/middleware.up`

Composable HTTP middleware pipeline providing request IDs, CORS, security headers, rate limiting, body size limits, cooperative cancellation checks, and upquery request telemetry.

## Classes

### `RateLimiter`

```up
class RateLimiter
```

Fixed-window per-client rate limiter for abuse protection and backpressure.

#### Fields

| Field | Declaration |
| --- | --- |
| `maxRequests` | `maxRequests: int` |
| `windowMs` | `windowMs: int` |
| `windowStartMs` | `windowStartMs: int` |
| `counts` | `counts: Map<str,int>` |

#### `init`

```up
func init(maxRequests: int, windowMs: int)
```

Initializes a fixed-window rate limiter.

| Parameter | Description |
| --- | --- |
| `maxRequests` | Maximum permitted requests per client key within each window. |
| `windowMs` | Window duration in milliseconds. |

#### `allow`

```up
func allow(clientKey: str) -> bool
```

Checks and consumes one quota unit for `clientKey`, resetting the window when expired.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier such as IP address or API key. |

**Returns:** True if the request is within quota, false when rate-limited.

#### `remaining`

```up
func remaining(clientKey: str) -> int
```

Returns the remaining request quota for `clientKey` in the current window.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier. |

**Returns:** Remaining allowed requests (`>= 0`).

### `MiddlewareContext`

```up
class MiddlewareContext
```

Mutable per-request middleware execution context tracking timing, abort state, and response mutation.

#### Fields

| Field | Declaration |
| --- | --- |
| `req` | `req: HttpRequest` |
| `res` | `res: HttpResponse` |
| `aborted` | `aborted: bool` |
| `startUs` | `startUs: int` |
| `clientKey` | `clientKey: str` |

#### `init`

```up
func init(req: HttpRequest, res: HttpResponse, clientKey: str)
```

Initializes a middleware context for a single HTTP request lifecycle.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `res` | Mutable HTTP response builder. |
| `clientKey` | Client identifier string for rate limiting and logging. |

#### `abortJson`

```up
func abortJson(statusCode: int, message: str)
```

Aborts further middleware and route execution with an explicit HTTP status and JSON error payload.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP error status code. |
| `message` | Human-readable error message. |

### `MiddlewarePipeline`

```up
class MiddlewarePipeline
```

Composable HTTP middleware pipeline enforcing security, CORS, rate limits, cancellation, and structured telemetry.

#### Fields

| Field | Declaration |
| --- | --- |
| `enableCors` | `enableCors: bool` |
| `corsOrigin` | `corsOrigin: str` |
| `enableSecurityHeaders` | `enableSecurityHeaders: bool` |
| `enableRequestId` | `enableRequestId: bool` |
| `maxBodyBytes` | `maxBodyBytes: int` |
| `enableRateLimit` | `enableRateLimit: bool` |
| `limiter` | `limiter: RateLimiter` |
| `reqCounter` | `reqCounter: int` |
| `records` | `records: list<RequestRecord>` |
| `maxRecords` | `maxRecords: int` |

#### `init`

```up
func init()
```

Initializes a middleware pipeline with sensible production defaults.

#### `withCors`

```up
func withCors(origin: str) -> MiddlewarePipeline
```

Enables CORS headers and automatic `OPTIONS` preflight handling for `origin`.

| Parameter | Description |
| --- | --- |
| `origin` | Allowed origin such as `*` or `https://app.example.com`. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withRateLimit`

```up
func withRateLimit(maxRequests: int, windowMs: int) -> MiddlewarePipeline
```

Enables fixed-window rate limiting across client keys.

| Parameter | Description |
| --- | --- |
| `maxRequests` | Maximum requests per window. |
| `windowMs` | Window length in milliseconds. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withMaxBodyBytes`

```up
func withMaxBodyBytes(limitBytes: int) -> MiddlewarePipeline
```

Configures the maximum accepted request payload size in bytes.

| Parameter | Description |
| --- | --- |
| `limitBytes` | Payload size threshold in bytes. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `runBefore`

```up
func runBefore(ctx: MiddlewareContext) -> bool
```

Executes all pre-handler middleware checks (request ID, cancellation, CORS preflight, body limit, rate limit).

| Parameter | Description |
| --- | --- |
| `ctx` | Active MiddlewareContext for the request. |

**Returns:** True if processing should continue to the route handler, false if aborted.

#### `runAfter`

```up
func runAfter(ctx: MiddlewareContext, bytesSent: int) -> RequestRecord
```

Records structured request completion telemetry and latency in microseconds.

| Parameter | Description |
| --- | --- |
| `ctx` | Completed MiddlewareContext. |
| `bytesSent` | Total response payload bytes written. |

**Returns:** Recorded RequestRecord entry.

#### `slowestRequests`

```up
func slowestRequests(minLatencyUs: int, limit: int) -> list<RequestRecord>
```

Queries the slowest recorded requests using upquery via the `list<RequestRecord>` receiver extension.

| Parameter | Description |
| --- | --- |
| `minLatencyUs` | Minimum latency threshold in microseconds. |
| `limit` | Maximum records to return. |

**Returns:** Slowest RequestRecord entries ordered by descending latency.

#### `errorPaths`

```up
func errorPaths() -> list<str>
```

Queries all paths that returned HTTP 4xx or 5xx responses using upquery.

**Returns:** List of failing request paths.

