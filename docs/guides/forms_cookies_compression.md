# Cookies, Forms, File Uploads, Compression & Error Responses

This guide covers everyday web application building blocks in `uplift`: request and signed cookies, URL-encoded forms, `multipart/form-data` file uploads, file downloads, automatic `gzip`/`deflate` compression, HTTP Basic Auth, RFC 9457 Problem Details errors, and Kubernetes health probes.

## 1. Cookies & HMAC-SHA256 Signed Cookies

### Reading and Writing Cookies

`Context` parses incoming `Cookie` headers lazily and builds RFC 6265bis `Set-Cookie` headers with `CookieOptions`:

```up
import CookieOptions from uplift.protocol.form
import Context from uplift.app.context

@route.group("/prefs", tag = "prefs")
class PrefsRoutes {
    @post("/theme")
    func setTheme(c: Context) -> nil {
        theme = c.formValue("theme", "light")
        opts = CookieOptions()
            .withPath("/")
            .withMaxAge(2592000)      # 30 days
            .withHttpOnly(true)
            .withSecure(true)
            .withSameSite("Lax")      # Setting "None" automatically enables Secure
        c.setCookie("theme", theme, opts)
        c.json("{\"theme\":\"" + theme + "\"}")
    }

    @get("/theme")
    func getTheme(c: Context) -> nil {
        c.json("{\"theme\":\"" + c.cookie("theme", "system") + "\"}")
    }

    @delete("/theme")
    func clearTheme(c: Context) -> nil {
        c.clearCookie("theme", "/")
        c.noContent()
    }
}
```

### Tamper-Proof Signed Cookies

Use `setSignedCookie` and `signedCookie` to sign cookie values with HMAC-SHA256 and verify them in constant time (`crypto.constEq`):

```up
@post("/session")
func createSession(c: Context) -> nil {
    secret = c.config("cookieSecret", "")
    opts = CookieOptions().withHttpOnly(true).withSecure(true).withSameSite("Lax").withMaxAge(86400)
    c.setSignedCookie("sid", "user:42", secret, opts)
    c.created("{\"ok\":true}")
}

@get("/session")
func readSession(c: Context) -> nil {
    uid = c.signedCookie("sid", c.config("cookieSecret", ""), "")
    if uid == "" {
        c.unauthorized("missing or tampered session cookie")
        return
    }
    c.json("{\"user\":\"" + uid + "\"}")
}
```

If a client modifies either the value or the HMAC signature, `c.signedCookie(...)` rejects it and returns the fallback string.

## 2. URL-Encoded Forms (`application/x-www-form-urlencoded`)

Read percent-decoded form fields with `c.formValue(key, fallback)` or all fields as a map via `c.formValues()`:

```up
@post("/contact")
func submitContact(c: Context) -> nil {
    name = c.formValue("name", "").trim()
    email = c.formValue("email", "").trim()
    if name == "" || email == "" {
        c.badRequest("name and email fields are required")
        return
    }
    c.created("{\"received\":true,\"name\":\"" + name + "\"}")
}
```

## 3. Multipart File Uploads (`multipart/form-data`) & Downloads

Parse RFC 7578 multipart submissions — including multiple text fields and binary-safe file parts — with `c.multipart()` and `c.formFile(fieldName)`:

```up
import file
import Context from uplift.app.context

@post("/upload")
func uploadAvatar(c: Context) -> nil {
    form = c.multipart()
    if !form.valid {
        c.badRequest("expected multipart/form-data payload")
        return
    }
    caption = form.field("caption", "")
    fileOpt = c.formFile("avatar")
    if fileOpt == nil {
        c.badRequest("file field 'avatar' is required")
        return
    }
    part = fileOpt.expect("avatar")
    if part.size() > 2097152 {
        c.problem(413, "Payload Too Large", "avatar must be <= 2 MiB")
        return
    }
    # Always sanitize or generate your own filename before writing to disk
    dest = "./uploads/avatar_" + c.req.requestId + ".bin"
    file.writeAll(dest, part.data)
    c.created("{\"filename\":\"" + part.filename + "\",\"bytes\":" + str(part.size()) + ",\"caption\":\"" + caption + "\"}")
}
```

Remember to raise `.maxBody(bytes)` on `UpliftApp` if you accept uploads larger than the default 1 MiB limit (for example `.maxBody(10485760)` for 10 MiB).

