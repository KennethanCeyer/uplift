# Module `testing.testing`

Source: `src/testing/testing.up`

Web server testing module for uplift providing fluent HTTP/SSE/WebSocket/OAuth/MCP test clients, nested JSON path assertions, structured `MockResponse` builders, zero-socket `TestApp` and `TestRouterHarness` harnesses, and first-class `up` `Mock` handle integration.

## Classes

### `MockResponse`

```up
class MockResponse
```

Structured mock HTTP response builder for deterministic stubbing with `up`'s `Mock` handles.

#### Fields

| Field | Declaration |
| --- | --- |
| `statusCode` | `statusCode: int` |
| `bodyStr` | `bodyStr: str` |
| `headerKeys` | `headerKeys: List<str>` |
| `headerVals` | `headerVals: List<str>` |

#### `init`

```up
func init(statusCode: int, bodyStr: str)
```

Initializes a mock response with `statusCode` and `bodyStr`.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP status code such as `200`, `201`, or `503`. |
| `bodyStr` | Response payload body. |

#### `header`

```up
func header(key: str, val: str) -> MockResponse
```

Attaches a response header to this mock response.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `val` | Header field value. |

**Returns:** This `MockResponse` for fluent chaining.

#### `contentType`

```up
func contentType(mime: str) -> MockResponse
```

Sets the `Content-Type` header on this mock response.

| Parameter | Description |
| --- | --- |
| `mime` | MIME media type such as `application/json`. |

**Returns:** This `MockResponse` for fluent chaining.

#### `encode`

```up
func encode() -> str
```

Serializes this `MockResponse` into a structured JSON stub payload understood by `TestClient` and `TestApp`.

**Returns:** Encoded stub string suitable for `m.returns(...)` or `m.when(...)`.

### `TestRequest`

```up
class TestRequest
```

Fluent HTTP/1.1 test request builder usable with live sockets (`TestClient`), in-process `TestApp`, and parser tests.

#### Fields

| Field | Declaration |
| --- | --- |
| `method` | `method: str` |
| `path` | `path: str` |
| `bodyStr` | `bodyStr: str` |
| `headerKeys` | `headerKeys: List<str>` |
| `headerVals` | `headerVals: List<str>` |
| `keepAliveFlag` | `keepAliveFlag: bool` |

#### `init`

```up
func init(method: str, path: str)
```

Initializes a test request for `method` and `path` (defaulting to `Connection: close` for deterministic single-turn reads).

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb such as `GET`, `POST`, `PUT`, `PATCH`, or `DELETE`. |
| `path` | Request path and optional query string such as `/api/status?full=1`. |

#### `query`

```up
func query(key: str, val: str) -> TestRequest
```

Appends a URL-encoded query parameter to the request path.

| Parameter | Description |
| --- | --- |
| `key` | Query parameter name. |
| `val` | Query parameter value. |

**Returns:** This `TestRequest` for fluent chaining.

#### `header`

```up
func header(key: str, val: str) -> TestRequest
```

Appends a custom HTTP request header.

| Parameter | Description |
| --- | --- |
| `key` | Header name. |
| `val` | Header value. |

**Returns:** This `TestRequest` for fluent chaining.

#### `bearer`

```up
func bearer(token: str) -> TestRequest
```

Attaches an `Authorization: Bearer <token>` header.

| Parameter | Description |
| --- | --- |
| `token` | JWT or opaque Bearer access token. |

**Returns:** This `TestRequest` for fluent chaining.

#### `basicAuth`

```up
func basicAuth(user: str, password: str) -> TestRequest
```

Attaches an RFC 7617 `Authorization: Basic ...` header.

| Parameter | Description |
| --- | --- |
| `user` | Client ID or username. |
| `password` | Client secret or password. |

**Returns:** This `TestRequest` for fluent chaining.

#### `cookie`

```up
func cookie(name: str, val: str) -> TestRequest
```

Attaches a `Cookie: <name>=<val>` request header.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `val` | Cookie value. |

**Returns:** This `TestRequest` for fluent chaining.

#### `accept`

```up
func accept(mime: str) -> TestRequest
```

Attaches an `Accept: <mime>` request header.

| Parameter | Description |
| --- | --- |
| `mime` | Accepted MIME media type such as `application/json`. |

**Returns:** This `TestRequest` for fluent chaining.

#### `body`

```up
func body(payload: str) -> TestRequest
```

