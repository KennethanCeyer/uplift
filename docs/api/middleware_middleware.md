# Module `middleware.middleware`

Source: `src/middleware/middleware.up`

Composable HTTP middleware pipeline providing request IDs, RFC-compliant CORS, customizable security headers, CSRF protection, gzip/deflate compression, rate limiting, body size limits, cooperative cancellation checks, and upquery request telemetry.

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

#### `retryAfterSeconds`

```up
func retryAfterSeconds() -> int
```

Returns the RFC 9110 `Retry-After` delay in whole seconds (`>= 1`) until the active window resets.

**Returns:** Seconds until next quota replenishment.

### `TokenBucketRateLimiter`

```up
class TokenBucketRateLimiter
```

Token-bucket per-client rate limiter allowing smooth burst absorption with continuous millisecond-precision token refill.

#### Fields

| Field | Declaration |
| --- | --- |
| `capacity` | `capacity: int` |
| `refillPerSec` | `refillPerSec: int` |
| `tokensMilli` | `tokensMilli: Map<str,int>` |
| `lastRefillMs` | `lastRefillMs: Map<str,int>` |

#### `init`

```up
func init(capacity: int, refillPerSec: int)
```

Initializes a token-bucket rate limiter.

| Parameter | Description |
| --- | --- |
| `capacity` | Maximum burst capacity in tokens. |
| `refillPerSec` | Sustained token refill rate per second (`>= 1`). |

#### `refill`

```up
func refill(clientKey: str) -> int
```

Refills `clientKey`'s bucket according to elapsed milliseconds and returns current milli-tokens.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier. |

**Returns:** Updated milli-token count (`1000` == 1 full token).

#### `allow`

```up
func allow(clientKey: str) -> bool
```

Attempts to consume 1 token for `clientKey`.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier (IP address, API key, user ID). |

**Returns:** True if a token was consumed, false if the bucket is empty.

#### `remaining`

```up
func remaining(clientKey: str) -> int
```

Returns the whole-token quota currently available for `clientKey`.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier. |

**Returns:** Available integer tokens (`>= 0`).

#### `retryAfterSeconds`

```up
func retryAfterSeconds(clientKey: str) -> int
```

Returns whole seconds (`>= 1`) until at least 1 token will be available for `clientKey`.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier. |

**Returns:** Recommended `Retry-After` seconds.

### `SlidingWindowRateLimiter`

```up
class SlidingWindowRateLimiter
```

Sliding-window counter rate limiter weighting the prior window and current window to eliminate fixed-window boundary bursts.

#### Fields

| Field | Declaration |
| --- | --- |
| `maxRequests` | `maxRequests: int` |
| `windowMs` | `windowMs: int` |
| `curWindowStartMs` | `curWindowStartMs: int` |
| `prevCounts` | `prevCounts: Map<str,int>` |
| `curCounts` | `curCounts: Map<str,int>` |

#### `init`

```up
func init(maxRequests: int, windowMs: int)
```

Initializes a sliding-window counter rate limiter.

| Parameter | Description |
| --- | --- |
| `maxRequests` | Maximum weighted requests permitted per `windowMs`. |
| `windowMs` | Window duration in milliseconds. |

#### `rollWindow`

```up
func rollWindow()
```

Advances the sliding window boundary if `now` crossed one or more windows.

#### `weightedCountMilli`

```up
func weightedCountMilli(clientKey: str) -> int
```

Computes the weighted sliding-window request count for `clientKey` (scaled by 1000 for integer precision).

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier. |

**Returns:** Weighted request count * 1000.

#### `allow`

```up
func allow(clientKey: str) -> bool
```

Checks and consumes one quota unit for `clientKey` using sliding-window weighting.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier. |

**Returns:** True if allowed, false if rate-limited.

#### `remaining`

```up
func remaining(clientKey: str) -> int
```

Returns the estimated remaining quota for `clientKey`.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client identifier. |

**Returns:** Remaining integer requests (`>= 0`).

#### `retryAfterSeconds`

```up
func retryAfterSeconds() -> int
```

Returns recommended `Retry-After` seconds (`>= 1`) until the active sliding window advances.

**Returns:** Delay in seconds.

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

Composable HTTP middleware pipeline enforcing security, CORS, CSRF, compression, rate limits, cancellation, and structured telemetry.

#### Fields

| Field | Declaration |
| --- | --- |
| `enableCors` | `enableCors: bool` |
| `corsOrigin` | `corsOrigin: str` |
| `corsConfig` | `corsConfig: CorsConfig` |
| `enableSecurityHeaders` | `enableSecurityHeaders: bool` |
| `secConfig` | `secConfig: SecurityHeadersConfig` |
| `enableRequestId` | `enableRequestId: bool` |
| `enableCsrf` | `enableCsrf: bool` |
| `csrfCookieName` | `csrfCookieName: str` |
| `csrfHeaderName` | `csrfHeaderName: str` |
| `enableCompression` | `enableCompression: bool` |
| `compressMinBytes` | `compressMinBytes: int` |
| `trustProxy` | `trustProxy: bool` |
| `maxBodyBytes` | `maxBodyBytes: int` |
| `enableRateLimit` | `enableRateLimit: bool` |
| `rateLimitMode` | `rateLimitMode: int` |
| `limiter` | `limiter: RateLimiter` |
| `tokenLimiter` | `tokenLimiter: TokenBucketRateLimiter` |
| `slidingLimiter` | `slidingLimiter: SlidingWindowRateLimiter` |
| `enableEtag` | `enableEtag: bool` |
| `etagWeak` | `etagWeak: bool` |
| `excludedPaths` | `excludedPaths: List<str>` |
| `extraHeaderKeys` | `extraHeaderKeys: List<str>` |
| `extraHeaderVals` | `extraHeaderVals: List<str>` |
| `reqCounter` | `reqCounter: int` |
| `records` | `records: List<RequestRecord>` |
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

