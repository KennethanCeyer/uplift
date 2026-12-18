# Module `middleware.web_security`

Source: `src/middleware/web_security.up`

Production web security middleware: RFC-compliant CORS allowlists and preflight handling, customizable security headers (CSP, HSTS, COOP/CORP), CSRF double-submit protection, and Trust Proxy / HTTPS redirect helpers.

## Classes

### `CorsConfig`

```up
class CorsConfig
```

Production CORS policy supporting multiple allowed origins, wildcard subdomains, credentials, exposed headers, and preflight caching.

#### Fields

| Field | Declaration |
| --- | --- |
| `enabled` | `enabled: bool` |
| `allowedOrigins` | `allowedOrigins: List<str>` |
| `allowedMethods` | `allowedMethods: List<str>` |
| `allowedHeaders` | `allowedHeaders: List<str>` |
| `exposedHeaders` | `exposedHeaders: List<str>` |
| `allowCredentials` | `allowCredentials: bool` |
| `maxAgeSeconds` | `maxAgeSeconds: int` |
| `allowPrivateNetwork` | `allowPrivateNetwork: bool` |

#### `init`

```up
func init()
```

Initializes a CORS configuration with standard REST methods and headers.

#### `allowOrigin`

```up
func allowOrigin(origin: str) -> CorsConfig
```

Adds an allowed origin (`*`, exact origin such as `https://app.example.com`, or subdomain wildcard `https://*.example.com`).

| Parameter | Description |
| --- | --- |
| `origin` | Origin pattern to allow. |

**Returns:** This `CorsConfig` for fluent chaining.

#### `withOrigins`

```up
func withOrigins(origins: List<str>) -> CorsConfig
```

Replaces the allowed origins list with `origins`.

| Parameter | Description |
| --- | --- |
| `origins` | List of allowed origin strings or patterns. |

**Returns:** This `CorsConfig` for fluent chaining.

#### `withMethods`

```up
func withMethods(methods: List<str>) -> CorsConfig
```

Replaces the allowed HTTP methods advertised in `Access-Control-Allow-Methods`.

| Parameter | Description |
| --- | --- |
| `methods` | List of uppercase HTTP method verbs. |

**Returns:** This `CorsConfig` for fluent chaining.

#### `withHeaders`

```up
func withHeaders(headers: List<str>) -> CorsConfig
```

Replaces the allowed request headers advertised in `Access-Control-Allow-Headers` (pass `["*"]` to reflect requested headers).

| Parameter | Description |
| --- | --- |
| `headers` | List of header names. |

**Returns:** This `CorsConfig` for fluent chaining.

#### `withExposedHeaders`

```up
func withExposedHeaders(headers: List<str>) -> CorsConfig
```

Configures response headers exposed to browser JavaScript via `Access-Control-Expose-Headers`.

| Parameter | Description |
| --- | --- |
| `headers` | List of response header names. |

**Returns:** This `CorsConfig` for fluent chaining.

#### `withCredentials`

```up
func withCredentials(enabled: bool) -> CorsConfig
```

Enables or disables `Access-Control-Allow-Credentials: true` (automatically reflects matched `Origin` instead of `*`).

| Parameter | Description |
| --- | --- |
| `enabled` | True to allow cookies and Authorization headers cross-origin. |

**Returns:** This `CorsConfig` for fluent chaining.

#### `withMaxAge`

```up
func withMaxAge(seconds: int) -> CorsConfig
```

Sets the `Access-Control-Max-Age` preflight cache duration in seconds.

| Parameter | Description |
| --- | --- |
| `seconds` | Cache lifetime in seconds (`0` omits the header). |

**Returns:** This `CorsConfig` for fluent chaining.

#### `withPrivateNetwork`

```up
func withPrivateNetwork(enabled: bool) -> CorsConfig
```

Enables `Access-Control-Allow-Private-Network: true` when requested by Private Network Access preflights.

| Parameter | Description |
| --- | --- |
| `enabled` | True to permit private network access preflights. |

**Returns:** This `CorsConfig` for fluent chaining.

#### `matchesOrigin`

