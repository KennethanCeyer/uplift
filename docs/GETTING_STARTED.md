# Getting Started

This guide gets you from installation to a running REST, WebSocket, and SSE web application in a few minutes.

## 1. Install `uplift`

### Option A: Use the CLI Server (No Compiler Required)

Install the prebuilt `v0.1.0` binary onto your `PATH`:

```bash
curl -fsSL https://raw.githubusercontent.com/KennethanCeyer/uplift/main/install.sh | sh
```

Start a multi-worker server immediately:

```bash
uplift serve --host 127.0.0.1 --port 8080 --workers 4
```

Verify the running server from a second terminal:

```bash
curl -s http://127.0.0.1:8080/health
curl -s "http://127.0.0.1:8080/api/users/42?format=compact"
curl -N "http://127.0.0.1:8080/events?count=5"
```

Open `http://127.0.0.1:8080/docs` in your browser to explore and test endpoints in the built-in OpenAPI 3.1 console. Press `Ctrl+C` to drain active connections and shut down cleanly.

### Option B: Add `uplift` to Your `up` Web Project

Inside an `up` project directory, add `uplift` as a package dependency:

```bash
up pkg add uplift github.com/KennethanCeyer/uplift@v0.1.0
up pkg install
```

## 2. Create Your First Web App

Create `main.up` with a route group, middleware, and automatic OpenAPI docs:

```up
import UpliftApp from uplift.app.app
import Context from uplift.app.context

@route.group("/api/v1/tasks", tag = "tasks")
class TasksController {
    @get("/")
    @apiSummary("List tasks")
    func list(c: Context) -> nil {
        c.json("{\"items\":[{\"id\":\"1\",\"title\":\"Ship v0.1.0\"}]}")
    }

    @get("/:id")
    @apiSummary("Get task by ID")
    func getOne(c: Context) -> nil {
        c.json("{\"id\":\"" + c.param("id") + "\",\"status\":\"open\"}")
    }
}

func main() {
    UpliftApp()
        .workers(4)
        .useCors("*")
        .useOpenApi("/openapi.json", "/docs")
        .listen("127.0.0.1", 8080)
}
```

Run your application directly with `up`:

```bash
up run main.up
```

## 3. Add Real-Time Features and Automatic Cleanup

Every socket, cancellation token, and server in `uplift` implements `close()`, so you manage lifecycles with `with` and `out {}` rather than manual cleanup calls:

```up
import newHttpServer from uplift.runtime.server

func main() {
    with newHttpServer("127.0.0.1", 8080, 4) as srv {
        srv.config.staticRoot = "./public"
        srv.bind()
        srv.serveBlocking(true)
    }
}
```

## Where to Go Next

- Build structured APIs and middleware: [Routing & Middleware](./guides/routing_and_middleware.md) and [MVC & OpenAPI 3.1](./guides/mvc_and_openapi.md)
- Add rooms, casts, and live streams: [WebSockets, SSE, and Sockets](./guides/sse_and_sockets.md)
- Secure routes with JWT and OAuth 2.0: [Auth: JWT & OAuth 2.0](./guides/auth_and_oauth.md)
- Write fast route and socket tests: [Testing & Mocking](./guides/testing.md)
- Browse runnable examples: [examples/README.md](../examples/README.md)
- Look up any class or function: [API Reference](./REFERENCE.md)
