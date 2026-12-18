# Module `app.app`

Source: `src/app/app.up`

High-level `UpliftApp` and nestable `AppGroup` builder orchestrating `@route.group`, `@get`/`@post`, `@middleware`, `@intercept`, validation schemas, security middleware, Prometheus `/metrics`, OpenAPI 3.1, HTTP/2, HTTP/3, TLS, and graceful shutdown.

## Classes

### `AppGroup`

```up
class AppGroup
```

Fluent, nestable route group for programmatic route registration on `UpliftApp` without magic handler IDs.

#### Fields

| Field | Declaration |
| --- | --- |
| `app` | `app: UpliftApp` |
| `prefix` | `prefix: str` |
| `groupTag` | `groupTag: str` |
| `middlewares` | `middlewares: List<str>` |
| `interceptors` | `interceptors: List<str>` |
| `rateLimitRpm` | `rateLimitRpm: int` |

#### `init`

```up
func init(app: UpliftApp, prefix: str, groupTag: str)
```

Initializes a route group bound to `app` with base `prefix`.

| Parameter | Description |
| --- | --- |
| `app` | Parent `UpliftApp` instance. |
| `prefix` | Normalized route path prefix. |
| `groupTag` | OpenAPI tag assigned to routes in this group. |

#### `tag`

```up
func tag(t: str) -> AppGroup
```

Sets the OpenAPI tag for routes subsequently added to this group.

| Parameter | Description |
| --- | --- |
| `t` | Tag name. |

**Returns:** This `AppGroup` for fluent chaining.

#### `useMiddleware`

```up
func useMiddleware(name: str) -> AppGroup
```

Attaches a named `@middleware` function to every route in this group and nested subgroups.

| Parameter | Description |
| --- | --- |
| `name` | Registered `@middleware("name")` identifier. |

**Returns:** This `AppGroup` for fluent chaining.

#### `use`

```up
func use(name: str) -> AppGroup
```

Shorthand alias for `useMiddleware(name)`.

| Parameter | Description |
| --- | --- |
| `name` | Registered `@middleware("name")` identifier. |

**Returns:** This `AppGroup` for fluent chaining.

#### `intercept`

```up
func intercept(name: str) -> AppGroup
```

Attaches a named `@interceptor` lifecycle pair to every route in this group and nested subgroups.

| Parameter | Description |
| --- | --- |
| `name` | Registered interceptor identifier. |

**Returns:** This `AppGroup` for fluent chaining.

#### `rateLimit`

```up
func rateLimit(rpm: int) -> AppGroup
```

Sets a per-route requests-per-minute rate limit inherited by routes in this group.

| Parameter | Description |
| --- | --- |
| `rpm` | Requests per minute cap. |

**Returns:** This `AppGroup` for fluent chaining.

#### `group`

```up
func group(subPrefix: str) -> AppGroup
```

Creates a nested subgroup inheriting this group's prefix, tag, middlewares, interceptors, and rate limit.

| Parameter | Description |
| --- | --- |
| `subPrefix` | Additional path prefix segment(s). |

**Returns:** New child `AppGroup`.

#### `route`

```up
func route(method: str, subPath: str, handlerKey: str) -> AppGroup
```

