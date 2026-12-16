# Module `protocol.form`

Source: `src/protocol/form.up`

HTTP Cookie parsing and HMAC-SHA256 signed cookies, URL-encoded form parsing, RFC 7578 multipart/form-data file upload parsing, HTTP Basic Auth decoding, and Accept header content negotiation.

## Classes

### `CookieOptions`

```up
class CookieOptions
```

Attributes configuring an outbound HTTP `Set-Cookie` header (RFC 6265bis).

#### Fields

| Field | Declaration |
| --- | --- |
| `path` | `path: str` |
| `domain` | `domain: str` |
| `maxAge` | `maxAge: int` |
| `hasMaxAge` | `hasMaxAge: bool` |
| `httpOnly` | `httpOnly: bool` |
| `secure` | `secure: bool` |
| `sameSite` | `sameSite: str` |

#### `init`

```up
func init()
```

Initializes secure-by-default cookie attributes (`Path=/`, `HttpOnly`, `SameSite=Lax`).

#### `withPath`

```up
func withPath(p: str) -> CookieOptions
```

Sets the cookie `Path` scope.

| Parameter | Description |
| --- | --- |
| `p` | URL path prefix such as `/` or `/api`. |

**Returns:** This `CookieOptions` for fluent chaining.

#### `withDomain`

```up
func withDomain(d: str) -> CookieOptions
```

Sets the cookie `Domain` scope.

| Parameter | Description |
| --- | --- |
| `d` | Target cookie domain such as `example.com`. |

**Returns:** This `CookieOptions` for fluent chaining.

#### `withMaxAge`

```up
func withMaxAge(seconds: int) -> CookieOptions
```

Sets the cookie `Max-Age` lifetime in seconds (use `0` to expire immediately).

| Parameter | Description |
| --- | --- |
| `seconds` | Cookie lifetime in seconds. |

**Returns:** This `CookieOptions` for fluent chaining.

#### `withHttpOnly`

```up
func withHttpOnly(enabled: bool) -> CookieOptions
```

Enables or disables the `HttpOnly` attribute (blocks browser JS access when true).

| Parameter | Description |
| --- | --- |
| `enabled` | True to include `HttpOnly`. |

**Returns:** This `CookieOptions` for fluent chaining.

#### `withSecure`

```up
func withSecure(enabled: bool) -> CookieOptions
```

Enables or disables the `Secure` attribute (restricts transmission to HTTPS).

| Parameter | Description |
| --- | --- |
| `enabled` | True to include `Secure`. |

**Returns:** This `CookieOptions` for fluent chaining.

#### `withSameSite`

```up
func withSameSite(mode: str) -> CookieOptions
```

Sets the `SameSite` policy (`Strict`, `Lax`, or `None`). Setting `None` automatically enables `Secure`.

| Parameter | Description |
| --- | --- |
| `mode` | SameSite directive value. |

**Returns:** This `CookieOptions` for fluent chaining.

#### `toAttributes`

```up
func toAttributes() -> str
```

Formats configured attributes into a `Set-Cookie` attribute suffix string.

**Returns:** Semicolon-delimited attribute string (for example `Path=/; Max-Age=3600; HttpOnly; SameSite=Lax`).

### `MultipartPart`

```up
class MultipartPart
```

Single file or field part parsed from an RFC 7578 `multipart/form-data` payload.

#### Fields

| Field | Declaration |
| --- | --- |
| `name` | `name: str` |
| `filename` | `filename: str` |
| `contentType` | `contentType: str` |
| `data` | `data: str` |
| `headers` | `headers: Map<str,str>` |

#### `init`

```up
func init(name: str, filename: str, contentType: str, data: str, headers: Map<str,str>)
```

Initializes a multipart part descriptor.

| Parameter | Description |
| --- | --- |
| `name` | Form field name from `Content-Disposition`. |
| `filename` | Original uploaded filename (empty for plain text fields). |
| `contentType` | Part `Content-Type` header (defaults to `text/plain`). |
| `data` | Raw binary-safe part payload bytes. |
| `headers` | Lowercased per-part headers map. |

#### `size`

```up
func size() -> int
```

Returns the byte length of this part's payload data.

**Returns:** Payload size in bytes.

#### `isFile`

```up
func isFile() -> bool
```

Reports whether this part represents an uploaded file (`filename != ""`).

**Returns:** True if this part includes a filename parameter.

### `MultipartForm`

```up
class MultipartForm
```

Parsed `multipart/form-data` submission containing text fields and uploaded files.

#### Fields

| Field | Declaration |
| --- | --- |
| `valid` | `valid: bool` |
| `fields` | `fields: Map<str,str>` |
| `files` | `files: List<MultipartPart>` |

#### `init`

```up
func init()
```

Initializes an empty multipart form container.

#### `field`

```up
func field(name: str, fallback: str) -> str
```