Sets the raw request payload body.

| Parameter | Description |
| --- | --- |
| `payload` | Request body bytes. |

**Returns:** This `TestRequest` for fluent chaining.

#### `jsonBody`

```up
func jsonBody(payload: str) -> TestRequest
```

Sets a JSON payload body and attaches `Content-Type: application/json`.

| Parameter | Description |
| --- | --- |
| `payload` | Pre-serialized JSON body string. |

**Returns:** This `TestRequest` for fluent chaining.

#### `json`

```up
func json(doc: Json) -> TestRequest
```

Serializes a `Json` document into the request body and attaches `Content-Type: application/json`.

| Parameter | Description |
| --- | --- |
| `doc` | Structured `Json` value. |

**Returns:** This `TestRequest` for fluent chaining.

#### `formBody`

```up
func formBody(fields: Map<str,str>) -> TestRequest
```

Encodes `fields` as `application/x-www-form-urlencoded` and sets the request body and `Content-Type`.

| Parameter | Description |
| --- | --- |
| `fields` | Map of form field names to values. |

**Returns:** This `TestRequest` for fluent chaining.

#### `keepAlive`

```up
func keepAlive(enabled: bool) -> TestRequest
```

Toggles the `Connection` header between `keep-alive` and `close`.

| Parameter | Description |
| --- | --- |
| `enabled` | True to send `Connection: keep-alive`. |

**Returns:** This `TestRequest` for fluent chaining.

#### `toWire`

```up
func toWire(host: str) -> str
```

Serializes this request into wire-ready HTTP/1.1 bytes.

| Parameter | Description |
| --- | --- |
| `host` | Target `Host` header value such as `127.0.0.1:8080`. |

**Returns:** Complete HTTP/1.1 request string.

#### `toHttpRequest`

```up
func toHttpRequest() -> HttpRequest
```

Parses this builder directly into an uplift `HttpRequest` without opening a TCP socket.

**Returns:** Parsed `HttpRequest` object.

### `TestResponse`

```up
class TestResponse
```

Parsed HTTP/1.1 test response with chainable status, header, body, latency, and nested JSON path assertions.

#### Fields

| Field | Declaration |
| --- | --- |
| `statusCode` | `statusCode: int` |
| `reason` | `reason: str` |
| `headers` | `headers: Map<str,str>` |
| `body` | `body: str` |
| `raw` | `raw: str` |
| `latencyUs` | `latencyUs: int` |

#### `init`

```up
func init(statusCode: int, reason: str, headers: Map<str,str>, body: str, raw: str, latencyUs: int)
```

Initializes a parsed `TestResponse`.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP status code (or `0` on transport failure). |
| `reason` | HTTP status reason phrase. |
| `headers` | Lowercase-keyed response headers map. |
| `body` | Decoded response payload body. |
| `raw` | Full raw wire bytes received. |
| `latencyUs` | Round-trip latency measured in microseconds. |

#### `headerOr`

```up
func headerOr(key: str, fallback: str) -> str
```

Returns a response header value case-insensitively, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `fallback` | Default string if the header is missing. |

**Returns:** Header value or `fallback`.

#### `json`

```up
func json() -> Json
```

Parses the response body as a `Json` tree.

**Returns:** Parsed `Json` value.

#### `jsonPath`

```up
func jsonPath(path: str) -> Json
```

Resolves a dot/index path (such as `result.tools.0.name`) inside the JSON response body.

| Parameter | Description |
| --- | --- |
| `path` | Dot-separated JSON path. |

**Returns:** Resolved `Json` node.

#### `assertStatus`

```up
func assertStatus(expected: int) -> TestResponse
```

Asserts that the HTTP status code equals `expected`.

| Parameter | Description |
| --- | --- |
| `expected` | Expected status code. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertStatusIn`

```up
func assertStatusIn(minStatus: int, maxStatus: int) -> TestResponse
```

Asserts that the HTTP status code is within `[minStatus, maxStatus]` inclusive.

| Parameter | Description |
| --- | --- |
| `minStatus` | Minimum allowed status code. |
| `maxStatus` | Maximum allowed status code. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertOk`

```up
func assertOk() -> TestResponse
```

Asserts that the HTTP status code is `200 OK`.

**Returns:** This `TestResponse` for fluent chaining.

#### `assertCreated`

```up
func assertCreated() -> TestResponse
```

Asserts that the HTTP status code is `201 Created`.