```up
func matchesOrigin(origin: str) -> bool
```

Checks whether `origin` matches any configured exact origin, wildcard `*`, or subdomain wildcard (`https://*.example.com`).

| Parameter | Description |
| --- | --- |
| `origin` | Incoming request `Origin` header value. |

**Returns:** True if `origin` is allowed by this policy.

#### `toJson`

```up
func toJson() -> str
```

Serializes this CORS policy to JSON for cross-worker `UpliftApp` configuration.

**Returns:** JSON string representation.

### `SecurityHeadersConfig`

```up
class SecurityHeadersConfig
```

Customizable HTTP security headers configuration (HSTS, CSP, X-Frame-Options, nosniff, Referrer-Policy, COOP/CORP).

#### Fields

| Field | Declaration |
| --- | --- |
| `enabled` | `enabled: bool` |
| `enableHsts` | `enableHsts: bool` |
| `hstsMaxAge` | `hstsMaxAge: int` |
| `hstsIncludeSubDomains` | `hstsIncludeSubDomains: bool` |
| `hstsPreload` | `hstsPreload: bool` |
| `contentTypeOptions` | `contentTypeOptions: str` |
| `frameOptions` | `frameOptions: str` |
| `referrerPolicy` | `referrerPolicy: str` |
| `permissionsPolicy` | `permissionsPolicy: str` |
| `contentSecurityPolicy` | `contentSecurityPolicy: str` |
| `crossOriginOpenerPolicy` | `crossOriginOpenerPolicy: str` |
| `crossOriginResourcePolicy` | `crossOriginResourcePolicy: str` |

#### `init`

```up
func init()
```

Initializes hardened security headers matching OWASP modern defaults.

#### `withCsp`

```up
func withCsp(policy: str) -> SecurityHeadersConfig
```

Configures the `Content-Security-Policy` directive string.

| Parameter | Description |
| --- | --- |
| `policy` | CSP directive string such as `default-src 'self'`. |

**Returns:** This `SecurityHeadersConfig` for fluent chaining.

#### `withHsts`

```up
func withHsts(maxAge: int, includeSubDomains: bool, preload: bool) -> SecurityHeadersConfig
```

Configures `Strict-Transport-Security` lifetime and flags.

| Parameter | Description |
| --- | --- |
| `maxAge` | HSTS max-age in seconds (0 disables HSTS). |
| `includeSubDomains` | True to add `includeSubDomains`. |
| `preload` | True to add `preload`. |

**Returns:** This `SecurityHeadersConfig` for fluent chaining.

#### `withFrameOptions`

```up
func withFrameOptions(val: str) -> SecurityHeadersConfig
```

Configures `X-Frame-Options` (`DENY`, `SAMEORIGIN`, or `""` to omit).

| Parameter | Description |
| --- | --- |
| `val` | Frame policy value. |

**Returns:** This `SecurityHeadersConfig` for fluent chaining.

#### `withReferrerPolicy`

```up
func withReferrerPolicy(val: str) -> SecurityHeadersConfig
```

Configures `Referrer-Policy` (e.g. `strict-origin-when-cross-origin` or `no-referrer`).

| Parameter | Description |
| --- | --- |
| `val` | Referrer policy value. |

**Returns:** This `SecurityHeadersConfig` for fluent chaining.

#### `withPermissionsPolicy`

```up
func withPermissionsPolicy(val: str) -> SecurityHeadersConfig
```

Configures `Permissions-Policy` header value.

| Parameter | Description |
| --- | --- |
| `val` | Permissions policy directive string. |

**Returns:** This `SecurityHeadersConfig` for fluent chaining.

#### `withCrossOriginIsolation`

```up
func withCrossOriginIsolation(coop: str, corp: str) -> SecurityHeadersConfig
```

Configures `Cross-Origin-Opener-Policy` and `Cross-Origin-Resource-Policy` isolation headers.

| Parameter | Description |
| --- | --- |
| `coop` | COOP value such as `same-origin`. |
| `corp` | CORP value such as `same-origin` or `cross-origin`. |