#### `withCorsConfig`

```up
func withCorsConfig(cfg: CorsConfig) -> MiddlewarePipeline
```

Enables full RFC-compliant CORS using an explicit `CorsConfig` allowlist, credentials, exposed headers, and preflight cache.

| Parameter | Description |
| --- | --- |
| `cfg` | Configured `CorsConfig` instance. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withSecurityHeadersConfig`

```up
func withSecurityHeadersConfig(cfg: SecurityHeadersConfig) -> MiddlewarePipeline
```

Configures customizable security response headers (HSTS, CSP, X-Frame-Options, COOP/CORP, Referrer-Policy).

| Parameter | Description |
| --- | --- |
| `cfg` | Configured `SecurityHeadersConfig` instance. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withCsrf`

```up
func withCsrf(cookieName: str, headerName: str) -> MiddlewarePipeline
```

Enables double-submit cookie CSRF protection for state-changing HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`).

| Parameter | Description |
| --- | --- |
| `cookieName` | CSRF cookie name (defaults to `uplift_csrf`). |
| `headerName` | CSRF request header name (defaults to `x-csrf-token`). |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withCompression`

```up
func withCompression(minBytes: int) -> MiddlewarePipeline
```

Enables automatic `gzip` / `deflate` response compression for compressible responses >= `minBytes`.

| Parameter | Description |
| --- | --- |
| `minBytes` | Minimum response body byte length threshold. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withTrustProxy`

```up
func withTrustProxy(enabled: bool) -> MiddlewarePipeline
```

Enables trusting reverse-proxy headers (`X-Forwarded-For`, `X-Real-IP`) when resolving client keys for rate limiting.

| Parameter | Description |
| --- | --- |
| `enabled` | True when deployed behind a trusted proxy. |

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

#### `withTokenBucketRateLimit`

```up
func withTokenBucketRateLimit(capacity: int, refillPerSec: int) -> MiddlewarePipeline
```

Enables token-bucket rate limiting with burst absorption and continuous token refill.

| Parameter | Description |
| --- | --- |
| `capacity` | Maximum burst capacity in tokens. |
| `refillPerSec` | Sustained token refill rate per second. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withSlidingWindowRateLimit`

```up
func withSlidingWindowRateLimit(maxRequests: int, windowMs: int) -> MiddlewarePipeline
```

Enables sliding-window counter rate limiting to eliminate fixed-window boundary bursts.

| Parameter | Description |
| --- | --- |
| `maxRequests` | Maximum weighted requests per window. |
| `windowMs` | Window duration in milliseconds. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withEtag`

```up
func withEtag(weak: bool) -> MiddlewarePipeline
```

Enables automatic `ETag` generation and `If-None-Match` -> `304 Not Modified` conditional caching on `GET`/`HEAD` responses.

| Parameter | Description |
| --- | --- |
| `weak` | True to generate weak `W/"..."` ETags, false for strong `"..."` ETags. |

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

#### `withExcludedPaths`

```up
func withExcludedPaths(paths: List<str>) -> MiddlewarePipeline
```

Configures exact request paths exempted from CSRF and rate-limiting checks (e.g. `["/health", "/ready"]`).

| Parameter | Description |
| --- | --- |
| `paths` | List of exempted request paths. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `withResponseHeader`

```up
func withResponseHeader(key: str, val: str) -> MiddlewarePipeline
```

Registers a static response header appended to every response processed by this pipeline.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `val` | Header field value. |

**Returns:** This MiddlewarePipeline for fluent configuration.

#### `isPathExcluded`

```up
func isPathExcluded(reqPath: str) -> bool
```

Checks whether `reqPath` matches one of the configured excluded bypass paths.

| Parameter | Description |
| --- | --- |
| `reqPath` | Normalized request path. |

**Returns:** True if `reqPath` is exempted from CSRF and rate-limiting enforcement.

#### `resetTelemetry`

```up
func resetTelemetry()
```

Clears all recorded request telemetry entries.

#### `runBefore`

```up
func runBefore(ctx: MiddlewareContext) -> bool
```

Executes all pre-handler middleware checks (request ID, security headers, CORS preflight, CSRF, cancellation, body limit, rate limit).

| Parameter | Description |
| --- | --- |
| `ctx` | Active MiddlewareContext for the request. |

**Returns:** True if processing should continue to the route handler, false if aborted.

#### `runAfter`

```up
func runAfter(ctx: MiddlewareContext, bytesSent: int) -> RequestRecord
```

Applies optional ETag/304 conditional caching, response compression, and records structured request completion telemetry and latency in microseconds.

| Parameter | Description |
| --- | --- |
| `ctx` | Completed MiddlewareContext. |
| `bytesSent` | Total response payload bytes written. |

**Returns:** Recorded RequestRecord entry.

#### `slowestRequests`

```up
func slowestRequests(minLatencyUs: int, limit: int) -> List<RequestRecord>
```

Queries the slowest recorded requests using upquery via the `List<RequestRecord>` receiver extension.

| Parameter | Description |
| --- | --- |
| `minLatencyUs` | Minimum latency threshold in microseconds. |
| `limit` | Maximum records to return. |

**Returns:** Slowest RequestRecord entries ordered by descending latency.

#### `errorPaths`

```up
func errorPaths() -> List<str>
```

Queries all paths that returned HTTP 4xx or 5xx responses using upquery.

**Returns:** List of failing request paths.