**Returns:** This `TestResponse` for fluent chaining.

#### `assertNoContent`

```up
func assertNoContent() -> TestResponse
```

Asserts that the HTTP status code is `204 No Content`.

**Returns:** This `TestResponse` for fluent chaining.

#### `assertBadRequest`

```up
func assertBadRequest() -> TestResponse
```

Asserts that the HTTP status code is `400 Bad Request`.

**Returns:** This `TestResponse` for fluent chaining.

#### `assertUnauthorized`

```up
func assertUnauthorized() -> TestResponse
```

Asserts that the HTTP status code is `401 Unauthorized`.

**Returns:** This `TestResponse` for fluent chaining.

#### `assertForbidden`

```up
func assertForbidden() -> TestResponse
```

Asserts that the HTTP status code is `403 Forbidden`.

**Returns:** This `TestResponse` for fluent chaining.

#### `assertNotFound`

```up
func assertNotFound() -> TestResponse
```

Asserts that the HTTP status code is `404 Not Found`.

**Returns:** This `TestResponse` for fluent chaining.

#### `assertHeader`

```up
func assertHeader(key: str, expected: str) -> TestResponse
```

Asserts that response header `key` equals `expected` exactly.

| Parameter | Description |
| --- | --- |
| `key` | Header field name (case-insensitive). |
| `expected` | Exact expected header value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertHeaderContains`

```up
func assertHeaderContains(key: str, needle: str) -> TestResponse
```

Asserts that response header `key` contains `needle`.

| Parameter | Description |
| --- | --- |
| `key` | Header field name (case-insensitive). |
| `needle` | Substring expected inside the header value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertHeaderExists`

```up
func assertHeaderExists(key: str) -> TestResponse
```

Asserts that response header `key` is present.

| Parameter | Description |
| --- | --- |
| `key` | Header field name (case-insensitive). |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertHeaderMissing`

```up
func assertHeaderMissing(key: str) -> TestResponse
```

Asserts that response header `key` is absent.

| Parameter | Description |
| --- | --- |
| `key` | Header field name (case-insensitive). |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertContentType`

```up
func assertContentType(mime: str) -> TestResponse
```

Asserts that the `Content-Type` header contains `mime`.

| Parameter | Description |
| --- | --- |
| `mime` | Expected MIME substring such as `application/json`. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertBody`

```up
func assertBody(expected: str) -> TestResponse
```

Asserts that the response body equals `expected` exactly.

| Parameter | Description |
| --- | --- |
| `expected` | Expected exact body string. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertBodyContains`

```up
func assertBodyContains(needle: str) -> TestResponse
```

Asserts that the response body contains `needle`.

| Parameter | Description |
| --- | --- |
| `needle` | Substring expected inside the body. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertBodyNotContains`

```up
func assertBodyNotContains(needle: str) -> TestResponse
```

Asserts that the response body does not contain `needle`.

| Parameter | Description |
| --- | --- |
| `needle` | Forbidden substring. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertLatencyUnderMs`

```up
func assertLatencyUnderMs(maxMs: int) -> TestResponse
```

Asserts that measured round-trip latency is at most `maxMs` milliseconds.

| Parameter | Description |
| --- | --- |
| `maxMs` | Maximum allowed latency in milliseconds. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonStr`

```up
func assertJsonStr(key: str, expected: str) -> TestResponse
```

Asserts that top-level JSON string field `key` equals `expected`.

| Parameter | Description |
| --- | --- |
| `key` | JSON object property name. |
| `expected` | Expected string value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonInt`

```up
func assertJsonInt(key: str, expected: int) -> TestResponse
```

Asserts that top-level JSON integer field `key` equals `expected`.

| Parameter | Description |
| --- | --- |
| `key` | JSON object property name. |
| `expected` | Expected integer value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonBool`

```up
func assertJsonBool(key: str, expected: bool) -> TestResponse
```

Asserts that top-level JSON boolean field `key` equals `expected`.

| Parameter | Description |
| --- | --- |
| `key` | JSON object property name. |
| `expected` | Expected boolean value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonHas`

```up
func assertJsonHas(path: str) -> TestResponse
```

Asserts that nested JSON path `path` exists in the response payload.

