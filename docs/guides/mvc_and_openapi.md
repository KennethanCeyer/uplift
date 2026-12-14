# Route Groups, Decorators, and OpenAPI 3.1.0

`uplift` provides a declarative decorator API powered by `up`'s `@` annotations and compile-time `reflect.invokeId` (compiled to an O(1) LLVM `switch` jump table). You declare route groups, nested child groups, HTTP endpoints, reusable middleware, rate limits, and OpenAPI 3.1.0 schemas directly on classes and functions without manual router boilerplate or integer handler IDs.

## Quick Example

```up
import UpliftApp from app.app
import Context from app.context

@middleware("auth")
func requireToken(c: Context) -> nil {
    tok = c.header("x-api-token")
    if tok == "" {
        c.abort(401, "{\"error\":\"unauthorized\"}")
        return
    }
    c.setLocal("caller", tok)
}

@interceptor("envelope")
class ResponseEnvelope {
    func before(c: Context) -> nil {
        c.setHeader("X-Request-Handled", "uplift")
    }

    func after(c: Context) -> nil {
        if !c.written && !c.aborted && c.statusCode() >= 200 && c.statusCode() < 300 {
            c.json("{\"ok\":true,\"data\":" + c.responseBody() + "}")
        }
    }

    func onError(c: Context) -> nil {
        c.clearError().status(500).json("{\"ok\":false,\"error\":\"" + c.error() + "\"}")
    }
}

@apiInfo(title = "Tasks API", version = "1.0.0", server = "http://127.0.0.1:8080")
@route.group("/api/v1", tag = "api")
@middleware("auth")
@intercept("envelope")
@rateLimit(120)
class ApiV1Group {}

@route.group("/tasks", parent = ApiV1Group, tag = "tasks")
class TasksRoutes {
    @get("/")
    @apiSummary("List tasks")
    func list(c: Context) -> nil {
        c.json("{\"caller\":\"" + c.local("caller", "") + "\",\"items\":[]}")
    }

    @get("/:id")
    @apiSummary("Get task by ID")
    func getOne(c: Context) -> nil {
        c.json("{\"id\":\"" + c.param("id") + "\",\"format\":\"" + c.query("format", "full") + "\"}")
    }

    @post("/")
    @apiSummary("Create task")
    func create(c: Context) -> nil {
        title = c.jsonBody().get("title").asStr()
        c.status(201).json("{\"title\":\"" + title + "\"}")
    }
}

@get("/health")
func health(c: Context) -> nil {
    c.json("{\"status\":\"ok\"}")
}

func main() {
    UpliftApp()
        .workers(4)
        .useCors("*")
        .useOpenApi("/openapi.json", "/docs")
        .useStatic("/static", "./public")
        .listen("127.0.0.1", 8080)
}
```

## Supported Decorators

### Routing, Groups, Middleware, and Interceptors

| Decorator | Target | Purpose |
| --- | --- | --- |
| `@route.group("/prefix", parent = ParentGroup, tag = "...")` | `class` | Declares a route group (aliases: `@routeGroup`, `@controller`). Inherits parent path prefix, `@middleware` stack, `@intercept` stack, and `@rateLimit`. |
| `@get`, `@post`, `@put`, `@delete`, `@patch`, `@head`, `@options` | `method`, `func` | Maps a method inside a `@route.group` or a standalone top-level function (`@get("/ping", group = ApiV1Group)` optional) to an HTTP route. |
| `@middleware("name")` | `func`, `class`, `method` | On a plain top-level `func(c: Context) -> nil`, registers a reusable middleware (legacy alias: `@middlewareDef`). On a `@route.group`, route method, or `@get`..`@options` function, attaches that middleware (alias: `@use("name")`). |
| `@interceptor("name")` | `class` | Declares a reusable around-handler interceptor with optional `before(c: Context)`, `after(c: Context)`, and `onError(c: Context)` hooks. |
| `@intercept.before("name")` / `@intercept.after("name")` / `@intercept.error("name")` | `func` | Declares function-based interceptor hooks merged under `"name"`. |
| `@intercept("name")` | `class`, `method`, `func` | Attaches a named interceptor at route-group or endpoint scope. `before` runs outer-to-inner; `after` and `onError` run in reverse onion (inner-to-outer) order. |
| `@before` / `@after` | `func` | Global lifecycle hooks executed before route matching and after response handling. |
| `@rateLimit(120)` | `class`, `method`, `func` | Enforces per-minute fixed-window rate limits (method overrides group). |

