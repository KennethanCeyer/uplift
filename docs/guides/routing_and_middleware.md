# Routing & Middleware

`uplift` separates HTTP path dispatch (`src/routing/router.up`) from cross-cutting request filters (`src/middleware/middleware.up`) and wire formatting (`src/protocol/http_codec.up`).

## Registering Routes

Static routes resolve in O(1) through a hash map. Dynamic routes support `:param` segments and trailing `*wildcard` segments.

```up
import Router, RouteGroup from routing.router

router = Router()
router.get("/health", 1)

api = RouteGroup(router, "/api/v1", "users")
api.get("/users/:id", 2)
api.post("/users", 3)

router.addRoute("GET", "/static/*filepath", 4, "files", 1)
```

Match a method and path with `matchRoute`:

```up
m = router.matchRoute("GET", "/api/v1/users/42")
if m.matched {
    userId = m.params["id"]
} else if m.methodNotAllowed {
    # Respond 405 with Allow: m.allowedMethods
}
```

## Route Introspection with `upquery`

`Router` stores `RouteMeta` entries and queries them with `up`'s native `upquery` expressions:

```up
getRoutes = router.routesForMethod("GET")
patterns = router.dynamicPatterns()
```

## Middleware Pipeline

`MiddlewarePipeline` applies CORS headers, security headers (`nosniff`, `DENY`, `no-referrer`), request IDs, payload limits, fixed-window rate limiting, and cooperative cancellation checks before dispatch.

```up
import parseHttpRequest from protocol.http_parser
import HttpResponse from protocol.http_codec
import MiddlewarePipeline, MiddlewareContext from middleware.middleware

req = parseHttpRequest(rawWire, 1048576)
ctx = MiddlewareContext(req, HttpResponse(), "127.0.0.1")

pipe = MiddlewarePipeline()
    .withCors("*")
    .withRateLimit(100, 60000)
    .withMaxBodyBytes(1048576)

if pipe.runBefore(ctx) {
    ctx.res.status(200).json("{\"ok\":true}")
}
rec = pipe.runAfter(ctx, len(ctx.res.body))
```

After requests complete, inspect telemetry using `upquery`-backed helpers:

```up
slow = pipe.slowestRequests(5000, 10)
errs = pipe.errorPaths()
```

## Chainable Response Builder

`HttpResponse` uses chainable methods and writes headers and body together via vectored `writev2Fd`:

```up
res = HttpResponse()
    .status(201)
    .header("X-Version", "1")
    .etag("v1-42")
    .json("{\"created\":true}")
res.writeToFd(clientFd)
```

See the runnable example in [examples/02_routing_middleware.up](../../examples/02_routing_middleware.up).

## API Reference

- Module Reference: [docs/api/routing_router.md](../api/routing_router.md), [docs/api/middleware_middleware.md](../api/middleware_middleware.md), and [docs/api/protocol_http_codec.md](../api/protocol_http_codec.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