**Returns:** This `SecurityHeadersConfig` for fluent chaining.

#### `toJson`

```up
func toJson() -> str
```

Serializes this security headers configuration to JSON for multi-worker `UpliftApp` transfer.

**Returns:** JSON string representation.

## Functions

### `parseCorsConfigJson`

```up
func parseCorsConfigJson(cfgJson: str) -> CorsConfig
```

Deserializes a `CorsConfig` from JSON produced by `CorsConfig.toJson()`.

| Parameter | Description |
| --- | --- |
| `cfgJson` | Serialized CORS JSON string. |

**Returns:** Reconstructed `CorsConfig`.

### `corsForOrigin`

```up
func corsForOrigin(origin: str) -> CorsConfig
```

Creates a simple single-origin `CorsConfig` matching `useCors(origin)` convenience behavior.

| Parameter | Description |
| --- | --- |
| `origin` | Allowed origin such as `*` or `https://app.example.com`. |

**Returns:** Configured `CorsConfig`.

### `applyCors`

```up
func applyCors(req: HttpRequest, res: HttpResponse, cfg: CorsConfig) -> bool
```

Applies `CorsConfig` response headers to `res` based on `req` and handles CORS preflight `OPTIONS` requests.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `res` | Outbound `HttpResponse` builder. |
| `cfg` | Active `CorsConfig` policy. |

**Returns:** True if this request is a handled CORS preflight `OPTIONS` that should terminate with `204 No Content`.

### `parseSecurityHeadersConfigJson`

```up
func parseSecurityHeadersConfigJson(cfgJson: str) -> SecurityHeadersConfig
```

Deserializes a `SecurityHeadersConfig` from JSON produced by `SecurityHeadersConfig.toJson()`.

| Parameter | Description |
| --- | --- |
| `cfgJson` | Serialized JSON string. |

**Returns:** Reconstructed `SecurityHeadersConfig`.

### `applySecurityHeaders`

```up
func applySecurityHeaders(res: HttpResponse, cfg: SecurityHeadersConfig)
```

Applies all enabled headers from `cfg` onto `res`.

| Parameter | Description |
| --- | --- |
| `res` | Outbound `HttpResponse` builder. |
| `cfg` | Active `SecurityHeadersConfig`. |

### `generateCsrfToken`

```up
func generateCsrfToken() -> str
```

Generates a cryptographically random 256-bit hex CSRF token for double-submit cookie protection.

**Returns:** 64-character random hexadecimal token string.

### `isCsrfSafeMethod`

```up
func isCsrfSafeMethod(method: str) -> bool
```

Reports whether an HTTP method is safe/read-only per RFC 9110 and exempt from CSRF mutation checks.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP verb. |

**Returns:** True for `GET`, `HEAD`, `OPTIONS`, or `TRACE`.

### `verifyCsrfRequest`

```up
func verifyCsrfRequest(req: HttpRequest, cookieName: str, headerName: str) -> bool
```

Validates double-submit CSRF protection by matching the request header token against the CSRF cookie using constant-time equality.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `cookieName` | Name of the CSRF cookie (defaults to `uplift_csrf` when empty). |
| `headerName` | Name of the CSRF request header (defaults to `x-csrf-token` when empty). |

**Returns:** True if the method is safe or the cookie and header tokens are non-empty and equal.

### `generateSynchronizerCsrfToken`

```up
func generateSynchronizerCsrfToken(sessionId: str, secret: str) -> str
```

Generates a stateless HMAC-SHA256 CSRF Synchronizer token bound to `sessionId` (`<nonce>.<hmac_hex>`).

| Parameter | Description |
| --- | --- |
| `sessionId` | Authenticated session identifier. |
| `secret` | Server CSRF signing secret. |

**Returns:** Signed synchronizer token string.

### `verifySynchronizerCsrfToken`

```up
func verifySynchronizerCsrfToken(token: str, sessionId: str, secret: str) -> bool
```

Verifies a CSRF Synchronizer token against `sessionId` and `secret` using constant-time MAC comparison.

