# CORS, Security Headers, CSRF & Rate Limiting

`uplift` ships with production web security controls in `src/middleware/web_security.up` and `src/middleware/middleware.up`, integrated directly into `UpliftApp` and `MiddlewarePipeline`.

## 1. Cross-Origin Resource Sharing (CORS)

### Simple Public API CORS

For public read-only APIs that do not use cookies or cross-origin credentials:

```up
UpliftApp()
    .useCors("*")
    .listen("127.0.0.1", 8080)
```

### Production Multi-Origin CORS (`CorsConfig`)

Real browser applications using `fetch(..., { credentials: "include" })`, cookies, or multiple frontend domains require an explicit origin allowlist, `Access-Control-Allow-Credentials: true`, dynamic `Origin` reflection, `Vary: Origin`, and preflight caching:

```up
import CorsConfig from uplift.middleware.web_security
import UpliftApp from uplift.app.app

corsCfg = CorsConfig()
    .withOrigins([
        "https://app.example.com",
        "https://admin.example.com",
        "https://*.tenant.example.com"    # Safe wildcard subdomain matching
    ])
    .withMethods(["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
    .withHeaders(["Content-Type", "Authorization", "X-CSRF-Token", "X-Request-Id"])
    .withExposedHeaders(["X-Request-Id", "X-RateLimit-Remaining", "X-Total-Count"])
    .withCredentials(true)
    .withMaxAge(86400)                    # Cache preflight OPTIONS for 24h
    .withPrivateNetwork(false)            # Set true only for Private Network Access

UpliftApp()
    .useCorsConfig(corsCfg)
    .listen("127.0.0.1", 8080)
```

### How `applyCors` Enforces the Fetch Specification

- **Credentials safety**: When `allowCredentials` is `true`, `uplift` never emits `Access-Control-Allow-Origin: *`. Instead, it validates the incoming `Origin` against `allowedOrigins`, echoes that exact origin, and appends `Vary: Origin` so CDNs and browser caches never mix responses across origins.
- **Wildcard subdomain safety**: `https://*.tenant.example.com` matches `https://acme.tenant.example.com` while rejecting spoofed origins containing `/` or `@` (such as `https://evil.com/a.tenant.example.com`).
- **Dynamic request-header reflection**: Passing `.withHeaders(["*"])` reflects the browser's `Access-Control-Request-Headers` during preflight `OPTIONS` requests.
- **Disallowed origins**: Requests from non-matching origins receive no `Access-Control-Allow-Origin` header, causing browsers to block cross-origin reads.
- **Automatic `204 No Content` preflights**: `OPTIONS` preflight requests short-circuit with `204` and `Vary: Origin, Access-Control-Request-Method, Access-Control-Request-Headers` before hitting auth middleware or route handlers.

## 2. Security Headers (`SecurityHeadersConfig`)

Enable OWASP-hardened defaults in one call:

```up
app.useSecurityHeaders()
```

Or customize every header — including `Content-Security-Policy`, HSTS `preload`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`, and `Cross-Origin-Resource-Policy`:

```up
import SecurityHeadersConfig from uplift.middleware.web_security

secCfg = SecurityHeadersConfig()
    .withCsp("default-src 'self'; img-src 'self' data: https:; frame-ancestors 'none'")
    .withHsts(63072000, true, true)             # max-age=63072000; includeSubDomains; preload
    .withFrameOptions("DENY")                   # Or "SAMEORIGIN"
    .withReferrerPolicy("strict-origin-when-cross-origin")
    .withPermissionsPolicy("camera=(), microphone=(), geolocation=()")
    .withCrossOriginIsolation("same-origin", "same-origin")