| Parameter | Description |
| --- | --- |
| `path` | Dot/index JSON path such as `components.securitySchemes.bearerAuth`. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonPathStr`

```up
func assertJsonPathStr(path: str, expected: str) -> TestResponse
```

Asserts that nested JSON path `path` resolves to string `expected`.

| Parameter | Description |
| --- | --- |
| `path` | Dot/index JSON path such as `result.tools.0.name`. |
| `expected` | Expected string value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonPathInt`

```up
func assertJsonPathInt(path: str, expected: int) -> TestResponse
```

Asserts that nested JSON path `path` resolves to integer `expected`.

| Parameter | Description |
| --- | --- |
| `path` | Dot/index JSON path. |
| `expected` | Expected integer value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonPathBool`

```up
func assertJsonPathBool(path: str, expected: bool) -> TestResponse
```

Asserts that nested JSON path `path` resolves to boolean `expected`.

| Parameter | Description |
| --- | --- |
| `path` | Dot/index JSON path. |
| `expected` | Expected boolean value. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertJsonLen`

```up
func assertJsonLen(path: str, expectedLen: int) -> TestResponse
```

Asserts that nested JSON array/object at `path` has length `expectedLen`.

| Parameter | Description |
| --- | --- |
| `path` | Dot/index JSON path to an array or object. |
| `expectedLen` | Expected element count. |

**Returns:** This `TestResponse` for fluent chaining.

### `TestClient`

```up
class TestClient
```

Live HTTP, OAuth 2.0, MCP, SSE, and WebSocket test client supporting default headers, fluent assertions, and `Mock` spy/stub seams.

#### Fields

| Field | Declaration |
| --- | --- |
| `host` | `host: str` |
| `port` | `port: int` |
| `defaultHeaderKeys` | `defaultHeaderKeys: List<str>` |
| `defaultHeaderVals` | `defaultHeaderVals: List<str>` |
| `spyName` | `spyName: str` |

#### `init`

```up
func init(host: str, port: int)
```

Initializes a test client targeting `host:port`.

| Parameter | Description |
| --- | --- |
| `host` | Target IPv4 address such as `127.0.0.1`. |
| `port` | Target TCP port number. |

#### `withHeader`

```up
func withHeader(key: str, val: str) -> TestClient
```

Attaches a persistent default header sent on every subsequent request.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `val` | Header field value. |

**Returns:** This `TestClient` for fluent chaining.

#### `withBearer`

```up
func withBearer(token: str) -> TestClient
```

Attaches a persistent `Authorization: Bearer <token>` header for all subsequent requests.

| Parameter | Description |
| --- | --- |
| `token` | Signed JWT or Bearer token. |

**Returns:** This `TestClient` for fluent chaining.

#### `withBasicAuth`

```up
func withBasicAuth(user: str, password: str) -> TestClient
```

Attaches a persistent RFC 7617 `Authorization: Basic ...` header for all subsequent requests.

| Parameter | Description |
| --- | --- |
| `user` | Client ID or username. |
| `password` | Client secret or password. |

**Returns:** This `TestClient` for fluent chaining.

#### `withSpy`

```up
func withSpy(name: str) -> TestClient
```

Enables built-in `mock` spying and optional stubbing under `name`.

| Parameter | Description |
| --- | --- |
| `name` | Mock/spy identifier registered in `up`'s `mock` module. |

**Returns:** This `TestClient` for fluent chaining.

#### `withMock`

```up
func withMock(m: Mock) -> TestClient
```

Binds a first-class `up` `Mock` handle to spy on or stub every outbound request.

| Parameter | Description |
| --- | --- |
| `m` | Fluent `Mock` handle created via `mock.fn(...)`. |

**Returns:** This `TestClient` for fluent chaining.

#### `send`

```up
func send(req: TestRequest) -> TestResponse
```

Sends `req` to the target server (or resolves from `mock` when a stub is configured on `spyName`).

| Parameter | Description |
| --- | --- |
| `req` | Configured `TestRequest` instance. |

**Returns:** Parsed `TestResponse`.

#### `get`

```up
func get(path: str) -> TestResponse
```

Performs a `GET` request to `path`.

| Parameter | Description |
| --- | --- |
| `path` | Request path and optional query string. |

**Returns:** Parsed `TestResponse`.

#### `postJson`

```up
func postJson(path: str, jsonBody: str) -> TestResponse
```

Performs a `POST` request with a JSON payload.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |
| `jsonBody` | Serialized JSON body. |

**Returns:** Parsed `TestResponse`.

#### `putJson`

