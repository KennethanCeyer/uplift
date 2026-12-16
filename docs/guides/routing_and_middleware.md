# Routing & Middleware

`uplift` gives you two ways to compose routes and middleware:

1. **High-level `UpliftApp`** (`src/app/app.up`): declarative `@route.group`, `@get`..`@delete`, `@middleware`, `@interceptor`, fluent nested `AppGroup`, built-in CORS, security headers, CSRF, compression, health checks, and OpenAPI 3.1.0.
2. **Low-level `Router` & `MiddlewarePipeline`** (`src/routing/router.up`, `src/middleware/middleware.up`): direct path dispatch and middleware execution for custom protocols or zero-allocation loops.

## Request Execution Order in `UpliftApp`

Every request flowing through `AppEngine.execute(...)` follows a deterministic pipeline:

```text
Incoming HTTP/1.1, HTTP/2, or HTTPS Request
  ├─ 1. Request ID (`useRequestId` -> X-Request-Id)
  ├─ 2. Health Probes (`useHealthChecks` -> /healthz, /readyz)
  ├─ 3. HTTPS Redirect (`useHttpsRedirect` -> 308 Permanent Redirect)
  ├─ 4. CORS (`useCors` / `useCorsConfig` -> OPTIONS 204 preflight)
  ├─ 5. Security Headers (`useSecurityHeaders` / `useSecurityHeadersConfig`)
  ├─ 6. CSRF Double-Submit Verification (`useCsrf` -> 403 on mismatch)
  ├─ 7. Global `@before` Hooks
  ├─ 8. Global Rate Limiter (`useRateLimit` -> 429)
  ├─ 9. Built-in OpenAPI (`/openapi.json`, `/docs`)
  ├─ 10. Router Match (O(1) static map -> `:param` / `*wildcard` -> 405 Allow)
  ├─ 11. Route/Group `@middleware` Stack (parent -> child -> method)
  ├─ 12. Route/Group `@rateLimit` Override
  ├─ 13. `@intercept` Before Hooks (outer -> inner)
  ├─ 14. Route Handler (O(1) LLVM `reflect.invokeId` switch)
  ├─ 15. `@intercept` `onError` (on `throw`) or `after` Hooks (inner -> outer)
  ├─ 16. Global `@after` Hooks
  ├─ 17. Response Compression (`useCompression` -> gzip / deflate)
  └─ 18. Structured Access Log (`useAccessLog`)
```

## Declarative Route Groups, Middleware & Interceptors

Compose nested groups, reusable middleware, and onion-order interceptors with zero boilerplate:

```up
import UpliftApp from uplift.app.app
import Context from uplift.app.context
import CorsConfig from uplift.middleware.web_security

@middleware("auth")
func requireAuth(c: Context) -> nil {
    tok = c.bearerToken()
    if tok == "" {
        c.unauthorized("Bearer token required")
        c.aborted = true
        return
    }
    c.setLocal("caller", tok)
}

@interceptor("envelope")
class ResponseEnvelope {
    func after(c: Context) -> nil {
        if !c.written && !c.aborted && c.statusCode() >= 200 && c.statusCode() < 300 {
            c.json("{\"ok\":true,\"data\":" + c.responseBody() + "}")
        }
    }
    func onError(c: Context) -> nil {
        c.clearError().problem(500, "Internal Server Error", c.error())
    }
}

@route.group("/api/v1", tag = "api")
@middleware("auth")
@intercept("envelope")
class ApiV1Group {}

@route.group("/users", parent = ApiV1Group, tag = "users")
class UsersRoutes {
    @get("/:id")
    func getOne(c: Context) -> nil {
        c.json("{\"id\":\"" + c.param("id") + "\",\"caller\":\"" + c.local("caller", "") + "\"}")
    }
}
```

### Fluent Imperative Grouping (`AppGroup`)

If you prefer imperative registration over class annotations, chain `.group(...)`, `.use(...)`, `.intercept(...)`, and `.rateLimit(...)`:

