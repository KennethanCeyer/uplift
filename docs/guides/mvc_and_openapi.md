# MVC Controllers and OpenAPI 3.1.0

`uplift` builds declarative MVC routing and automatic OpenAPI 3.1.0 specification generation directly on top of `up`'s native `@` annotation syntax and compile-time `reflect` module. Annotations are collected once during compilation with zero runtime parsing overhead.

## Supported Annotations

### Controller and Route Annotations

| Annotation | Target | Purpose |
| --- | --- | --- |
| `@Controller("/prefix")` | `class` | Registers a class as an MVC controller with a shared URL prefix. |
| `@Get`, `@Post`, `@Put`, `@Delete`, `@Patch`, `@Head`, `@Options` | `method` | Maps a controller method to an HTTP verb and sub-path (e.g. `@Get("/:id")`). |
| `@Middleware("name")` | `class`, `method` | Attaches named middleware at controller scope or per-action scope. |
| `@RateLimit(120)` | `method` | Declares per-minute request rate-limit metadata (`rpm`). |

### OpenAPI 3.1.0 Metadata Annotations

| Annotation | Target | Purpose |
| --- | --- | --- |
| `@ApiInfo(title = ..., version = ..., description = ..., server = ...)` | `class` | Sets top-level OpenAPI `info` and `servers` metadata. |
| `@ApiTag("name", description = ...)` | `class`, `method` | Groups endpoints under an OpenAPI tag. |
| `@ApiSummary("...", description = "...")` | `method` | Sets operation `summary` and optional `description`. |
| `@ApiDescription("...")` | `method` | Sets a detailed operation `description`. |
| `@ApiParam(name = ..., in = ..., type = ..., required = ..., example = ...)` | `method` | Documents path, query, or header parameters (`:param` path segments are also auto-inferred). |
| `@ApiRequestBody(schema = Dto, required = true, description = ...)` | `method` | Links a JSON request body to a schema in `components.schemas`. |
| `@ApiResponse(status = 200, schema = Dto, description = ...)` | `method` | Documents a response status code and schema (use `"Dto[]"` for JSON arrays). |
| `@ApiSchema(description = ...)` | `class` | Attaches a schema-level description to a DTO class. |
| `@SchemaField(type = ..., format = ..., required = ..., minimum = ..., maximum = ..., example = ...)` | `field` | Documents a DTO property in `components.schemas`. |

## Complete Example

```up
import Router from routing.router
import HttpResponse from protocol.http_codec
import MvcRegistry from mvc.mvc
import OpenApiGenerator from mvc.openapi

@ApiSchema(description = "Task item resource")
class TaskDto {
    @SchemaField(type = "string", required = true, example = "t-1")
    id: str
    @SchemaField(type = "string", required = true, example = "Ship OpenAPI 3.1")
    title: str
    @SchemaField(type = "boolean", required = true, example = false)
    done: bool

    func init(id: str, title: str, done: bool) {
        this.id = id
        this.title = title
        this.done = done
    }
}

@ApiInfo(title = "Tasks API", version = "1.0.0", server = "http://127.0.0.1:8080")
@Controller("/api/v1/tasks")
@ApiTag("tasks", description = "Task CRUD operations")
class TasksController {
    @Get("/:id")
    @ApiSummary("Get task by ID")
    @ApiParam(name = "id", in = "path", type = "string", required = true)
    @ApiResponse(status = 200, schema = TaskDto, description = "Task found")
    func getTask(id: str) -> HttpResponse {
        return HttpResponse().status(200).json("{\"id\":\"" + id + "\"}")
    }
}

func main() {
    registry = MvcRegistry()
    registry.registerFromReflect(1000)

    router = Router()
    registry.mountIntoRouter(router)

    oa = OpenApiGenerator("Tasks API", "1.0.0", "", "http://127.0.0.1:8080")
    specJson = oa.generateFromReflect(registry)
    print(specJson)
}
```

Run the complete CRUD example in [examples/07_mvc_rest_openapi.up](../../examples/07_mvc_rest_openapi.up):

```bash
UP_PATH=src up run examples/07_mvc_rest_openapi.up
```

## Live `/openapi.json` and `/docs` Endpoints

Every `uplift` HTTP server built with the default router automatically serves:

- `GET /openapi.json`: Live OpenAPI 3.1.0 JSON generated from compiled `@` annotations.
- `GET /docs`: Zero-dependency monochrome HTML documentation viewer loading `/openapi.json`.

Start the server locally and open `http://127.0.0.1:8080/docs` in a browser to browse the live specification:

```bash
./uplift serve --host 127.0.0.1 --port 8080 --workers 1
```

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../assets/openapi_docs_dark.png">
    <source media="(prefers-color-scheme: light)" srcset="../assets/openapi_docs_light.png">
    <img src="../assets/openapi_docs_light.png" alt="uplift live OpenAPI 3.1.0 documentation explorer" width="820">
  </picture>
</p>

The browser view above reflects three pieces produced directly from compiled annotations:

- **API header**: Populated from `@ApiInfo` (`title`, `version`, and `description`).
- **Endpoint list**: Each route card displays the HTTP method badge (`GET`, `POST`, etc.), the converted OpenAPI path template (`/api/users/{id}`), and the `@ApiSummary` text.
- **Schemas block**: Pretty-printed JSON Schema 2020-12 definitions from `components.schemas`, including property types, descriptions, examples, and `required` arrays derived from `@ApiSchema` and `@SchemaField`.

The viewer uses `@media (prefers-color-scheme: dark)` with zero external JavaScript or CSS dependencies, so it works offline and matches the reader's system theme automatically.

See [docs/guides/routing_and_middleware.md](routing_and_middleware.md) for dynamic routing details and [docs/ARCHITECTURE.md](../ARCHITECTURE.md) for module boundaries.