### OpenAPI 3.1.0 Metadata

| Decorator | Target | Purpose |
| --- | --- | --- |
| `@apiInfo(title = ..., version = ..., description = ..., server = ...)` | `class` | Sets top-level OpenAPI `info` and `servers` metadata. |
| `@apiTag("name", description = ...)` | `class`, `method`, `func` | Groups endpoints under an OpenAPI tag. |
| `@apiSummary("...", description = "...")` | `method`, `func` | Sets operation `summary` and optional `description`. |
| `@apiParam(name = ..., in = ..., type = ..., required = ..., example = ...)` | `method`, `func` | Documents path, query, or header parameters (`:param` path segments are also auto-inferred). |
| `@apiRequestBody(schema = Dto, required = true)` | `method`, `func` | Links a JSON request body to `components.schemas`. |
| `@apiResponse(status = 200, schema = Dto, description = ...)` | `method`, `func` | Documents a response status code and schema (use `"Dto[]"` for arrays). |
| `@apiSecurity("bearerAuth", scopes = "read")` | `class`, `method`, `func` | Declares an OpenAPI `security` requirement referencing `components.securitySchemes` (such as `bearerAuth` or `oauth2`). |
| `@apiSchema(description = ...)` / `@schemaField(...)` | `class` / `field` | Generates JSON Schema 2020-12 definitions under `components.schemas`. |

## Interactive `/docs` OpenAPI 3.1.0 Explorer

When OpenAPI is enabled, `GET /docs` renders a self-contained, zero-CDN interactive API console backed by live `/openapi.json` output and `components.securitySchemes`:

- **Two-column layout with search:** Filter endpoints, tags, and schemas in real time from the left sidebar and jump directly to any operation or schema card.
- **Authorize panel:** Click `Authorize` in the top bar to acquire an HS256 JWT access token in one click via `POST /oauth/token` (Client Credentials) or paste an existing Bearer token. The panel decodes and displays the active JWT payload claims (`sub`, `scope`, `exp`) and injects `Authorization: Bearer ...` automatically on protected requests.
- **Live Try-It-Out execution:** Expand any endpoint to edit path, query, and header parameters (pre-filled with `@apiParam` examples) and edit JSON request bodies (auto-populated from `$ref` schemas). Click `Send Request` to execute a real `fetch()` request against the running server and inspect the status badge, latency in milliseconds, payload byte size, syntax-highlighted JSON response body, response headers, and a copyable `cURL` command.
- **Schema inspector:** Expand any DTO under `Schemas` to inspect property types, required flags, example values, and raw JSON Schema 2020-12 output.
- **Light and Dark themes:** Adapts automatically to `prefers-color-scheme` and supports instant switching via the `Theme` button.

## Fluent Programmatic Route Groups

In addition to decorators, `UpliftApp.group(...)` supports nestable programmatic groups without magic handler IDs:

```up
app = UpliftApp().useCors("*")
v2 = app.group("/api/v2").tag("v2").use("auth").intercept("envelope").rateLimit(100)
items = v2.group("/items")
items.get("/:id", "ItemHandlers.show")
```

## Zero-Socket In-Process Testing

Use `app.handle(req)` with `TestRequest` from `testing.testing` to test route groups, middleware order, and OpenAPI generation without opening a TCP port:

```up
r = app.handle(TestRequest("GET", "/api/v1/tasks/t-42").header("X-Api-Token", "ada").toHttpRequest())
assertEq(r.statusCode, 200)
```

Run [examples/07_mvc_rest_openapi.up](../../examples/07_mvc_rest_openapi.up) with:

```bash
UP_PATH=src up run examples/07_mvc_rest_openapi.up
```

## API Reference

- Module Reference: [docs/api/app_app.md](../api/app_app.md), [docs/api/app_context.md](../api/app_context.md), [docs/api/mvc_mvc.md](../api/mvc_mvc.md), [docs/api/mvc_openapi.md](../api/mvc_openapi.md), and [docs/api/mvc_builtin_api.md](../api/mvc_builtin_api.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