Looks up a text form field by name, returning `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `name` | Form field name. |
| `fallback` | Fallback string when field is missing. |

**Returns:** Field value or `fallback`.

#### `file`

```up
func file(name: str) -> MultipartPart?
```

Returns the first uploaded file matching form field `name`, or `nil` when absent.

| Parameter | Description |
| --- | --- |
| `name` | Upload input field name. |

**Returns:** Matching `MultipartPart`, or `nil`.

#### `fileCount`

```up
func fileCount() -> int
```

Returns the total number of uploaded files in this submission.

**Returns:** File count.

### `BasicCredentials`

```up
class BasicCredentials
```

Decoded HTTP Basic authentication credentials extracted from an `Authorization: Basic ...` header.

#### Fields

| Field | Declaration |
| --- | --- |
| `username` | `username: str` |
| `password` | `password: str` |
| `valid` | `valid: bool` |

#### `init`

```up
func init(username: str, password: str, valid: bool)
```

Initializes Basic authentication credentials.

| Parameter | Description |
| --- | --- |
| `username` | Decoded username. |
| `password` | Decoded password. |
| `valid` | True when the header was valid RFC 7617 Basic auth. |

## Functions

### `parseCookieHeader`

```up
func parseCookieHeader(raw: str) -> Map<str,str>
```

Parses an incoming HTTP `Cookie` request header (`a=1; session=xyz`) into a key-value map.

| Parameter | Description |
| --- | --- |
| `raw` | Raw value of the `Cookie` request header. |

**Returns:** Map of cookie names to raw cookie values.

### `formatSetCookie`

```up
func formatSetCookie(name: str, val: str, opts: CookieOptions) -> str
```

Formats a complete `Set-Cookie` header value from `name`, `val`, and `opts`.

| Parameter | Description |
| --- | --- |
| `name` | Cookie name. |
| `val` | Cookie value. |
| `opts` | Cookie attribute options. |

**Returns:** Formatted `Set-Cookie` header value string.

### `signCookieValue`

```up
func signCookieValue(val: str, secret: str) -> str
```

Signs a cookie value using HMAC-SHA256 so tampering can be detected on subsequent requests.

| Parameter | Description |
| --- | --- |
| `val` | Plain cookie value string. |
| `secret` | Server signing secret key. |

**Returns:** Signed cookie string formatted as `<val>.<hmac_hex>`.

### `verifySignedCookieValue`

```up
func verifySignedCookieValue(signedVal: str, secret: str) -> str
```

Verifies a cookie signed with `signCookieValue` using constant-time MAC comparison.

| Parameter | Description |
| --- | --- |
| `signedVal` | Incoming signed cookie string (`<val>.<hmac_hex>`). |
| `secret` | Server signing secret key. |

**Returns:** Original unsigned cookie value on success, or `""` when missing or tampered.

### `parseFormUrlEncoded`

```up
func parseFormUrlEncoded(body: str) -> Map<str,str>
```

Parses an `application/x-www-form-urlencoded` HTTP request body into a decoded key-value map.

| Parameter | Description |
| --- | --- |
| `body` | Raw URL-encoded form payload. |

**Returns:** Map of decoded field names to decoded values.

### `extractMultipartBoundary`

```up
func extractMultipartBoundary(contentType: str) -> str
```

Extracts the boundary token from a `Content-Type: multipart/form-data; boundary=...` header.

| Parameter | Description |
| --- | --- |
| `contentType` | Request `Content-Type` header value. |

**Returns:** Unquoted boundary token string, or `""` when missing.

### `extractDispositionParam`

```up
func extractDispositionParam(disposition: str, paramName: str) -> str
```

Extracts a named parameter such as `name` or `filename` from a `Content-Disposition` header value.

| Parameter | Description |
| --- | --- |
| `disposition` | Raw `Content-Disposition` header value. |
| `paramName` | Parameter key (`name` or `filename`). |

**Returns:** Extracted unquoted parameter string, or `""` when absent.

### `findBytesFrom`

```up
func findBytesFrom(hay: str, needle: str, startPos: int) -> int
```

Finds the next byte offset of `needle` inside `hay` starting at `startPos`, or `-1` if absent.

| Parameter | Description |
| --- | --- |
| `hay` | Source byte string. |
| `needle` | Substring delimiter to search for. |
| `startPos` | Starting byte index. |

**Returns:** Match byte index, or `-1`.

### `parseMultipartForm`

```up
func parseMultipartForm(contentType: str, body: str) -> MultipartForm
```

Parses an RFC 7578 `multipart/form-data` request payload into text fields and binary-safe file uploads.

| Parameter | Description |
| --- | --- |
| `contentType` | Value of the request `Content-Type` header containing `boundary=...`. |
| `body` | Raw HTTP request body bytes. |

**Returns:** Parsed `MultipartForm` (`valid == true` when boundary framing succeeded).

### `decodeBasicAuth`

```up
func decodeBasicAuth(authHeader: str) -> BasicCredentials
```

Decodes an RFC 7617 `Authorization: Basic <base64>` header into a structured `BasicCredentials` object.

| Parameter | Description |
| --- | --- |
| `authHeader` | Raw value of the `Authorization` header. |

**Returns:** `BasicCredentials` with `valid == true` on successful decode.

### `acceptsMediaType`

```up
func acceptsMediaType(acceptHeader: str, mediaType: str) -> bool
```

Reports whether an HTTP `Accept` header permits `mediaType` (supporting wildcards like `*/*` and `text/*`).

| Parameter | Description |
| --- | --- |
| `acceptHeader` | Value of the request `Accept` header (empty means any media type is accepted). |
| `mediaType` | Target MIME type such as `application/json` or `text/html`. |

**Returns:** True if the client accepts `mediaType`.

