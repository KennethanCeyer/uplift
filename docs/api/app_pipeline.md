# Module `app.pipeline`

Source: `src/app/pipeline.up`

Compiled worker-local HTTP application pipeline (`AppEngine`) executing middleware, security guards, schema validation, routing, interceptors, ETag/compression, static/SPA serving, Prometheus `/metrics`, and structured access logs.

## Classes

### `AppEngine`

```up
class AppEngine
```

Compiled worker-local runtime engine executing routes, schema validation, middleware, CORS, security headers, CSRF, ETag, compression, rate limits, health checks, Prometheus `/metrics`, OpenAPI, and static/SPA delivery.

#### Fields

| Field | Declaration |
| --- | --- |
| `registry` | `registry: MvcRegistry` |
| `router` | `router: Router` |
| `specByHandlerId` | `specByHandlerId: Map<int,MvcRouteSpec>` |
| `routeLimiters` | `routeLimiters: Map<int,RateLimiter>` |
| `routeSchemas` | `routeSchemas: Map<str,RequestSchema>` |
| `globalLimiter` | `globalLimiter: RateLimiter` |
| `tokenLimiter` | `tokenLimiter: TokenBucketRateLimiter` |
| `slidingLimiter` | `slidingLimiter: SlidingWindowRateLimiter` |
| `rateLimitMode` | `rateLimitMode: int` |
| `hasGlobalLimit` | `hasGlobalLimit: bool` |
| `corsOrigin` | `corsOrigin: str` |
| `corsConfig` | `corsConfig: CorsConfig` |
| `securityHeaders` | `securityHeaders: bool` |
| `secConfig` | `secConfig: SecurityHeadersConfig` |
| `tlsConfig` | `tlsConfig: TlsConfig` |
| `compressMinBytes` | `compressMinBytes: int` |
| `enableEtag` | `enableEtag: bool` |
| `etagWeak` | `etagWeak: bool` |
| `trustProxy` | `trustProxy: bool` |
| `httpsRedirectPort` | `httpsRedirectPort: int` |
| `enableCsrf` | `enableCsrf: bool` |
| `csrfCookieName` | `csrfCookieName: str` |
| `csrfHeaderName` | `csrfHeaderName: str` |
| `enableRequestId` | `enableRequestId: bool` |
| `enableAccessLog` | `enableAccessLog: bool` |
| `devColorLog` | `devColorLog: bool` |
| `jsonAccessLog` | `jsonAccessLog: bool` |
| `useProblemJson` | `useProblemJson: bool` |
| `requestTimeoutMs` | `requestTimeoutMs: int` |
| `keepAliveTimeoutMs` | `keepAliveTimeoutMs: int` |
| `healthLivePath` | `healthLivePath: str` |
| `healthReadyPath` | `healthReadyPath: str` |
| `metricsPath` | `metricsPath: str` |
| `metrics` | `metrics: PrometheusMetrics` |
| `reqSeq` | `reqSeq: int` |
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

#### `loadCoreConfig`

```up
func loadCoreConfig(j: Json)
```

Loads top-level scalar configuration fields and `appConfig` map entries from `j`.

| Parameter | Description |
| --- | --- |
| `j` | Parsed worker configuration JSON object. |

#### `loadAppConfigFlags`

```up
func loadAppConfigFlags()
```

Hydrates optional middleware, observability, rate-limit, ETag, and route-schema flags from `this.appConfig`.

#### `loadExtraRoutes`

```up
func loadExtraRoutes(j: Json)
```

Appends programmatically registered routes from `extraRoutes` JSON array into `this.registry`.

| Parameter | Description |
| --- | --- |
| `j` | Parsed worker configuration JSON object. |

#### `buildOpenApiAssets`

```up
func buildOpenApiAssets(j: Json)
```

Pre-generates OpenAPI 3.1.0 JSON (including registered `RequestSchema` definitions) and Swagger HTML docs when enabled.

| Parameter | Description |
| --- | --- |
| `j` | Parsed worker configuration JSON object. |

#### `applyBaseHeaders`

```up
func applyBaseHeaders(res: HttpResponse)
```

Applies configured security headers and `Alt-Svc` to `res`.

| Parameter | Description |
| --- | --- |
| `res` | Target `HttpResponse`. |

#### `runAfterHooks`

```up
func runAfterHooks(ctx: Context)
```

Runs all global `@after` lifecycle hooks on `ctx`.