| Parameter | Description |
| --- | --- |
| `token` | Candidate synchronizer token (`<nonce>.<hmac_hex>`). |
| `sessionId` | Active session identifier bound to the request. |
| `secret` | Server CSRF signing secret. |

**Returns:** True if the token is well-formed and authentic for `sessionId`.

### `computeStrongEtag`

```up
func computeStrongEtag(body: str) -> str
```

Computes a strong SHA-256 based RFC 9110 `ETag` (`"<16-hex>"`) for `body`.

| Parameter | Description |
| --- | --- |
| `body` | Response body bytes. |

**Returns:** Quoted strong ETag string.

### `computeWeakEtag`

```up
func computeWeakEtag(body: str) -> str
```

Computes a weak SHA-256 based RFC 9110 `ETag` (`W/"<len>-<12-hex>"`) for `body`.

| Parameter | Description |
| --- | --- |
| `body` | Response body bytes. |

**Returns:** Quoted weak ETag string.

### `normalizeWeakTag`

```up
func normalizeWeakTag(tag: str) -> str
```

Strips optional weak validator prefix (`W/`) for RFC 9110 Section 8.8.3.2 weak ETag comparison.

| Parameter | Description |
| --- | --- |
| `tag` | Raw ETag token. |

**Returns:** Normalized quoted entity tag string.

### `etagMatchesIfNoneMatch`

```up
func etagMatchesIfNoneMatch(ifNoneMatch: str, etag: str) -> bool
```

Checks whether an incoming HTTP `If-None-Match` header matches `etag` per RFC 9110 weak comparison rules (including `*` and comma lists).

| Parameter | Description |
| --- | --- |
| `ifNoneMatch` | Raw `If-None-Match` request header value. |
| `etag` | Current representation's `ETag` header value. |

**Returns:** True if the client's cached copy matches `etag`.

### `applyEtagCache`

```up
func applyEtagCache(req: HttpRequest, res: HttpResponse, weak: bool) -> bool
```

Computes and attaches an `ETag` header on cacheable `GET`/`HEAD` 200 responses and converts matching `If-None-Match` requests into `304 Not Modified`.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `res` | Outbound `HttpResponse` builder. |
| `weak` | True to emit a weak `W/"..."` ETag, false for strong `"..."` ETag. |

**Returns:** True if the response was converted to `304 Not Modified`.

### `resolveClientIp`

```up
func resolveClientIp(req: HttpRequest, trustProxy: bool, fallbackIp: str) -> str
```

Resolves the originating client IP address, honoring `X-Forwarded-For` and `X-Real-IP` only when `trustProxy` is true.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `trustProxy` | True when running behind a trusted reverse proxy such as nginx, Caddy, or Envoy. |
| `fallbackIp` | Socket peer IP or fallback identifier when proxy headers are absent or untrusted. |

**Returns:** Resolved client IP string.

### `resolveScheme`

```up
func resolveScheme(req: HttpRequest, trustProxy: bool, isTls: bool) -> str
```

Resolves the effective request URL scheme (`https` or `http`) using native TLS state and optional trusted proxy headers.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `trustProxy` | True to trust `X-Forwarded-Proto` and `Forwarded: proto=...`. |
| `isTls` | True when the socket connection was terminated natively over TLS. |

**Returns:** `"https"` or `"http"`.

### `resolveHost`

```up
func resolveHost(req: HttpRequest, trustProxy: bool) -> str
```

Resolves the effective request `Host` authority, honoring `X-Forwarded-Host` when `trustProxy` is true.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `trustProxy` | True to trust `X-Forwarded-Host`. |

**Returns:** Host authority string (may include `:port`).

### `buildHttpsRedirectUrl`

```up
func buildHttpsRedirectUrl(req: HttpRequest, trustProxy: bool, httpsPort: int) -> str
```

Constructs an `https://` redirect URL for redirecting insecure HTTP requests to HTTPS.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request. |
| `trustProxy` | True to honor `X-Forwarded-Host`. |
| `httpsPort` | Target HTTPS port (`443` omits explicit port suffix). |

**Returns:** Full `https://...` destination URL string.

