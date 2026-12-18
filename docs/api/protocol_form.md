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

### `MultipartLimits`

```up
class MultipartLimits
```

Security and memory bounds configuration for streaming RFC 7578 `multipart/form-data` uploads.

#### Fields

| Field | Declaration |
| --- | --- |
| `maxTotalBytes` | `maxTotalBytes: int` |
| `maxFileBytes` | `maxFileBytes: int` |
| `maxFiles` | `maxFiles: int` |
| `maxFields` | `maxFields: int` |
| `allowedContentTypes` | `allowedContentTypes: List<str>` |
| `sanitizeFilenames` | `sanitizeFilenames: bool` |

#### `init`

```up
func init()
```

Initializes safe production multipart limits (10 MiB total, 5 MiB/file, 16 files, 64 fields, filename sanitization enabled).

#### `withMaxTotalBytes`

```up
func withMaxTotalBytes(n: int) -> MultipartLimits
```

Sets the maximum total raw multipart payload size in bytes.

| Parameter | Description |
| --- | --- |
| `n` | Maximum total bytes. |

**Returns:** This `MultipartLimits` for fluent chaining.

#### `withMaxFileBytes`

```up
func withMaxFileBytes(n: int) -> MultipartLimits
```

Sets the maximum byte length per uploaded file part.

| Parameter | Description |
| --- | --- |
| `n` | Maximum bytes per file. |

**Returns:** This `MultipartLimits` for fluent chaining.

#### `withMaxFiles`

```up
func withMaxFiles(n: int) -> MultipartLimits
```

Sets the maximum permitted number of uploaded file parts.

| Parameter | Description |
| --- | --- |
| `n` | Maximum file count. |

**Returns:** This `MultipartLimits` for fluent chaining.

#### `withAllowedContentTypes`

```up
func withAllowedContentTypes(types: List<str>) -> MultipartLimits
```

Restricts uploaded files to an explicit Content-Type allowlist (supports prefixes like `"image/"`).

| Parameter | Description |
| --- | --- |
| `types` | Allowed MIME types or prefixes. |

**Returns:** This `MultipartLimits` for fluent chaining.

#### `isContentTypeAllowed`

```up
func isContentTypeAllowed(ct: str) -> bool
```

Checks whether `ct` is allowed by `allowedContentTypes` (returns true when allowlist is empty).

| Parameter | Description |
| --- | --- |
| `ct` | Part `Content-Type` string. |

**Returns:** True if permitted.

### `MultipartStreamParser`

```up
class MultipartStreamParser
```

Incremental streaming RFC 7578 `multipart/form-data` parser enforcing memory ceilings, file count/size limits, MIME allowlists, and filename sanitization.

#### Fields

| Field | Declaration |
| --- | --- |
| `boundary` | `boundary: str` |
| `delim` | `delim: str` |
| `limits` | `limits: MultipartLimits` |
| `buffer` | `buffer: str` |
| `totalBytes` | `totalBytes: int` |
| `started` | `started: bool` |
| `finished` | `finished: bool` |
| `failed` | `failed: bool` |
| `statusCode` | `statusCode: int` |
| `error` | `error: str` |
| `form` | `form: MultipartForm` |

#### `init`

```up
func init(contentType: str, limits: MultipartLimits)
```

Initializes a streaming multipart parser from the request `Content-Type` header and `limits`.

| Parameter | Description |
| --- | --- |
| `contentType` | Request `Content-Type` header containing `boundary=...`. |
| `limits` | Security and size limits. |

#### `fail`

```up
func fail(code: int, msg: str) -> bool
```

Marks the parser as failed with HTTP `code` and diagnostic `msg`.

| Parameter | Description |
| --- | --- |
| `code` | HTTP status code (`400`, `413`, or `415`). |
| `msg` | Error description. |

#### `ingestPart`

```up
func ingestPart(rawPart: str) -> bool
```

Processes a single complete raw part slice extracted between boundaries.

| Parameter | Description |
| --- | --- |
| `rawPart` | Raw header + body bytes of one multipart section. |

**Returns:** True if valid and within all configured limits.

#### `feed`

```up
func feed(chunk: str) -> bool
```

Feeds the next raw network chunk into the streaming parser, immediately enforcing memory/file/MIME limits.

