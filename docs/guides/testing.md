# Testing Web Servers with `uplift` and `up` `mock`

`uplift` ships a dedicated `testing` module (`src/testing/testing.up`) paired with `up`'s fluent `Mock` handle (`with mock.fn(...) as m`) for zero-socket in-process application testing, live TCP HTTP/OAuth/MCP/SSE/WebSocket verification, nested JSON path assertions, and deterministic spying and stubbing.

## Components

| Type / Helper | Purpose |
| --- | --- |
| `TestApp` | Zero-socket in-process client wrapping `UpliftApp` (`.get`, `.postJson`, `.putJson`, `.patchJson`, `.delete`, `.withHeader`, `.withBearer`, `.withJwt`, `.withMock`). |
| `TestClient` | Live TCP HTTP, OAuth 2.0, MCP, SSE, and RFC 6455 WebSocket client (`.withHeader`, `.withBearer`, `.withBasicAuth`, `.withMock`, `.authenticateClientCredentials`, `.mcpCall`, `.mcpCallTool`, `.mcpReadResource`, `.readSseFrames`, `.wsEcho`). |
| `TestRequest` | Fluent HTTP/1.1 request builder (`.query`, `.header`, `.bearer`, `.basicAuth`, `.cookie`, `.accept`, `.body`, `.jsonBody`, `.json`, `.formBody`, `.keepAlive`, `.toWire`, `.toHttpRequest`). |
| `TestResponse` | Parsed HTTP/1.1 response with chainable status, header, body, latency, and nested JSON path assertions (`.assertOk`, `.assertCreated`, `.assertNoContent`, `.assertBadRequest`, `.assertUnauthorized`, `.assertForbidden`, `.assertNotFound`, `.assertStatusIn`, `.assertContentType`, `.assertHeaderExists`, `.assertHeaderMissing`, `.assertBodyNotContains`, `.assertLatencyUnderMs`, `.jsonPath`, `.assertJsonHas`, `.assertJsonPathStr`, `.assertJsonPathInt`, `.assertJsonPathBool`, `.assertJsonLen`). |
| `MockResponse` / `mockOkJson` / `mockJson` / `mockError` | Structured stub response builders that serialize status codes, custom headers, and JSON payloads for `up`'s `Mock` handles. |
| `TestRouterHarness` | Zero-socket harness for `Router` and `MiddlewarePipeline` assertions (`.withMock`, `.assertMatches`, `.assertNotFound`, `.assertMethodNotAllowed`, `.runMiddleware`). |

## Zero-Socket In-Process App Testing (`TestApp`)

Test annotated `@routeGroup` / `@controller` routes, JWT guards, and response JSON paths directly in memory without binding a TCP port:

```up
import mock
import UpliftApp from app.app
import JwtConfig, JwtService from security.jwt
import TestApp, mockOkJson from testing.testing

test "in-process routes and JWT authentication" {
    app = UpliftApp()
    jwt = JwtService(JwtConfig("test-secret-32-bytes-minimum-ok!", "https://api.local", "uplift-api"))

    with mock.fn("app.requests") as spy {
        ta = TestApp(app).withHeader("X-Caller", "suite-1").withMock(spy)

        ta.get("/api/items?tag=featured")
            .assertOk()
            .assertJsonLen("items", 2)
            .assertJsonPathInt("items.0.id", 1)

        ta.get("/api/secure").assertUnauthorized()

        TestApp(app)
            .withJwt(jwt, "user:ada", "read write")
            .get("/api/secure")
            .assertOk()
            .assertJsonPathStr("sub", "user:ada")

        spy.expectTimes(2).expectCalledWith("GET /api/secure")
    }
}
```

## Live Server End-to-End Testing (HTTP, OAuth 2.0, MCP, SSE, WebSocket)