```up
func putJson(path: str, jsonBody: str) -> TestResponse
```

Performs a `PUT` request with a JSON payload.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |
| `jsonBody` | Serialized JSON body. |

**Returns:** Parsed `TestResponse`.

#### `patchJson`

```up
func patchJson(path: str, jsonBody: str) -> TestResponse
```

Performs a `PATCH` request with a JSON payload.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |
| `jsonBody` | Serialized JSON body. |

**Returns:** Parsed `TestResponse`.

#### `delete`

```up
func delete(path: str) -> TestResponse
```

Performs a `DELETE` request to `path`.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |

**Returns:** Parsed `TestResponse`.

#### `authenticateClientCredentials`

```up
func authenticateClientCredentials(clientId: str, clientSecret: str, scope: str) -> str
```

Exchanges OAuth 2.0 `client_credentials` at `POST /oauth/token`, attaches the issued Bearer JWT to this client, and returns the token.

| Parameter | Description |
| --- | --- |
| `clientId` | Registered OAuth 2.0 client identifier. |
| `clientSecret` | Client secret. |
| `scope` | Space-delimited requested scopes. |

**Returns:** Issued HS256 JWT access token string.

#### `mcpCall`

```up
func mcpCall(id: int, method: str, paramsJson: str) -> TestResponse
```

Invokes the Streamable HTTP MCP endpoint (`POST /mcp`) with a JSON-RPC 2.0 request envelope.

| Parameter | Description |
| --- | --- |
| `id` | JSON-RPC integer correlation ID. |
| `method` | MCP JSON-RPC method name such as `initialize` or `tools/list`. |
| `paramsJson` | Serialized JSON object for `params` (or `""` to omit). |

**Returns:** Parsed `TestResponse`.

#### `mcpCallTool`

```up
func mcpCallTool(name: str, argsJson: str) -> TestResponse
```

Invokes an MCP tool via `POST /mcp` (`tools/call`).

| Parameter | Description |
| --- | --- |
| `name` | Registered MCP tool name such as `uplift_echo`. |
| `argsJson` | Serialized JSON object of tool arguments. |

**Returns:** Parsed `TestResponse`.

#### `mcpReadResource`

```up
func mcpReadResource(uri: str) -> TestResponse
```

Reads an MCP resource via `POST /mcp` (`resources/read`).

| Parameter | Description |
| --- | --- |
| `uri` | Registered resource URI such as `uplift://openapi.json`. |

**Returns:** Parsed `TestResponse`.

#### `readSseFrames`

```up
func readSseFrames(path: str, maxEvents: int) -> List<str>
```

Connects to an SSE endpoint and collects up to `maxEvents` decoded event blocks (`\n\n`-delimited).

| Parameter | Description |
| --- | --- |
| `path` | SSE endpoint path such as `/events?count=3`. |
| `maxEvents` | Maximum number of event blocks to collect before closing. |

**Returns:** List of non-empty SSE event frame strings.

#### `wsEcho`

```up
func wsEcho(path: str, message: str) -> str
```

Performs a live RFC 6455 WebSocket upgrade, sends a masked text message, and returns the echoed payload.

| Parameter | Description |
| --- | --- |
| `path` | WebSocket upgrade path such as `/ws`. |
| `message` | UTF-8 text message to send. |

**Returns:** Echoed payload string, or empty string on handshake/read failure.

### `TestApp`

```up
class TestApp
```

Zero-socket in-process test harness wrapping `UpliftApp` with fluent HTTP verbs, JWT signing, `Mock` integration, and full `TestResponse` assertions.

#### Fields

| Field | Declaration |
| --- | --- |
| `app` | `app: UpliftApp` |
| `defaultHeaderKeys` | `defaultHeaderKeys: List<str>` |
| `defaultHeaderVals` | `defaultHeaderVals: List<str>` |
| `spyName` | `spyName: str` |

#### `init`

```up
func init(app: UpliftApp)
```

Initializes an in-process test client bound to `app`.

| Parameter | Description |
| --- | --- |
| `app` | Configured `UpliftApp` instance. |

#### `withHeader`

```up
func withHeader(key: str, val: str) -> TestApp
```

Attaches a persistent default header sent on every subsequent in-process request.

| Parameter | Description |
| --- | --- |
| `key` | Header field name. |
| `val` | Header field value. |

**Returns:** This `TestApp` for fluent chaining.

