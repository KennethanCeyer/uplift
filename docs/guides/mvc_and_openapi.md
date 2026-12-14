# Route Groups, Decorators, and OpenAPI 3.1.0

`uplift` provides a declarative decorator API powered by `up`'s `@` annotations and compile-time `reflect.invokeId` (compiled to an O(1) LLVM `switch` jump table). You declare route groups, nested child groups, HTTP endpoints, reusable middleware, rate limits, and OpenAPI 3.1.0 schemas directly on classes and functions without manual router boilerplate or integer handler IDs.

## Quick Example

```up
import UpliftApp from app.app
import Context from app.context

@MiddlewareDef("auth")
func requireToken(c: Context) -> nil {
    tok = c.header("x-api-token")
    if tok == "" {
        c.abort(401, "{\"error\":\"unauthorized\"}")
        return
    }
    c.setLocal("caller", tok)
}

@ApiInfo(title = "Tasks API", version = "1.0.0", server = "http://127.0.0.1:8080")
@RouteGroup("/api/v1", tag = "api")
@Middleware("auth")
@RateLimit(120)
class ApiV1Group {}

@RouteGroup("/tasks", parent = ApiV1Group, tag = "tasks")
class TasksRoutes {
    @Get("/")
    @ApiSummary("List tasks")
    func list(c: Context) -> nil {
        c.json("{\"caller\":\"" + c.local("caller", "") + "\",\"items\":[]}")
    }

    @Get("/:id")
    @ApiSummary("Get task by ID")
    func getOne(c: Context) -> nil {
        c.json("{\"id\":\"" + c.param("id") + "\",\"format\":\"" + c.query("format", "full") + "\"}")
    }

    @Post("/")
    @ApiSummary("Create task")
    func create(c: Context) -> nil {
        title = c.jsonBody().get("title").asStr()
        c.status(201).json("{\"title\":\"" + title + "\"}")
    }
}

@Get("/health")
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

### Routing, Groups, and Middleware

| Decorator | Target | Purpose |
| --- | --- | --- |
| `@RouteGroup("/prefix", parent = ParentGroup, tag = "...")` | `class` | Declares a route group. When `parent` is set, inherits the parent's path prefix, `@Middleware` stack (outer-to-inner), and `@RateLimit`. |
| `@Controller("/prefix")` | `class` | Alias for `@RouteGroup` for MVC-style controllers. |
| `@Get`, `@Post`, `@Put`, `@Delete`, `@Patch`, `@Head`, `@Options` | `method`, `func` | Maps a method inside a `@RouteGroup` or a standalone top-level function (`@Get("/ping", group = ApiV1Group)` optional) to an HTTP route. |
| `@MiddlewareDef("name")` | `func` | Registers a reusable middleware `func(c: Context) -> nil` referenced by `@Middleware("name")`. |
| `@Middleware("name")` | `class`, `method`, `func` | Attaches named middleware at route-group or endpoint scope. |
| `@Before` / `@After` | `func` | Global lifecycle hooks executed before route matching and after response handling. |
| `@RateLimit(120)` | `class`, `method`, `func` | Enforces per-minute fixed-window rate limits (method overrides group). |

### OpenAPI 3.1.0 Metadata

| Decorator | Target | Purpose |
| --- | --- | --- |
| `@ApiInfo(title = ..., version = ..., description = ..., server = ...)` | `class` | Sets top-level OpenAPI `info` and `servers` metadata. |
| `@ApiTag("name", description = ...)` | `class`, `method`, `func` | Groups endpoints under an OpenAPI tag. |
| `@ApiSummary("...", description = "...")` | `method`, `func` | Sets operation `summary` and optional `description`. |
| `@ApiParam(name = ..., in = ..., type = ..., required = ..., example = ...)` | `method`, `func` | Documents path, query, or header parameters (`:param` path segments are also auto-inferred). |
| `@ApiRequestBody(schema = Dto, required = true)` | `method`, `func` | Links a JSON request body to `components.schemas`. |
| `@ApiResponse(status = 200, schema = Dto, description = ...)` | `method`, `func` | Documents a response status code and schema (use `"Dto[]"` for arrays). |
| `@ApiSchema(description = ...)` / `@SchemaField(...)` | `class` / `field` | Generates JSON Schema 2020-12 definitions under `components.schemas`. |

## Fluent Programmatic Route Groups

In addition to decorators, `UpliftApp.group(...)` supports nestable programmatic groups without magic handler IDs:

```up
app = UpliftApp().useCors("*")
v2 = app.group("/api/v2").tag("v2").useMiddleware("auth").rateLimit(100)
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