```up
import mock
import cancel
import TestClient from testing.testing

func runClientSuite(port: int, cancelHandle: int) -> int {
    with mock.fn("e2e.client") as spy {
        cli = TestClient("127.0.0.1", port)
            .withHeader("X-Request-Id", "req-test-1")
            .withMock(spy)

        cli.get("/health")
            .assertOk()
            .assertContentType("application/json")
            .assertLatencyUnderMs(200)
            .assertJsonStr("status", "ok")

        # Acquire a real HS256 JWT via POST /oauth/token and call /api/me
        cli.get("/api/me").assertUnauthorized()
        cli.authenticateClientCredentials("uplift-demo", "uplift-secret", "read mcp")
        cli.get("/api/me")
            .assertOk()
            .assertJsonPathStr("sub", "client:uplift-demo")

        # Verify Streamable HTTP MCP tools and resources
        cli.mcpCall(1, "tools/list", "")
            .assertOk()
            .assertJsonLen("result.tools", 4)
            .assertJsonPathStr("result.tools.0.name", "uplift_health")

        cli.mcpCallTool("uplift_echo", "{\"message\":\"hello-mcp\"}")
            .assertOk()
            .assertJsonPathBool("result.isError", false)

        frames = cli.readSseFrames("/events?count=3", 3)
        assertEq(len(frames), 3)

        assertEq(cli.wsEcho("/ws", "hello-uplift"), "hello-uplift")

        spy.expectCalled()
           .expectCalledWith("GET /health")
           .expectCalledWith("POST /oauth/token")
           .expectCalledWith("POST /mcp")
    }

    cancel.triggerReason(cancelHandle, "test_done")
    return 1
}
```

## Structured Stubbing with `MockResponse` and `with mock.fn(...)`

Pair `with mock.fn(...) as m` (automatic RAII reset on block exit) with `MockResponse`, `mockOkJson`, `mockJson`, and `mockError` for deterministic offline upstream tests:

```up
import mock
import TestClient, MockResponse, mockOkJson, mockError from testing.testing

test "stubbed upstream responses with prefix and contains matchers" {
    with mock.fn("api.upstream") as upstream {
        upstream
            .when("GET /api/status", mockOkJson("{\"status\":\"ok\"}"))
            .whenPrefix("GET /admin/", mockError(403, "forbidden"))
            .whenContains("created", MockResponse(201, "{\"id\":9}").header("X-Stub", "yes").encode())
            .returnsOnce(mockError(503, "warming"))

        cli = TestClient("127.0.0.1", 1).withMock(upstream)
        cli.get("/api/status").assertOk().assertJsonStr("status", "ok")
        cli.get("/admin/panel").assertForbidden().assertJsonStr("error", "forbidden")
        cli.get("/items?created=1").assertCreated().assertHeader("X-Stub", "yes").assertJsonInt("id", 9)
        cli.get("/api/queue").assertStatus(503).assertJsonStr("error", "warming")

        upstream
            .expectTimes(4)
            .expectCalledWithPrefix("GET /admin/")
            .expectCalledWithContains("created")
    }
}
```

## Zero-Socket Router and Middleware Testing

Use `TestRouterHarness` to test route tables, `:param` / `*wildcard` matching, `405 Method Not Allowed`, rate limits, and security middleware without binding a port:

```up
import mock
import Router from routing.router
import MiddlewarePipeline from middleware.middleware
import HttpResponse from protocol.http_codec
import TestRequest, TestRouterHarness from testing.testing

test "in-process router and middleware assertions" {
    r = Router()
    r.addRoute("GET", "/api/items/:id", 10, "api", 80)

    with mock.fn("router.trace") as spy {
        h = TestRouterHarness(r).withMock(spy)
        m = h.assertMatches("GET", "/api/items/99", 10)
        assertEq(m.params["id"], "99")
        h.assertMethodNotAllowed("DELETE", "/api/items/99")
        h.assertNotFound("GET", "/missing")
        spy.expectTimes(3)

        pipe = MiddlewarePipeline()
        res = HttpResponse()
        assertTrue(h.runMiddleware(pipe, TestRequest("GET", "/api/items/99"), res, "client-1"))
    }
}
```

## API Reference

- Module Reference: [docs/api/testing_testing.md](../api/testing_testing.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
- `up` Mocking & Reference Docs: [mocking.md](https://github.com/KennethanCeyer/up/blob/main/docs/concepts/mocking.md) and [up Reference](https://github.com/KennethanCeyer/up/blob/main/docs/REFERENCE.md)