#### `withBearer`

```up
func withBearer(token: str) -> TestApp
```

Attaches a persistent `Authorization: Bearer <token>` header.

| Parameter | Description |
| --- | --- |
| `token` | JWT or opaque Bearer token. |

**Returns:** This `TestApp` for fluent chaining.

#### `withJwt`

```up
func withJwt(jwt: JwtService, subject: str, scope: str) -> TestApp
```

Signs a fresh HS256 JWT with `jwt` for `subject` and `scope` and attaches it as the default Bearer token.

| Parameter | Description |
| --- | --- |
| `jwt` | Configured `JwtService`. |
| `subject` | JWT subject (`sub`) claim. |
| `scope` | Space-delimited OAuth scopes. |

**Returns:** This `TestApp` for fluent chaining.

#### `withMock`

```up
func withMock(m: Mock) -> TestApp
```

Binds a first-class `up` `Mock` handle to spy on or stub every in-process request.

| Parameter | Description |
| --- | --- |
| `m` | Fluent `Mock` handle created via `mock.fn(...)`. |

**Returns:** This `TestApp` for fluent chaining.

#### `send`

```up
func send(req: TestRequest) -> TestResponse
```

Dispatches `req` through `UpliftApp.handle` without opening a TCP socket.

| Parameter | Description |
| --- | --- |
| `req` | Configured `TestRequest`. |

**Returns:** Fluent `TestResponse`.

#### `get`

```up
func get(path: str) -> TestResponse
```

Dispatches an in-process `GET` request to `path`.

| Parameter | Description |
| --- | --- |
| `path` | Request path and optional query string. |

**Returns:** Fluent `TestResponse`.

#### `postJson`

```up
func postJson(path: str, jsonBody: str) -> TestResponse
```

Dispatches an in-process `POST` request with a JSON payload.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |
| `jsonBody` | Serialized JSON body. |

**Returns:** Fluent `TestResponse`.

#### `putJson`

```up
func putJson(path: str, jsonBody: str) -> TestResponse
```

Dispatches an in-process `PUT` request with a JSON payload.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |
| `jsonBody` | Serialized JSON body. |

**Returns:** Fluent `TestResponse`.

#### `patchJson`

```up
func patchJson(path: str, jsonBody: str) -> TestResponse
```

Dispatches an in-process `PATCH` request with a JSON payload.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |
| `jsonBody` | Serialized JSON body. |

**Returns:** Fluent `TestResponse`.

#### `delete`

```up
func delete(path: str) -> TestResponse
```

Dispatches an in-process `DELETE` request to `path`.

| Parameter | Description |
| --- | --- |
| `path` | Request path. |

**Returns:** Fluent `TestResponse`.

### `TestRouterHarness`

```up
class TestRouterHarness
```

Zero-socket in-process test harness for verifying uplift `Router` matching and `MiddlewarePipeline` execution with `mock` spies.

#### Fields

| Field | Declaration |
| --- | --- |
| `router` | `router: Router` |
| `spyName` | `spyName: str` |

#### `init`

```up
func init(router: Router)
```

Initializes a router test harness bound to `router`.

| Parameter | Description |
| --- | --- |
| `router` | Configured uplift `Router` instance. |

#### `withSpy`

```up
func withSpy(name: str) -> TestRouterHarness
```

Attaches a `mock` spy name recorded on every route match check.

| Parameter | Description |
| --- | --- |
| `name` | Spy identifier in `up`'s `mock` module. |

**Returns:** This harness for fluent chaining.

#### `withMock`

```up
func withMock(m: Mock) -> TestRouterHarness
```

Binds a first-class `up` `Mock` handle recorded on every route match check.

| Parameter | Description |
| --- | --- |
| `m` | Fluent `Mock` handle created via `mock.fn(...)`. |

**Returns:** This harness for fluent chaining.

#### `checkRoute`

```up
func checkRoute(method: str, path: str) -> RouteMatch
```

Matches `method` and `path` against the router, recording the lookup on `spyName` when enabled.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb. |
| `path` | Request path. |

**Returns:** `RouteMatch` result.

#### `assertMatches`

```up
func assertMatches(method: str, path: str, expectedHandlerId: int) -> RouteMatch
```

Asserts that `method` + `path` matches `expectedHandlerId`.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb. |
| `path` | Request path. |
| `expectedHandlerId` | Expected handler ID. |