Registers a route in this group resolved to compile-time function name `handlerKey`.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`). |
| `subPath` | Path relative to this group's prefix. |
| `handlerKey` | Compile-time function name registered in `reflect`. |

**Returns:** This `AppGroup` for fluent chaining.

#### `validate`

```up
func validate(method: str, subPath: str, schema: RequestSchema) -> AppGroup
```

Attaches a declarative `RequestSchema` to `method subPath` inside this group.

| Parameter | Description |
| --- | --- |
| `method` | HTTP verb. |
| `subPath` | Route path relative to this group's prefix. |
| `schema` | Declarative `RequestSchema`. |

**Returns:** This `AppGroup` for fluent chaining.

#### `get`

```up
func get(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `GET` route inside this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Path relative to group prefix. |
| `handlerKey` | Function name. |

**Returns:** This `AppGroup` for fluent chaining.

#### `post`

```up
func post(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `POST` route inside this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Path relative to group prefix. |
| `handlerKey` | Function name. |

**Returns:** This `AppGroup` for fluent chaining.

#### `put`

```up
func put(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `PUT` route inside this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Path relative to group prefix. |
| `handlerKey` | Function name. |

**Returns:** This `AppGroup` for fluent chaining.

#### `patch`

```up
func patch(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `PATCH` route inside this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Path relative to group prefix. |
| `handlerKey` | Function name. |

**Returns:** This `AppGroup` for fluent chaining.

#### `delete`

```up
func delete(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `DELETE` route inside this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Path relative to group prefix. |
| `handlerKey` | Function name. |

**Returns:** This `AppGroup` for fluent chaining.

### `UpliftApp`

```up
class UpliftApp
```

High-level ergonomic uplift web application orchestrating routes, validation, security middleware, observability, OpenAPI, TLS, HTTP/2, HTTP/3, and graceful shutdown.

#### Fields

| Field | Declaration |
| --- | --- |
| `workerCount` | `workerCount: int` |
| `corsOrigin` | `corsOrigin: str` |
| `securityHeaders` | `securityHeaders: bool` |
| `rateLimitMax` | `rateLimitMax: int` |
| `rateLimitWindowMs` | `rateLimitWindowMs: int` |
| `maxBodyBytes` | `maxBodyBytes: int` |
| `gracefulShutdownMs` | `gracefulShutdownMs: int` |
| `openApiPath` | `openApiPath: str` |
| `docsPath` | `docsPath: str` |
| `apiTitle` | `apiTitle: str` |
| `apiVersion` | `apiVersion: str` |
| `apiDesc` | `apiDesc: str` |
| `apiServer` | `apiServer: str` |
| `staticPrefix` | `staticPrefix: str` |
| `staticDir` | `staticDir: str` |
| `spaDir` | `spaDir: str` |
| `spaFallbackDir` | `spaFallbackDir: str` |
| `appConfig` | `appConfig: Map<str,str>` |
| `routeSchemasMap` | `routeSchemasMap: Map<str,str>` |
| `extraRoutes` | `extraRoutes: List<MvcRouteSpec>` |
| `boundHost` | `boundHost: str` |
| `boundPort` | `boundPort: int` |
| `primaryListenFd` | `primaryListenFd: int` |
| `cancelHandle` | `cancelHandle: int` |
| `reqCountHandle` | `reqCountHandle: int` |
| `activeConnHandle` | `activeConnHandle: int` |
| `drainingHandle` | `drainingHandle: int` |

#### `init`

```up
func init()
```

Creates a new `UpliftApp` with sensible production defaults (CPU-scaled workers, 1 MiB max body, 5s graceful drain).

#### `workers`

```up
func workers(count: int) -> UpliftApp
```

Sets the number of parallel worker threads (`SO_REUSEPORT` on Linux/macOS, single reactor on Windows).

| Parameter | Description |
| --- | --- |
| `count` | Positive worker thread count. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `set`

```up
func set(key: str, val: str) -> UpliftApp
```

Stores an arbitrary key-value setting accessible inside handlers via `ctx.config(key, fallback)`.

| Parameter | Description |
| --- | --- |
| `key` | Setting name. |
| `val` | Setting value. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `maxBody`

```up
func maxBody(bytes: int) -> UpliftApp
```

Sets the maximum accepted HTTP request payload size in bytes (`413 Payload Too Large` when exceeded).

| Parameter | Description |
| --- | --- |
| `bytes` | Payload cap in bytes. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useTls`

```up
func useTls(certFile: str, keyFile: str) -> UpliftApp
```

Configures native TLS 1.2/1.3 HTTPS termination with `certFile` and `keyFile`.

| Parameter | Description |
| --- | --- |
| `certFile` | Path to PEM certificate chain. |
| `keyFile` | Path to PEM private key. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useTlsConfig`

```up
func useTlsConfig(cfg: TlsConfig) -> UpliftApp
```

Configures native TLS with full `TlsConfig` (mTLS CA, min version, ALPN).

| Parameter | Description |
| --- | --- |
| `cfg` | Configured `TlsConfig`. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useCors`

```up
func useCors(origin: str) -> UpliftApp
```

Enables single-origin CORS headers and automatic `OPTIONS` preflight handling.

| Parameter | Description |
| --- | --- |
| `origin` | Allowed origin string (e.g. `*` or `https://app.example.com`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useCorsConfig`

```up
func useCorsConfig(cfg: CorsConfig) -> UpliftApp
```

Enables full RFC-compliant CORS using an explicit `CorsConfig`.

| Parameter | Description |
| --- | --- |
| `cfg` | Configured `CorsConfig`. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useSecurityHeaders`

```up
func useSecurityHeaders() -> UpliftApp
```

Enables hardened default security headers (HSTS, nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy).

**Returns:** This `UpliftApp` for fluent chaining.

#### `useSecurityHeadersConfig`

```up
func useSecurityHeadersConfig(cfg: SecurityHeadersConfig) -> UpliftApp
```

Enables customized security headers via `SecurityHeadersConfig` (including CSP and COOP/CORP).

| Parameter | Description |
| --- | --- |
| `cfg` | Configured `SecurityHeadersConfig`. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useCompression`

```up
func useCompression(minBytes: int) -> UpliftApp
```

Enables automatic `gzip`/`deflate` response compression for compressible responses >= `minBytes`.

| Parameter | Description |
| --- | --- |
| `minBytes` | Minimum payload threshold in bytes (`<= 0` defaults to `256`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useEtagCache`

```up
func useEtagCache(weak: bool) -> UpliftApp
```

Enables automatic `ETag` generation and `If-None-Match` -> `304 Not Modified` conditional caching on `GET`/`HEAD` routes.

| Parameter | Description |
| --- | --- |
| `weak` | True to generate weak `W/"..."` ETags, false for strong `"..."` ETags. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useTrustProxy`

```up
func useTrustProxy(enabled: bool) -> UpliftApp
```

Enables trusting reverse-proxy forwarding headers (`X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host`).

| Parameter | Description |
| --- | --- |
| `enabled` | True when deployed behind a trusted proxy. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useHttpsRedirect`

```up
func useHttpsRedirect(httpsPort: int) -> UpliftApp
```

Enables automatic `308 Permanent Redirect` from plaintext HTTP to HTTPS on `httpsPort`.

| Parameter | Description |
| --- | --- |
| `httpsPort` | Target HTTPS port (`443` omits explicit port suffix). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useCsrf`

```up
func useCsrf(cookieName: str, headerName: str) -> UpliftApp
```

Enables double-submit cookie CSRF protection on state-changing HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`).

| Parameter | Description |
| --- | --- |
| `cookieName` | CSRF cookie name (defaults to `uplift_csrf`). |
| `headerName` | CSRF request header name (defaults to `x-csrf-token`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useRequestId`

```up
func useRequestId() -> UpliftApp
```

Enables automatic `X-Request-Id` generation and propagation on every request/response.

**Returns:** This `UpliftApp` for fluent chaining.

#### `useAccessLog`

```up
func useAccessLog() -> UpliftApp
```

Enables plain single-line HTTP access logging to stdout.

**Returns:** This `UpliftApp` for fluent chaining.

#### `useJsonAccessLog`

```up
func useJsonAccessLog() -> UpliftApp
```

Enables structured JSON access logging (compatible with Datadog, Loki, and Cloud Logging).

**Returns:** This `UpliftApp` for fluent chaining.

#### `useDevLogger`

```up
func useDevLogger(color: bool) -> UpliftApp
```

Enables developer access logging with optional ANSI colors and automatic `X-Request-Id`.

| Parameter | Description |
| --- | --- |
| `color` | True for ANSI colored terminal output. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useProblemDetails`

```up
func useProblemDetails() -> UpliftApp
```

Enables RFC 7807 `application/problem+json` error responses for framework-generated 4xx/5xx responses.

**Returns:** This `UpliftApp` for fluent chaining.

#### `useDevMode`

```up
func useDevMode() -> UpliftApp
```

Enables developer mode (colored access logs + `X-Request-Id` + RFC 7807 `application/problem+json` errors).

**Returns:** This `UpliftApp` for fluent chaining.

#### `useRequestTimeout`

```up
func useRequestTimeout(timeoutMs: int) -> UpliftApp
```

Configures the Slowloris HTTP header/body completion timeout (`408 Request Timeout`).

| Parameter | Description |
| --- | --- |
| `timeoutMs` | Maximum duration in milliseconds to finish sending headers/body. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useKeepAliveTimeout`

```up
func useKeepAliveTimeout(timeoutMs: int) -> UpliftApp
```

Configures the idle HTTP/1.1 Keep-Alive connection timeout.

| Parameter | Description |
| --- | --- |
| `timeoutMs` | Maximum idle duration in milliseconds before closing the socket. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useGracefulShutdown`

```up
func useGracefulShutdown(graceMs: int) -> UpliftApp
```

Configures the graceful drain deadline in milliseconds used when `SIGTERM`/`SIGINT` arrives.

| Parameter | Description |
| --- | --- |
| `graceMs` | Maximum drain wait time in milliseconds. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useHealthChecks`

```up
func useHealthChecks(livePath: str, readyPath: str) -> UpliftApp
```

Mounts Kubernetes-style liveness and readiness probe endpoints.

| Parameter | Description |
| --- | --- |
| `livePath` | Liveness endpoint path (e.g. `/healthz`). |
| `readyPath` | Readiness endpoint path (e.g. `/readyz`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useMetrics`

```up
func useMetrics(path: str) -> UpliftApp
```

Mounts a Prometheus text-format metrics endpoint (defaults to `/metrics` when empty).

| Parameter | Description |
| --- | --- |
| `path` | Scrape endpoint path (e.g. `/metrics`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useHttp3AltSvc`

```up
func useHttp3AltSvc(port: int, maxAgeSec: int) -> UpliftApp
```

Advertises RFC 7838 `Alt-Svc` for HTTP/3 (`h3`) on UDP `port`.

| Parameter | Description |
| --- | --- |
| `port` | UDP port serving HTTP/3. |
| `maxAgeSec` | Cache duration in seconds. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useRateLimit`

```up
func useRateLimit(maxReqs: int, windowMs: int) -> UpliftApp
```

Enables global fixed-window rate limiting (`429 Too Many Requests` + `Retry-After`).

| Parameter | Description |
| --- | --- |
| `maxReqs` | Maximum requests per window. |
| `windowMs` | Window duration in milliseconds. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useTokenBucketRateLimit`

```up
func useTokenBucketRateLimit(capacity: int, refillPerSec: int) -> UpliftApp
```

Enables global token-bucket rate limiting with smooth burst absorption and `Retry-After` headers.

| Parameter | Description |
| --- | --- |
| `capacity` | Maximum burst capacity in tokens. |
| `refillPerSec` | Sustained refill rate per second. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useSlidingWindowRateLimit`

```up
func useSlidingWindowRateLimit(maxReqs: int, windowMs: int) -> UpliftApp
```

Enables global sliding-window counter rate limiting with `Retry-After` headers.

| Parameter | Description |
| --- | --- |
| `maxReqs` | Maximum weighted requests per window. |
| `windowMs` | Window duration in milliseconds. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `validateRoute`

```up
func validateRoute(method: str, routePath: str, schema: RequestSchema) -> UpliftApp
```

Attaches a declarative `RequestSchema` to `method routePath` for automatic RFC 7807 `422` validation and OpenAPI 3.1 schema export.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb (`GET`, `POST`, etc.). |
| `routePath` | Route pattern (e.g. `/api/users/:id`). |
| `schema` | Configured `RequestSchema`. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useOpenApi`

```up
func useOpenApi(specPath: str, docsPath: str) -> UpliftApp
```

Enables built-in OpenAPI 3.1.0 specification and interactive docs HTML endpoints.

| Parameter | Description |
| --- | --- |
| `specPath` | URL path serving the JSON spec (e.g. `/openapi.json`). |
| `docsPath` | URL path serving the interactive docs HTML (e.g. `/docs`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `openApiInfo`

```up
func openApiInfo(title: str, version: str, description: str, serverUrl: str) -> UpliftApp
```

Sets fallback OpenAPI 3.1.0 info metadata.

| Parameter | Description |
| --- | --- |
| `title` | API title. |
| `version` | Semantic version string. |
| `description` | API description. |
| `serverUrl` | Base server URL. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useStatic`

```up
func useStatic(prefix: str, dir: str) -> UpliftApp
```

Mounts a static directory on URL `prefix` with Range (`206`/`416`), ETag (`304`), and `sendfile(2)` support.

| Parameter | Description |
| --- | --- |
| `prefix` | URL mount prefix (e.g. `/static`). |
| `dir` | Local filesystem directory path. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useStaticSpa`

```up
func useStaticSpa(primaryDir: str, fallbackDir: str) -> UpliftApp
```

Mounts a Single-Page Application directory with optional self-healing fallback directory.

| Parameter | Description |
| --- | --- |
| `primaryDir` | Primary SPA build directory. |
| `fallbackDir` | Fallback SPA directory, or empty string. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `group`

```up
func group(prefix: str) -> AppGroup
```

Creates a fluent `AppGroup` rooted at `prefix` for programmatic route registration and nesting.

| Parameter | Description |
| --- | --- |
| `prefix` | Path prefix such as `/api/v1`. |

**Returns:** New `AppGroup`.

#### `buildConfigJson`

```up
func buildConfigJson() -> str
```

Builds the serialized worker configuration JSON string including any registered route validation schemas.

**Returns:** Serialized config JSON string.

#### `handle`

```up
func handle(req: HttpRequest) -> HttpResponse
```

Executes a single `HttpRequest` in-process without opening any TCP socket (ideal for fast unit tests).

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP/1.1 request. |

**Returns:** Resulting `HttpResponse`.

#### `handleHttp3Stream`

```up
func handleHttp3Stream(streamBytes: str) -> str
```

Decodes an RFC 9114 HTTP/3 request stream (`HEADERS` + `DATA`), runs it through the full `UpliftApp` pipeline, and encodes an HTTP/3 response stream.

| Parameter | Description |
| --- | --- |
| `streamBytes` | Wire-encoded RFC 9114 HTTP/3 request stream bytes. |

**Returns:** Wire-encoded RFC 9114 HTTP/3 response stream bytes.

#### `bind`

```up
func bind(host: str, port: int) -> int
```

Binds the TCP listen socket on `host:port` (pass `0` for an OS-assigned ephemeral port).

| Parameter | Description |
| --- | --- |
| `host` | IPv4 bind address. |
| `port` | Port number, or `0`. |

**Returns:** Bound port number, or `-1` on bind failure.

#### `serveBlocking`

```up
func serveBlocking(watchSignals: bool) -> int
```

Runs the multi-worker `SO_REUSEPORT` `asyncio` server until cancelled or gracefully drained on SIGINT/SIGTERM.

| Parameter | Description |
| --- | --- |
| `watchSignals` | True to install OS signal watchers triggering graceful in-flight draining. |

**Returns:** Cumulative requests handled across all workers.

#### `listen`

```up
func listen(host: str, port: int) -> int
```

Convenience method that binds `host:port`, runs until SIGINT/SIGTERM, and closes resources cleanly via `out`.

| Parameter | Description |
| --- | --- |
| `host` | IPv4 bind address. |
| `port` | Listen port. |

**Returns:** Total requests handled, or `-1` on bind failure.

#### `stop`

```up
func stop(reason: str)
```

Triggers cooperative shutdown of all running workers.

| Parameter | Description |
| --- | --- |
| `reason` | Shutdown reason string. |

#### `stopGraceful`

```up
func stopGraceful(graceMs: int, reason: str) -> bool
```

Initiates graceful shutdown: stops accepting new connections immediately, waits up to `graceMs` for in-flight requests to drain, then cancels workers.

| Parameter | Description |
| --- | --- |
| `graceMs` | Maximum drain wait duration in milliseconds. |
| `reason` | Shutdown reason string. |

**Returns:** True if all in-flight connections drained cleanly before `graceMs`, false if forced after deadline.

#### `totalRequests`

```up
func totalRequests() -> int
```

Returns the total number of requests handled across all workers.

**Returns:** Atomic counter value.

#### `activeConnections`

```up
func activeConnections() -> int
```

Returns the number of currently open client connections across all workers.

**Returns:** Atomic active connection count.

#### `close`

```up
func close()
```

Closes native listen socket, cancellation token, and atomic counter resources idempotently.

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring app handles are reclaimed cleanly.

#### `release`

```up
func release()
```

Alias for `close()` kept for backward compatibility.

## Functions

### `formatLatencyMs`

```up
func formatLatencyMs(latencyUs: int) -> str
```

Formats a microsecond duration into a compact millisecond string with two decimal places (e.g. `1.25ms`).

| Parameter | Description |
| --- | --- |
| `latencyUs` | Elapsed duration in microseconds. |

**Returns:** Formatted millisecond string.

### `formatAccessLogLine`

```up
func formatAccessLogLine(method: str, path: str, statusCode: int, latencyUs: int, clientIp: str, requestId: str, colorize: bool) -> str
```

Formats a structured HTTP request log line with method, path, status, millisecond latency, client IP, and `X-Request-Id`.

| Parameter | Description |
| --- | --- |
| `method` | HTTP request verb. |
| `path` | Request path. |
| `statusCode` | HTTP response status code. |
| `latencyUs` | Total handling latency in microseconds. |
| `clientIp` | Originating client IP address. |
| `requestId` | Request correlation identifier (`X-Request-Id`), or empty string. |
| `colorize` | True to emit ANSI color escapes for development mode. |

**Returns:** Formatted single-line access log entry.

### `processAppH2Buffer`

```up
func processAppH2Buffer(tagFd: int, sess: H2Session, rawBuf: str, engine: AppEngine, cancelHandle: int, reqCounter: List<int>) -> str
```

Processes buffered RFC 9113 HTTP/2 frames on plaintext `tagFd` through `AppEngine`.

| Parameter | Description |
| --- | --- |
| `tagFd` | Connected HTTP/2 client socket descriptor. |
| `sess` | Per-connection H2Session state. |
| `rawBuf` | Buffered raw bytes to parse. |
| `engine` | Worker-local AppEngine instance. |
| `cancelHandle` | Server cooperative cancellation handle. |
| `reqCounter` | Single-element counter box incremented per completed HTTP/2 stream. |

**Returns:** Remaining unconsumed bytes (or `"__CLOSE__"` to terminate the connection).

### `runAppWorkerLoop`

```up
func runAppWorkerLoop(listenFd: int, cfgJson: str, cancelHandle: int, reqCountHandle: int) -> int
```

Worker event loop executing an `AppEngine` on a non-blocking `IoPoller` reactor.

| Parameter | Description |
| --- | --- |
| `listenFd` | Listening TCP socket descriptor. |
| `cfgJson` | Serialized `UpliftApp` configuration JSON. |
| `cancelHandle` | Shared server cancellation token handle. |
| `reqCountHandle` | Shared atomic handled-request counter handle. |

**Returns:** Total requests handled by this worker.

