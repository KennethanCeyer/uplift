# Testing Web Servers with `uplift` and `up` `mock`

`uplift` ships a dedicated `testing` module (`src/testing/testing.up`) that pairs with `up`'s built-in `mock` module (`import mock`) for end-to-end HTTP/SSE/WebSocket server verification, in-process router and middleware unit testing, and deterministic spying and stubbing.

## Components

| Type / Function | Purpose |
| --- | --- |
| `TestRequest` | Fluent HTTP/1.1 request builder (`.header`, `.body`, `.jsonBody`, `.keepAlive`, `.toWire`, `.toHttpRequest`). |
| `TestResponse` | Parsed HTTP/1.1 response with chainable assertions (`.assertStatus`, `.assertOk`, `.assertHeader`, `.assertHeaderContains`, `.assertBody`, `.assertBodyContains`, `.assertJsonStr`, `.assertJsonInt`, `.assertJsonBool`, `.json`). |
| `TestClient` | Live TCP HTTP, SSE, and RFC 6455 WebSocket client with persistent default headers (`.withHeader`) and built-in `mock` spy/stub integration (`.withSpy`). |
| `TestRouterHarness` | Zero-socket in-process harness for `Router` and `MiddlewarePipeline` assertions (`.assertMatches`, `.assertNotFound`, `.assertMethodNotAllowed`, `.runMiddleware`). |

## Live Server End-to-End Testing

```up
import mock
import cancel
import newHttpServer from runtime.server
import TestClient from testing.testing

func runClientSuite(port: int, cancelHandle: int) -> int {
    mock.resetAll()
    cli = TestClient("127.0.0.1", port)
        .withHeader("X-Request-Id", "req-test-1")
        .withSpy("client.calls")

    cli.get("/health")
        .assertOk()
        .assertHeaderContains("content-type", "application/json")
        .assertJsonStr("status", "ok")

    cli.get("/api/users/42?format=compact")
        .assertOk()
        .assertJsonStr("id", "42")
        .assertJsonBool("ok", true)

    frames = cli.readSseFrames("/events?count=3", 3)
    assertEq(len(frames), 3)

    echoed = cli.wsEcho("/ws", "hello-uplift")
    assertEq(echoed, "hello-uplift")

    mock.verifyCalledWith("client.calls", "GET /health")
    mock.verifyTimes("client.calls", 4)

    cancel.triggerReason(cancelHandle, "test_done")
    return 1
}
```

## Stubbing and Spying with `up`'s Built-in `mock`

`TestClient.withSpy(name)` integrates directly with `mock.stub`, `mock.stubOnce`, and `mock.stubWhen`:

- **Spy mode** (no stub configured): every `.send()`, `.get()`, `.postJson()`, `.readSseFrames()`, and `.wsEcho()` executes against the live socket and records `"<METHOD> <PATH>"` in `mock`.
- **Stub mode** (stub configured on the spy name): `.send()` intercepts the outbound request and returns a `TestResponse` parsed from `"<status>|<body>"` without opening a socket, enabling deterministic offline tests for upstream clients and error paths.

```up
import mock
import TestClient from testing.testing

test "stubbed upstream responses" {
    mock.resetAll()
    mock.stubWhen("api.upstream", "GET /api/status", "200|{\"status\":\"ok\"}")
    mock.stubOnce("api.upstream", "503|{\"error\":\"warming\"}")

    cli = TestClient("127.0.0.1", 1).withSpy("api.upstream")
    cli.get("/api/status").assertOk().assertJsonStr("status", "ok")
    cli.get("/api/queue").assertStatus(503).assertJsonStr("error", "warming")

    mock.verifyTimes("api.upstream", 2)
    mock.resetAll()
}
```

## Zero-Socket Router and Middleware Testing

Use `TestRouterHarness` to test route tables, `:param` / `*wildcard` matching, `405 Method Not Allowed`, rate limits, and security middleware without binding a port:

```up
import Router from routing.router
import MiddlewarePipeline from middleware.middleware
import HttpResponse from protocol.http_codec
import TestRequest, TestRouterHarness from testing.testing

test "in-process router and middleware assertions" {
    r = Router()
    r.addRoute("GET", "/api/items/:id", 10, "api", 80)

    h = TestRouterHarness(r).withSpy("router.trace")
    m = h.assertMatches("GET", "/api/items/99", 10)
    assertEq(m.params["id"], "99")
    h.assertMethodNotAllowed("DELETE", "/api/items/99")
    h.assertNotFound("GET", "/missing")

    pipe = MiddlewarePipeline()
    res = HttpResponse()
    assertTrue(h.runMiddleware(pipe, TestRequest("GET", "/api/items/99"), res, "client-1"))
}
```