```up
@handler
func showItem(c: Context) -> nil {
    c.json("{\"item\":\"" + c.param("id") + "\"}")
}

app = UpliftApp().useRequestId().useCompression(256)
v2 = app.group("/api/v2").tag("v2").use("auth").rateLimit(120)
v2.group("/items").get("/:id", "showItem")
```

## Low-Level `Router` & `RouteGroup`

Static routes resolve in O(1) through a hash map. Dynamic routes support `:param` segments, trailing `*wildcard` segments, priority ordering, and automatic `405 Method Not Allowed` with an `Allow` header:

```up
import Router, RouteGroup from uplift.routing.router

router = Router()
router.get("/health", 1)

api = RouteGroup(router, "/api/v1", "users")
api.get("/users/:id", 2)
api.post("/users", 3)

router.addRoute("GET", "/static/*filepath", 4, "files", 1)

m = router.matchRoute("GET", "/api/v1/users/42")
if m.matched {
    userId = m.params["id"]
} else if m.methodNotAllowed {
    # Respond 405 with Allow: m.allowedMethods
}
```

### Route Introspection with `upquery`

`Router` stores `RouteMeta` entries and queries them with `up`'s native `upquery` expressions:

```up
getRoutes = router.routesForMethod("GET")
patterns = router.dynamicPatterns()
```

## Low-Level `MiddlewarePipeline`

`MiddlewarePipeline` applies request IDs, customizable security headers, RFC-compliant `CorsConfig`, CSRF double-submit verification, cooperative cancellation checks, payload limits, proxy-aware rate limiting, gzip/deflate compression, and latency telemetry:

```up
import parseHttpRequest from uplift.protocol.http_parser
import HttpResponse from uplift.protocol.http_codec
import CorsConfig, SecurityHeadersConfig from uplift.middleware.web_security
import MiddlewarePipeline, MiddlewareContext from uplift.middleware.middleware

req = parseHttpRequest(rawWire, 1048576)
ctx = MiddlewareContext(req, HttpResponse(), "127.0.0.1")

pipe = MiddlewarePipeline()
    .withCorsConfig(CorsConfig().allowOrigin("https://app.example.com").withCredentials(true))
    .withSecurityHeadersConfig(SecurityHeadersConfig().withCsp("default-src 'self'"))
    .withCsrf("uplift_csrf", "x-csrf-token")
    .withCompression(256)
    .withTrustProxy(true)
    .withRateLimit(100, 60000)
    .withMaxBodyBytes(1048576)

if pipe.runBefore(ctx) {
    ctx.res.status(200).json("{\"ok\":true}")
}
rec = pipe.runAfter(ctx, len(ctx.res.body))

slow = pipe.slowestRequests(5000, 10)
errs = pipe.errorPaths()
```

## Chainable Response Builder (`HttpResponse`)

`HttpResponse` uses chainable methods and writes headers and body together via vectored `writev2Fd`:

```up
res = HttpResponse()
    .status(201)
    .header("X-Version", "1")
    .etag("\"v1-42\"")
    .json("{\"created\":true}")
res.writeToFd(clientFd)
```

## Related Guides & Examples

- [CORS, Security Headers, CSRF & Rate Limiting](./cors_and_security.md)
- [Cookies, Forms, File Uploads & Compression](./forms_cookies_compression.md)
- [MVC, Interceptors & OpenAPI 3.1](./mvc_and_openapi.md)
- Runnable examples: [examples/02_routing_middleware.up](../../examples/02_routing_middleware.up), [examples/09_cors_security_csrf.up](../../examples/09_cors_security_csrf.up), [examples/12_production_api_blueprint.up](../../examples/12_production_api_blueprint.up)

## API Reference

- Module Reference: [docs/api/routing_router.md](../api/routing_router.md), [docs/api/middleware_middleware.md](../api/middleware_middleware.md), [docs/api/middleware_web_security.md](../api/middleware_web_security.md), and [docs/api/protocol_http_codec.md](../api/protocol_http_codec.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
