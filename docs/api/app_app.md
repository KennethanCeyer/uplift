# Module `app.app`

Source: `src/app/app.up`

High-level ergonomic `UpliftApp` and fluent nested `AppGroup` powered by compile-time `@route.group`, `@controller`, `@get`..`@options`, `@middleware`, `@interceptor`, `@intercept`, and `reflect.invokeId`.

## Classes

### `AppEngine`

```up
class AppEngine
```

Compiled worker-local runtime engine executing routes, middleware, OpenAPI, and static/SPA delivery.

#### Fields

| Field | Declaration |
| --- | --- |
| `registry` | `registry: MvcRegistry` |
| `router` | `router: Router` |
| `specByHandlerId` | `specByHandlerId: Map<int,MvcRouteSpec>` |
| `routeLimiters` | `routeLimiters: Map<int,RateLimiter>` |
| `globalLimiter` | `globalLimiter: RateLimiter` |
| `hasGlobalLimit` | `hasGlobalLimit: bool` |
| `corsOrigin` | `corsOrigin: str` |
| `securityHeaders` | `securityHeaders: bool` |
| `maxBodyBytes` | `maxBodyBytes: int` |
| `openApiPath` | `openApiPath: str` |
| `docsPath` | `docsPath: str` |
| `openApiJson` | `openApiJson: str` |
| `docsHtml` | `docsHtml: str` |
| `staticPrefix` | `staticPrefix: str` |
| `staticDir` | `staticDir: str` |
| `spaDir` | `spaDir: str` |
| `spaFallbackDir` | `spaFallbackDir: str` |
| `appConfig` | `appConfig: Map<str,str>` |

#### `init`

```up
func init(cfgJson: str)
```

Builds a worker-local `AppEngine` from serialized configuration JSON and compile-time `reflect` annotations.

| Parameter | Description |
| --- | --- |
| `cfgJson` | Serialized configuration JSON produced by `encodeAppWorkerConfig`. |

#### `applyBaseHeaders`

```up
func applyBaseHeaders(res: HttpResponse)
```

Applies configured CORS and security headers to `res`.

| Parameter | Description |
| --- | --- |
| `res` | Target `HttpResponse`. |

#### `execute`

```up
func execute(clientFd: int, req: HttpRequest, cancelHandle: int) -> Context
```

Executes one HTTP request through global `@before` hooks, router matching, route `@middleware` stack, `@rateLimit`, route handler, and `@after` hooks.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket fd, or `-1` for zero-socket in-process execution. |
| `req` | Parsed HTTP/1.1 request. |
| `cancelHandle` | Cancellation token handle, or `0`. |

**Returns:** Executed `Context` containing final `HttpResponse` and Keep-Alive decision.

#### `runAfterHooks`

```up
func runAfterHooks(ctx: Context)
```

Runs all global `@after` lifecycle hooks on `ctx`.

| Parameter | Description |
| --- | --- |
| `ctx` | Active request context. |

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

Initializes a scoped route group bound to `app`.

| Parameter | Description |
| --- | --- |
| `app` | Parent `UpliftApp` instance. |
| `prefix` | Normalized path prefix such as `/api/v1`. |
| `groupTag` | Logical tag for OpenAPI grouping. |

#### `tag`

```up
func tag(t: str) -> AppGroup
```

Sets the OpenAPI / telemetry tag for routes registered on this group.

| Parameter | Description |
| --- | --- |
| `t` | Tag name. |

**Returns:** This `AppGroup` for fluent chaining.

#### `useMiddleware`

```up
func useMiddleware(name: str) -> AppGroup
```

Attaches a named `@middleware` middleware to every route in this group and its nested child groups.

| Parameter | Description |
| --- | --- |
| `name` | Middleware name declared with `@middleware("name")`. |

**Returns:** This `AppGroup` for fluent chaining.

#### `use`

```up
func use(name: str) -> AppGroup
```

Concise alias for `useMiddleware(name)` attaching a named `@middleware` to every route in this group.

| Parameter | Description |
| --- | --- |
| `name` | Middleware name declared with `@middleware("name")`. |

**Returns:** This `AppGroup` for fluent chaining.

#### `intercept`

```up
func intercept(name: str) -> AppGroup
```

Attaches a named `@interceptor` / `@intercept.*` interceptor to every route in this group and its nested child groups.

| Parameter | Description |
| --- | --- |
| `name` | Interceptor name declared with `@interceptor("name")` or `@intercept.before/after/error("name")`. |

**Returns:** This `AppGroup` for fluent chaining.

#### `rateLimit`

```up
func rateLimit(rpm: int) -> AppGroup
```

Attaches a per-minute rate limit to every route in this group and its nested child groups.

| Parameter | Description |
| --- | --- |
| `rpm` | Requests per minute. |

**Returns:** This `AppGroup` for fluent chaining.

#### `group`

```up
func group(subPrefix: str) -> AppGroup
```

Creates a nested child `AppGroup` inheriting this group's prefix, tag, middlewares, interceptors, and rate limit.

| Parameter | Description |
| --- | --- |
| `subPrefix` | Child path prefix such as `/users`. |