### Attachment Downloads

Serve a file as a browser download with sanitized `Content-Disposition: attachment; filename="..."` via `c.download(path, filename)`:

```up
@get("/reports/:id/export")
func exportCsv(c: Context) -> nil {
    c.download("./reports/q4.csv", "quarterly-report.csv")
}
```

## 4. Automatic HTTP Compression (`gzip` & `deflate`)

Enable pure-`up`, zero-dependency RFC 1952 `gzip` and RFC 1950 `deflate` response compression with `.useCompression(minBytes)`:

```up
UpliftApp()
    .workers(4)
    .useCompression(256)          # Compress compressible bodies >= 256 bytes
    .listen("127.0.0.1", 8080)
```

How `compressHttpResponse` behaves:

- Parses `Accept-Encoding` quality weights (for example `deflate;q=1.0, gzip;q=0.5` or `gzip;q=0`).
- Compresses text, JSON, Problem Details JSON, HTML, CSS, JavaScript, XML, SVG, Web Manifest, and WASM payloads.
- Automatically skips already-compressed media types (`image/png`, `image/jpeg`, `image/webp`, `application/gzip`, `video/*`, `audio/*`, `font/woff2`), `204`/`304` responses, and responses smaller than `minBytes`.
- Only replaces the response body if the compressed output is strictly smaller than the original body, and automatically attaches `Content-Encoding` and `Vary: Accept-Encoding`.

Test compression with `curl`:

```bash
curl -i --compressed http://127.0.0.1:8080/api/v1/catalog
```

## 5. HTTP Basic Auth, Bearer Tokens & Content Negotiation

- `c.bearerToken() -> str`: extracts `<token>` from `Authorization: Bearer <token>`.
- `c.basicAuth() -> BasicCredentials`: decodes RFC 7617 `Authorization: Basic ...` into `.valid`, `.username`, and `.password`.
- `c.accepts(mediaType) -> bool`: checks client `Accept` header against exact types, `type/*`, and `*/*`.
- `c.cacheControl(directive)`: sets `Cache-Control` (for example `public, max-age=3600` or `private, no-store`).

```up
@get("/export")
func exportData(c: Context) -> nil {
    creds = c.basicAuth()
    if !creds.valid || creds.username != "ops" || creds.password != c.config("opsPass", "") {
        c.setHeader("WWW-Authenticate", "Basic realm=\"ops\"")
        c.unauthorized("Basic credentials required")
        return
    }
    if c.accepts("application/json") {
        c.json("{\"status\":\"ok\"}")
    } else {
        c.text("status=ok\n")
    }
}
```

## 6. RFC 9457 Problem Details Errors & Health Probes

Return machine-readable RFC 9457 (`application/problem+json`) errors consistently across routes and interceptors:

```up
c.badRequest("email must be a valid address")          # 400
c.unauthorized("expired access token")                 # 401
c.forbidden("missing admin role")                      # 403
c.notFound("order ord-999 does not exist")             # 404
c.problem(422, "Validation Error", "qty must be > 0")  # Custom status
```

Each helper writes:

```json
{
  "type": "about:blank",
  "title": "Bad Request",
  "status": 400,
  "detail": "email must be a valid address",
  "instance": "/api/v1/users"
}
```

### Kubernetes Liveness & Readiness Probes

Mount zero-overhead health endpoints that bypass HTTPS redirects and CSRF checks:

```up
UpliftApp()
    .useHealthChecks("/healthz", "/readyz")
    .useRequestId()
    .useAccessLog()
    .listen("0.0.0.0", 8080)
```

- `GET /healthz` -> `200 OK` `{"status":"ok","check":"liveness"}`
- `GET /readyz` -> `200 OK` `{"status":"ready","check":"readiness"}`

## Runnable Example

See [examples/10_cookies_forms_uploads_compression.up](../../examples/10_cookies_forms_uploads_compression.up) and [examples/12_production_api_blueprint.up](../../examples/12_production_api_blueprint.up).

## API Reference

- Module Reference: [docs/api/protocol_form.md](../api/protocol_form.md), [docs/api/protocol_compression.md](../api/protocol_compression.md), and [docs/api/app_context.md](../api/app_context.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