| Parameter | Description |
| --- | --- |
| `chunk` | Incoming body byte chunk. |

**Returns:** True if streaming may continue, false on limit violation (`statusCode == 413/415/400`).

#### `finish`

```up
func finish() -> MultipartForm
```

Finalizes parsing and returns the populated `MultipartForm` (`valid == true` when completed without error).

**Returns:** Completed `MultipartForm`.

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

### `cookieHexByte`

```up
func cookieHexByte(hexStr: str, offset: int) -> int
```

Converts a 2-char lowercase/uppercase hex byte pair in `hexStr` at `offset` into a byte value 0..255.

| Parameter | Description |
| --- | --- |
| `hexStr` | Hexadecimal string. |
| `offset` | Starting index of the 2-char hex pair. |

**Returns:** Byte integer 0..255.

### `cookieHexNib`

```up
func cookieHexNib(b: int) -> int
```

Converts an ASCII hex digit byte into 0..15.

| Parameter | Description |
| --- | --- |
| `b` | ASCII byte code. |

**Returns:** Nibble 0..15.

### `cookieXorKeystream`

```up
func cookieXorKeystream(data: str, secret: str, nonceHex: str) -> str
```

Applies a keyed SHA-256 CTR stream cipher XOR over `data` using `(secret, nonceHex)`.

| Parameter | Description |
| --- | --- |
| `data` | Input plaintext or ciphertext bytes. |
| `secret` | Encryption secret key. |
| `nonceHex` | Random per-cookie hex nonce. |

**Returns:** Transformed output bytes of identical length.

### `cookieBytesToHex`

```up
func cookieBytesToHex(raw: str) -> str
```

Encodes raw bytes as lowercase hexadecimal (binary-safe, immune to embedded NUL bytes).

| Parameter | Description |
| --- | --- |
| `raw` | Raw byte string. |

**Returns:** Lowercase hexadecimal string of length `2 * len(raw)`.

### `cookieHexToBytes`

```up
func cookieHexToBytes(hexStr: str) -> str
```

Decodes a lowercase/uppercase hexadecimal string into raw bytes (binary-safe).

| Parameter | Description |
| --- | --- |
| `hexStr` | Even-length hexadecimal string. |

**Returns:** Decoded raw byte string.

### `encryptCookieValue`

```up
func encryptCookieValue(val: str, secret: str) -> str
```

Encrypts and authenticates a cookie value (Encrypt-then-MAC: random nonce + HMAC-SHA256 CTR keystream + HMAC-SHA256 tag).

| Parameter | Description |
| --- | --- |
| `val` | Plaintext cookie payload. |
| `secret` | Server encryption secret key. |

**Returns:** Authenticated opaque cookie token `v1.<nonce_hex>.<cipher_hex>.<mac_hex>`.

### `decryptCookieValue`

```up
func decryptCookieValue(token: str, secret: str) -> str
```

Authenticates and decrypts a cookie produced by `encryptCookieValue` using constant-time MAC verification.

| Parameter | Description |
| --- | --- |
| `token` | Encrypted cookie string (`v1.<nonce>.<cipher>.<mac>`). |
| `secret` | Server encryption secret key. |

**Returns:** Decrypted plaintext cookie value, or `""` if missing, malformed, or tampered.

### `sanitizeFilename`

```up
func sanitizeFilename(raw: str) -> str
```

Sanitizes an untrusted uploaded filename against path traversal (`..`, `/`, `\`), NUL/control bytes, leading dots, and excessive length.

| Parameter | Description |
| --- | --- |
| `raw` | Untrusted `filename` parameter from `Content-Disposition`. |

**Returns:** Safe basename string (`"upload.bin"` when empty or entirely unsafe).

### `parseMultipartFormStrict`

```up
func parseMultipartFormStrict(contentType: str, body: str, limits: MultipartLimits) -> MultipartStreamParser
```

Parses a complete `multipart/form-data` payload with strict security limits, MIME allowlisting, and filename sanitization.

| Parameter | Description |
| --- | --- |
| `contentType` | Value of the request `Content-Type` header. |
| `body` | Raw HTTP request body bytes. |
| `limits` | Active `MultipartLimits` policy. |

**Returns:** `MultipartStreamParser` holding the parsed `form`, `failed` flag, HTTP `statusCode` (`413`/`415`/`400`), and `error`.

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