**Returns:** Matched `RouteMatch` for parameter inspection.

#### `assertNotFound`

```up
func assertNotFound(method: str, path: str)
```

Asserts that `method` + `path` produces a `404 Not Found` miss.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb. |
| `path` | Request path. |

#### `assertMethodNotAllowed`

```up
func assertMethodNotAllowed(method: str, path: str)
```

Asserts that `method` + `path` produces a `405 Method Not Allowed` mismatch.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb. |
| `path` | Request path. |

#### `runMiddleware`

```up
func runMiddleware(pipe: MiddlewarePipeline, req: TestRequest, res: HttpResponse, clientKey: str) -> bool
```

Executes `pipe.runBefore(...)` against an in-process `TestRequest` and `HttpResponse`.

| Parameter | Description |
| --- | --- |
| `pipe` | Configured `MiddlewarePipeline`. |
| `req` | Fluent `TestRequest`. |
| `res` | Target `HttpResponse`. |
| `clientKey` | Rate-limit client key. |

**Returns:** True when request passes all middleware checks.

## Functions

### `encodeQueryComponent`

```up
func encodeQueryComponent(raw: str) -> str
```

Percent-encodes a single URL query or form component (`application/x-www-form-urlencoded`).

| Parameter | Description |
| --- | --- |
| `raw` | Raw UTF-8 string. |

**Returns:** URL-encoded component string.

### `resolveJsonPath`

```up
func resolveJsonPath(root: Json, path: str) -> Json
```

Resolves a dot/index path (such as `result.tools.0.name`) against a parsed `Json` tree.

| Parameter | Description |
| --- | --- |
| `root` | Root `Json` document. |
| `path` | Dot-separated object keys and array indices. |

**Returns:** Resolved `Json` node, or an invalid `Json` value when any segment is missing.

### `mockOkJson`

```up
func mockOkJson(body: str) -> str
```

Encodes a `200 OK` JSON `MockResponse` payload for use with `Mock.returns` or `Mock.when`.

| Parameter | Description |
| --- | --- |
| `body` | Serialized JSON response body. |

**Returns:** Encoded mock response string.

### `mockJson`

```up
func mockJson(statusCode: int, body: str) -> str
```

Encodes a custom-status JSON `MockResponse` payload for use with `Mock.returns` or `Mock.when`.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP status code. |
| `body` | Serialized JSON response body. |

**Returns:** Encoded mock response string.

### `mockError`

```up
func mockError(statusCode: int, message: str) -> str
```

Encodes a JSON error `MockResponse` (`{"error":"..."}`) with `statusCode`.

| Parameter | Description |
| --- | --- |
| `statusCode` | HTTP error status code such as `401`, `404`, or `503`. |
| `message` | Error description string. |

**Returns:** Encoded mock response string.

### `decodeMockResponse`

```up
func decodeMockResponse(stubbed: str) -> TestResponse
```

Decodes a structured `MockResponse` envelope (or legacy `"<status>|<body>"` string) into a `TestResponse`.

| Parameter | Description |
| --- | --- |
| `stubbed` | Raw stub string returned by `mock.call`. |

**Returns:** Decoded `TestResponse`.

### `parseTestResponse`

```up
func parseTestResponse(raw: str, latencyUs: int) -> TestResponse
```

Decodes a raw HTTP/1.1 response string into a structured `TestResponse`.

| Parameter | Description |
| --- | --- |
| `raw` | Raw wire bytes received from a TCP socket. |
| `latencyUs` | Measured round-trip duration in microseconds. |

**Returns:** Parsed `TestResponse`.

### `testResponseFromHttp`

```up
func testResponseFromHttp(res: HttpResponse, latencyUs: int) -> TestResponse
```

Converts an in-process uplift `HttpResponse` into a fluent `TestResponse`.

| Parameter | Description |
| --- | --- |
| `res` | In-process `HttpResponse` returned by `UpliftApp.handle`. |
| `latencyUs` | Measured dispatch latency in microseconds. |

**Returns:** Equivalent `TestResponse`.

### `encodeMaskedClientWsFrame`

```up
func encodeMaskedClientWsFrame(payload: str) -> str
```

Encodes a masked client-to-server RFC 6455 WebSocket text frame for testing server unmasking and echo paths.

| Parameter | Description |
| --- | --- |
| `payload` | UTF-8 text payload. |

**Returns:** Wire-formatted masked client WebSocket frame bytes.