app.useSecurityHeadersConfig(secCfg)
```

> Tip: During plain HTTP local development, pass `.withHsts(0, false, false)` if you do not want browsers caching `Strict-Transport-Security` for `localhost`.

## 3. CSRF Protection (Double-Submit Cookie Pattern)

When authenticating browser users with cookies (`Set-Cookie`), enable double-submit CSRF protection to guard state-changing requests (`POST`, `PUT`, `PATCH`, `DELETE`):

```up
import generateCsrfToken from uplift.middleware.web_security
import CookieOptions from uplift.protocol.form
import Context from uplift.app.context
import UpliftApp from uplift.app.app

@route.group("/api/auth", tag = "auth")
class CsrfRoutes {
    @get("/csrf")
    func getToken(c: Context) -> nil {
        tok = generateCsrfToken()
        # Non-HttpOnly so frontend JavaScript can read and mirror it in X-CSRF-Token
        opts = CookieOptions().withHttpOnly(false).withSecure(true).withSameSite("Strict")
        c.setCookie("uplift_csrf", tok, opts)
        c.json("{\"csrfToken\":\"" + tok + "\"}")
    }
}

func main() {
    UpliftApp()
        .useCsrf("uplift_csrf", "x-csrf-token")
        .listen("127.0.0.1", 8080)
}
```

How verification works:

1. Safe RFC 9110 methods (`GET`, `HEAD`, `OPTIONS`, `TRACE`) pass through automatically.
2. Mutating requests (`POST`, `PUT`, `PATCH`, `DELETE`) must carry both the `uplift_csrf` cookie and a matching `X-CSRF-Token` header.
3. Tokens are compared with constant-time `crypto.constEq` to avoid timing side channels; mismatches abort with `403 Forbidden`.

Browser client usage:

```js
const { csrfToken } = await fetch("/api/auth/csrf", { credentials: "include" }).then(r => r.json());
await fetch("/api/v1/settings", {
  method: "POST",
  credentials: "include",
  headers: {
    "Content-Type": "application/json",
    "X-CSRF-Token": csrfToken
  },
  body: JSON.stringify({ theme: "dark" })
});
```

## 4. Rate Limiting & Body Size Limits

Combine global rate limits, route-group `@rateLimit` overrides, proxy-aware client IP extraction, and strict body limits:

```up
@route.group("/api/v1/auth", tag = "auth")
@rateLimit(20)                # 20 requests/minute per client on auth routes
class AuthRoutes {
    @post("/login")
    func login(c: Context) -> nil {
        c.json("{\"ok\":true}")
    }
}

func main() {
    UpliftApp()
        .workers(4)
        .maxBody(1048576)            # Reject payloads > 1 MiB
        .useTrustProxy(true)         # Key rate limits by real client IP behind proxy
        .useRateLimit(300, 60000)    # 300 req/min global quota
        .listen("127.0.0.1", 8080)
}
```

When a client exceeds quota, `uplift` responds with `429 Too Many Requests` and `X-RateLimit-Remaining: 0`. You can also set a custom per-tenant rate limit key inside a `@before` hook or `@middleware` via `c.setLocal("client.key", tenantId)`.

## 5. Production Security Checklist

- Enable native TLS 1.2/1.3 (`.useTls(...)`) or run behind a TLS reverse proxy with `.useTrustProxy(true)`.
- Use an explicit `CorsConfig` allowlist instead of `"*"` whenever credentials or cookies are sent.
- Enable `.useSecurityHeadersConfig(...)` with an application-specific `Content-Security-Policy`.
- Use `CookieOptions().withHttpOnly(true).withSecure(true).withSameSite("Lax")` and `.setSignedCookie(...)` for session cookies.
- Enable `.useCsrf(...)` on cookie-authenticated apps, or use Bearer JWTs (`Authorization: Bearer ...`) without cookies for stateless APIs.
- Bound upload sizes with `.maxBody(bytes)` and enforce rate limits on login and token endpoints.

## Runnable Example

See [examples/09_cors_security_csrf.up](../../examples/09_cors_security_csrf.up) for a complete runnable demonstration.

## API Reference

- Module Reference: [docs/api/middleware_web_security.md](../api/middleware_web_security.md) and [docs/api/middleware_middleware.md](../api/middleware_middleware.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