| Parameter | Description |
| --- | --- |
| `ctx` | Active request context. |

#### `finalizeContext`

```up
func finalizeContext(ctx: Context, startUs: int)
```

Finalizes a request: runs `@after` hooks, ETag/304 conditional cache, gzip/deflate compression, Prometheus metrics, and access logs.

| Parameter | Description |
| --- | --- |
| `ctx` | Active request context. |
| `startUs` | Monotonic microsecond start timestamp. |

#### `checkGlobalRateLimit`

```up
func checkGlobalRateLimit(ctx: Context) -> bool
```

Enforces global rate limiting (fixed-window, token-bucket, or sliding-window) with `X-RateLimit-*` and `Retry-After` headers.

| Parameter | Description |
| --- | --- |
| `ctx` | Active request context. |

**Returns:** True if allowed to proceed, false if aborted with `429 Too Many Requests`.

#### `handlePreRoute`

```up
func handlePreRoute(ctx: Context) -> bool
```

Executes pre-route guards (Request-ID, health probes, Prometheus `/metrics`, HTTPS redirect, CORS, CSRF, `@before`, global rate limit, OpenAPI).

| Parameter | Description |
| --- | --- |
| `ctx` | Active request context. |

**Returns:** True if request was already handled/aborted and execution should return immediately.

#### `executeMatchedSpec`

```up
func executeMatchedSpec(ctx: Context, spec: MvcRouteSpec)
```

Executes a matched route spec: route middlewares, per-route rate limit, declarative `RequestSchema` validation, `@intercept` hooks, and handler invocation.

| Parameter | Description |
| --- | --- |
| `ctx` | Active request context. |
| `spec` | Matched `MvcRouteSpec`. |

#### `tryServeStaticOrSpa`

```up
func tryServeStaticOrSpa(clientFd: int, ctx: Context) -> bool
```

Attempts static prefix and SPA file fallback delivery for unmatched `GET`/`HEAD` requests.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket fd, or `-1` for TLS/in-process execution. |
| `ctx` | Active request context. |

**Returns:** True if a static or SPA response was served.

#### `execute`

```up
func execute(clientFd: int, req: HttpRequest, cancelHandle: int) -> Context
```

Executes one HTTP request through pre-route guards, router dispatch, static/SPA fallback, compression/ETag, metrics, and access logs.

| Parameter | Description |
| --- | --- |
| `clientFd` | Connected client socket fd, or `-1` for zero-socket / TLS execution. |
| `req` | Parsed HTTP/1.1 request. |
| `cancelHandle` | Cancellation token handle, or `0`. |

**Returns:** Executed `Context` containing final `HttpResponse` and Keep-Alive decision.

## Functions

### `encodeAppWorkerConfig`

```up
func encodeAppWorkerConfig(corsOrigin: str, securityHeaders: bool, rateLimitMax: int, rateLimitWindowMs: int, maxBodyBytes: int, openApiPath: str, docsPath: str, apiTitle: str, apiVersion: str, apiDesc: str, apiServer: str, staticPrefix: str, staticDir: str, spaDir: str, spaFallbackDir: str, appConfig: Map<str,str>, extraRoutes: List<MvcRouteSpec>) -> str
```

Serializes `UpliftApp` runtime configuration to Sendable JSON passed across `upflow` worker threads.

| Parameter | Description |
| --- | --- |
| `corsOrigin` | Legacy single-origin CORS string. |
| `securityHeaders` | True when default security headers are enabled. |
| `rateLimitMax` | Global rate-limit request quota (`0` disables). |
| `rateLimitWindowMs` | Global rate-limit window in milliseconds. |
| `maxBodyBytes` | Maximum HTTP request body size in bytes. |
| `openApiPath` | OpenAPI 3.1 JSON spec path. |
| `docsPath` | Interactive Swagger/OpenAPI docs HTML path. |
| `apiTitle` | OpenAPI title. |
| `apiVersion` | OpenAPI version. |
| `apiDesc` | OpenAPI description. |
| `apiServer` | OpenAPI server URL. |
| `staticPrefix` | Static mount URL prefix. |
| `staticDir` | Static root directory. |
| `spaDir` | Primary SPA directory. |
| `spaFallbackDir` | Fallback SPA directory. |
| `appConfig` | Arbitrary key-value configuration map. |
| `extraRoutes` | Programmatically registered `MvcRouteSpec` list. |

**Returns:** Compact JSON configuration string.

