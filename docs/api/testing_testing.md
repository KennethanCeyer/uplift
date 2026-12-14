# Module `testing.testing`

Source: `src/testing/testing.up`

Web server testing module for uplift providing fluent HTTP/SSE/WebSocket test clients, response assertions, in-process router harnesses, and built-in `mock` spy/stub integration.

## Classes

### `TestRequest`

```up
class TestRequest
```

Fluent HTTP/1.1 test request builder usable with both live sockets (`TestClient`) and in-process parser tests.

#### Fields

| Field | Declaration |
| --- | --- |
| `method` | `method: str` |
| `path` | `path: str` |
| `bodyStr` | `bodyStr: str` |
| `headerKeys` | `headerKeys: list<str>` |
| `headerVals` | `headerVals: list<str>` |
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

Parsed HTTP/1.1 test response with chainable status, header, body, and JSON assertion helpers.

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

#### `assertStatus`

```up
func assertStatus(expected: int) -> TestResponse
```

Asserts that the HTTP status code equals `expected`.

| Parameter | Description |
| --- | --- |
| `expected` | Expected status code. |

**Returns:** This `TestResponse` for fluent chaining.

#### `assertOk`

```up
func assertOk() -> TestResponse
```

Asserts that the HTTP status code is `200 OK`.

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

### `TestClient`

```up
class TestClient
```

Live HTTP, SSE, and WebSocket test client supporting default headers, fluent assertions, and `mock` spy/stub seams.

#### Fields

| Field | Declaration |
| --- | --- |
| `host` | `host: str` |
| `port` | `port: int` |
| `defaultHeaderKeys` | `defaultHeaderKeys: list<str>` |
| `defaultHeaderVals` | `defaultHeaderVals: list<str>` |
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

#### `withSpy`

```up
func withSpy(name: str) -> TestClient
```

Enables built-in `mock` spying (and optional `"<status>|<body>"` stubbing) under `name`.

| Parameter | Description |
| --- | --- |
| `name` | Mock/spy identifier registered in `up`'s `mock` module. |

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

#### `readSseFrames`

```up
func readSseFrames(path: str, maxEvents: int) -> list<str>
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

### `encodeMaskedClientWsFrame`

```up
func encodeMaskedClientWsFrame(payload: str) -> str
```

Encodes a masked client-to-server RFC 6455 WebSocket text frame for testing server unmasking and echo paths.

| Parameter | Description |
| --- | --- |
| `payload` | UTF-8 text payload. |

**Returns:** Wire-formatted masked client WebSocket frame bytes.