**Returns:** New nested `AppGroup`.

#### `route`

```up
func route(method: str, subPath: str, handlerKey: str) -> AppGroup
```

Registers a route bound to an annotated handler name (`"funcName"` or `"Controller.method"`).

| Parameter | Description |
| --- | --- |
| `method` | HTTP verb. |
| `subPath` | Sub-path appended to this group's prefix. |
| `handlerKey` | Annotated callable key resolved via `reflect.callableId`. |

**Returns:** This `AppGroup` for fluent chaining.

#### `get`

```up
func get(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `GET` route on this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Sub-path pattern. |
| `handlerKey` | Annotated handler key. |

**Returns:** This `AppGroup`.

#### `post`

```up
func post(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `POST` route on this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Sub-path pattern. |
| `handlerKey` | Annotated handler key. |

**Returns:** This `AppGroup`.

#### `put`

```up
func put(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `PUT` route on this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Sub-path pattern. |
| `handlerKey` | Annotated handler key. |

**Returns:** This `AppGroup`.

#### `patch`

```up
func patch(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `PATCH` route on this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Sub-path pattern. |
| `handlerKey` | Annotated handler key. |

**Returns:** This `AppGroup`.

#### `delete`

```up
func delete(subPath: str, handlerKey: str) -> AppGroup
```

Registers a `DELETE` route on this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Sub-path pattern. |
| `handlerKey` | Annotated handler key. |

**Returns:** This `AppGroup`.

### `UpliftApp`

```up
class UpliftApp
```

High-level uplift web application combining `@routeGroup` / `@get` decorators, fluent `AppGroup`, OpenAPI 3.1.0, SPA static serving, and multi-worker `SO_REUSEPORT` `asyncio`.

#### Fields

| Field | Declaration |
| --- | --- |
| `workerCount` | `workerCount: int` |
| `corsOrigin` | `corsOrigin: str` |
| `securityHeaders` | `securityHeaders: bool` |
| `rateLimitMax` | `rateLimitMax: int` |
| `rateLimitWindowMs` | `rateLimitWindowMs: int` |
| `maxBodyBytes` | `maxBodyBytes: int` |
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
| `extraRoutes` | `extraRoutes: List<MvcRouteSpec>` |
| `boundHost` | `boundHost: str` |
| `boundPort` | `boundPort: int` |
| `primaryListenFd` | `primaryListenFd: int` |
| `cancelHandle` | `cancelHandle: int` |
| `reqCountHandle` | `reqCountHandle: int` |

#### `init`

```up
func init()
```

Creates a new `UpliftApp` with sensible defaults (1 worker, 1 MiB body limit).

#### `workers`

```up
func workers(count: int) -> UpliftApp
```

Sets the number of parallel `SO_REUSEPORT` `upflow` worker loops.

| Parameter | Description |
| --- | --- |
| `count` | Worker count (`>= 1`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `set`

```up
func set(key: str, val: str) -> UpliftApp
```

Stores an application-level key-value setting accessible from handlers via `c.config(key, fallback)`.

| Parameter | Description |
| --- | --- |
| `key` | Configuration key. |
| `val` | Configuration value. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `maxBody`

```up
func maxBody(bytes: int) -> UpliftApp
```

Sets the maximum request body size in bytes.

| Parameter | Description |
| --- | --- |
| `bytes` | Maximum accepted payload size. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useCors`

```up
func useCors(origin: str) -> UpliftApp
```

Enables CORS headers and automatic `OPTIONS` preflight responses for `origin`.

| Parameter | Description |
| --- | --- |
| `origin` | Allowed origin such as `*`. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useSecurityHeaders`

```up
func useSecurityHeaders() -> UpliftApp
```

Enables hardened security response headers (`HSTS`, `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`).

**Returns:** This `UpliftApp` for fluent chaining.

#### `useHttp3AltSvc`

```up
func useHttp3AltSvc(port: int, maxAgeSec: int) -> UpliftApp
```

Advertises RFC 7838 HTTP/3 (`h3`) endpoint availability via the `Alt-Svc` header on all HTTP/1.1 and HTTP/2 responses.

| Parameter | Description |
| --- | --- |
| `port` | UDP port serving HTTP/3 / QUIC v1 (e.g. `443`). |
| `maxAgeSec` | Cache duration in seconds (default `86400` when `<= 0`). |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useRateLimit`

```up
func useRateLimit(maxReqs: int, windowMs: int) -> UpliftApp
```

Enables a global fixed-window rate limiter across clients.

| Parameter | Description |
| --- | --- |
| `maxReqs` | Maximum requests allowed per window. |
| `windowMs` | Window duration in milliseconds. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useOpenApi`

```up
func useOpenApi(specPath: str, docsPath: str) -> UpliftApp
```

Mounts live OpenAPI 3.1.0 JSON at `specPath` and an interactive monochrome HTML viewer at `docsPath`.

| Parameter | Description |
| --- | --- |
| `specPath` | Path for OpenAPI JSON (for example `/openapi.json`). |
| `docsPath` | Path for HTML docs viewer (for example `/docs`), or empty string to omit. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `openApiInfo`

```up
func openApiInfo(title: str, version: str, description: str, serverUrl: str) -> UpliftApp
```

Sets fallback OpenAPI info metadata (overridden by `@apiInfo` when declared).

| Parameter | Description |
| --- | --- |
| `title` | API title. |
| `version` | Semantic version. |
| `description` | High-level summary. |
| `serverUrl` | Server base URL. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useStatic`

```up
func useStatic(prefix: str, dir: str) -> UpliftApp
```

Mounts zero-copy `sendfile(2)` static file serving under URL `prefix` from filesystem directory `dir`.

| Parameter | Description |
| --- | --- |
| `prefix` | URL prefix such as `/static`. |
| `dir` | Root directory on disk. |

**Returns:** This `UpliftApp` for fluent chaining.

#### `useStaticSpa`

```up
func useStaticSpa(primaryDir: str, fallbackDir: str) -> UpliftApp
```

Mounts zero-copy SPA static bundle serving with automatic primary-to-fallback failover and ETag `304`.

| Parameter | Description |
| --- | --- |
| `primaryDir` | Primary SPA bundle directory. |
| `fallbackDir` | Optional read-only fallback bundle directory. |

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

Builds the serialized worker configuration JSON string.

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

Decodes an RFC 9114 HTTP/3 request stream (`HEADERS` + `DATA`), runs it through the full `UpliftApp` middleware/router pipeline, and encodes an HTTP/3 response stream.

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

Runs the multi-worker `SO_REUSEPORT` `asyncio` server until cancelled or terminated by SIGINT/SIGTERM.

| Parameter | Description |
| --- | --- |
| `watchSignals` | True to install OS signal watchers. |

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

#### `totalRequests`

```up
func totalRequests() -> int
```

Returns the total number of requests handled across all workers.

**Returns:** Atomic counter value.

#### `close`

```up
func close()
```

Closes native listen socket, cancellation token, and atomic counter resources idempotently (enables `with App() as app { ... }`).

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

### `encodeAppWorkerConfig`

```up
func encodeAppWorkerConfig(corsOrigin: str, securityHeaders: bool, rateLimitMax: int, rateLimitWindowMs: int, maxBodyBytes: int, openApiPath: str, docsPath: str, apiTitle: str, apiVersion: str, apiDesc: str, apiServer: str, staticPrefix: str, staticDir: str, spaDir: str, spaFallbackDir: str, appConfig: Map<str,str>, extraRoutes: List<MvcRouteSpec>) -> str
```

Serialized runtime configuration passed across `upflow` worker threads (100% Sendable `str`).

### `appStaticMime`

```up
func appStaticMime(fullPath: str) -> str
```

Resolves MIME types including web manifest and web fonts for SPA static delivery.

| Parameter | Description |
| --- | --- |
| `fullPath` | Resolved file path on disk. |

**Returns:** MIME media type string.

### `appTryServeSpaFromRoot`

```up
func appTryServeSpaFromRoot(clientFd: int, req: HttpRequest, rootDir: str, securityHeaders: bool) -> bool
```

Attempts to serve an SPA file or `index.html` fallback from `rootDir` with ETag 304 and `sendfile(2)`.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket descriptor. |
| `req` | Parsed HTTP request. |
| `rootDir` | Candidate SPA directory. |
| `securityHeaders` | True to attach hardened security headers. |

**Returns:** True if served (`200` or `304`), false if `rootDir` lacks both target and `index.html`.

### `processAppH2Buffer`

```up
func processAppH2Buffer(tagFd: int, sess: H2Session, rawBuf: str, engine: AppEngine, cancelHandle: int, reqCounter: List<int>) -> str
```

Processes buffered RFC 9113 HTTP/2 frames on `tagFd` through `AppEngine`, replying to SETTINGS/PING/WINDOW_UPDATE and dispatching completed streams.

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

Worker event loop executing an `AppEngine` on a non-blocking `asyncio` (`epoll`) reactor with HTTP/1.1 Keep-Alive and RFC 9113 HTTP/2 (`h2c`).

| Parameter | Description |
| --- | --- |
| `listenFd` | Listening TCP socket descriptor. |
| `cfgJson` | Serialized `UpliftApp` configuration JSON. |
| `cancelHandle` | Shared server cancellation token handle. |
| `reqCountHandle` | Shared atomic handled-request counter handle. |

**Returns:** Total requests handled by this worker.

### `runAppReusePortWorker`

```up
func runAppReusePortWorker(host: str, port: int, cfgJson: str, cancelHandle: int, reqCountHandle: int) -> int
```

Worker wrapper opening its own `SO_REUSEPORT` listener for multi-core scaling.

| Parameter | Description |
| --- | --- |
| `host` | Bind address. |
| `port` | Bound port. |
| `cfgJson` | Serialized `UpliftApp` configuration JSON. |
| `cancelHandle` | Shared cancellation handle. |
| `reqCountHandle` | Shared atomic request counter. |

**Returns:** Requests handled by this worker.

