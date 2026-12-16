# HTTPS, Native TLS 1.2 / 1.3, ALPN & Reverse Proxies

`uplift` includes native TLS 1.2 and TLS 1.3 termination (`src/protocol/tls.up`) powered by lazy-loaded OpenSSL via `up`'s C ABI interop (`import c`). You can serve HTTPS directly from a single `uplift` binary with ALPN HTTP/2 (`h2`) and HTTP/1.1 negotiation, mutual TLS (mTLS), encrypted static files, and automatic HTTP-to-HTTPS redirects — or terminate TLS at a reverse proxy (nginx, Caddy, Envoy, Cloudflare) with `useTrustProxy(true)`.

## Quick Start: HTTPS in `UpliftApp`

Pass your PEM certificate chain and private key to `.useTls(certFile, keyFile)`:

```up
import UpliftApp from uplift.app.app
import Context from uplift.app.context

@route.group("/api", tag = "secure")
class SecureRoutes {
    @get("/status")
    func status(c: Context) -> nil {
        c.json("{\"scheme\":\"" + c.scheme() + "\",\"secure\":" + str(c.isSecure()) + "}")
    }
}

func main() {
    UpliftApp()
        .workers(4)
        .useTls("./certs/fullchain.pem", "./certs/privkey.pem")
        .useSecurityHeaders()
        .useCompression(256)
        .useHealthChecks("/healthz", "/readyz")
        .listen("0.0.0.0", 443)
}
```

### Starting HTTPS from the `uplift` CLI

You can also serve HTTPS directly from the prebuilt CLI without writing any code:

```bash
uplift serve \
  --host 0.0.0.0 \
  --port 8443 \
  --workers 4 \
  --tls-cert ./certs/fullchain.pem \
  --tls-key ./certs/privkey.pem \
  --tls-min 1.3 \
  --cors "https://app.example.com" \
  --compress \
  --security-headers \
  --static ./public
```

Check native TLS availability on any machine with:

```bash
uplift info
#   platform : linux
#   cpus     : 8
#   tls      : true
```

## Generating Certificates

### Local Development (Self-Signed SAN Certificate)

Generate a localhost certificate with Subject Alternative Names (`DNS:localhost, IP:127.0.0.1`) using OpenSSL:

```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout certs/localhost-key.pem \
  -out certs/localhost-cert.pem \
  -days 365 \
  -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

Or use [`mkcert`](https://github.com/FiloSottile/mkcert) for browser-trusted local certificates without security warnings:

```bash
mkcert -install
mkcert -cert-file certs/localhost-cert.pem -key-file certs/localhost-key.pem localhost 127.0.0.1
```

### Production (Let's Encrypt / ACME)

Point `useTls` directly at the PEM files issued by `certbot` or your ACME client:

```up
app.useTls(
    "/etc/letsencrypt/live/api.example.com/fullchain.pem",
    "/etc/letsencrypt/live/api.example.com/privkey.pem"
)
```

> Always pass `fullchain.pem` (leaf + intermediates), not `cert.pem` alone, so browsers and mobile clients can build the trust chain.

## Advanced `TlsConfig`: TLS 1.3, ALPN (`h2`), and Mutual TLS (mTLS)

Use `TlsConfig` for fine-grained control over TLS protocol versions, ALPN negotiation, handshake timeouts, and client certificate authentication:

```up
import TlsConfig from uplift.protocol.tls
import UpliftApp from uplift.app.app

tlsCfg = TlsConfig("./certs/fullchain.pem", "./certs/privkey.pem")
    .withMinVersion("1.3")              # Enforce TLS 1.3 only (default: "1.2")
    .withAlpn(["h2", "http/1.1"])       # Prefer HTTP/2 over TLS, fall back to HTTP/1.1
    .withHandshakeTimeout(5000)         # Fail stalled handshakes after 5 seconds
    .withMtls("./certs/client-ca.pem", true)  # Require valid client certificate

err = tlsCfg.validate()
if err != "" {
    print("Invalid TLS configuration:", err)
}

UpliftApp()
    .workers(4)
    .useTlsConfig(tlsCfg)
    .useHttp3AltSvc(443, 86400)         # Optionally advertise HTTP/3 via Alt-Svc
    .listen("0.0.0.0", 443)
```

### How ALPN Routing Works

During the TLS handshake, `uplift` negotiates ALPN using a thread-safe C callback (`SSL_CTX_set_alpn_select_cb`):

- **`h2` negotiated**: the worker immediately sends RFC 9113 HTTP/2 `SETTINGS` over the encrypted `TlsConn` and serves multiplexed HTTP/2 streams through `AppEngine`.
- **`http/1.1` (or no ALPN)**: the worker serves HTTP/1.1 Keep-Alive over the encrypted `TlsConn`. Static files mounted with `useStatic` are encrypted through `TlsConn.writeHttpResponse` rather than plaintext `sendfile(2)`.
- Inside route handlers, `c.isSecure()` returns `true` and `c.scheme()` returns `"https"`.

Verify both HTTP/1.1 and HTTP/2 over TLS with `curl`:

```bash
curl -k --http1.1 https://127.0.0.1:8443/api/status
curl -k --http2 -v https://127.0.0.1:8443/healthz
```

## Automatic HTTP to HTTPS Redirect (`308`)

Run a lightweight HTTP listener on port `80` (or enable redirect behind a proxy) that permanently redirects insecure HTTP requests to `https://` while preserving the HTTP method, path, and query string (`308 Permanent Redirect`):

```up
import UpliftApp from uplift.app.app

httpRedirect = UpliftApp()
    .useTrustProxy(true)
    .useHealthChecks("/healthz", "/readyz")  # Health probes stay 200 OK on HTTP
    .useHttpsRedirect(443)                   # Redirects all other HTTP traffic to https://<host>

httpRedirect.listen("0.0.0.0", 80)
```

When `httpsPort` is `443`, the `Location` header omits the port (`https://api.example.com/orders?page=2`). For non-standard ports (for example `8443`), `Location` includes `:8443`.

## Outbound TLS Client (`tlsConnect`)

`src/protocol/tls.up` also provides a zero-dependency OpenSSL client with SNI, ALPN, and CA verification — useful for integration tests and service-to-service HTTPS calls:

```up
import tlsConnect from uplift.protocol.tls

cliOpt = tlsConnect("127.0.0.1", 8443, ["http/1.1"], false, "./certs/localhost-cert.pem")
if cliOpt != nil {
    with cliOpt.expect("tls") as cli {
        print("TLS:", cli.tlsVersion(), "ALPN:", cli.alpnProtocol(), "Cipher:", cli.cipherName())
        cli.writeAll("GET /api/status HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
        print(cli.read(8192))
    }
}
```

## Reverse Proxy Deployment & `useTrustProxy(true)`

If you terminate TLS at a reverse proxy or CDN (nginx, Caddy, Envoy, AWS ALB, Cloudflare) and forward plaintext HTTP over loopback or a private VPC network, enable `.useTrustProxy(true)` so `c.clientIp()`, `c.scheme()`, `c.isSecure()`, `c.host()`, and IP-based rate limiting read `X-Forwarded-*` headers accurately:

```up
UpliftApp()
    .workers(4)
    .useTrustProxy(true)
    .useHttpsRedirect(443)
    .useRateLimit(300, 60000)
    .listen("127.0.0.1", 8080)
```

> **Security note:** Only enable `useTrustProxy(true)` when `uplift` is unreachable directly from untrusted clients (bind `127.0.0.1` or firewall port `8080`), otherwise clients could spoof `X-Forwarded-For` or `X-Forwarded-Proto`.

### Example nginx Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name api.example.com;

    ssl_certificate     /etc/letsencrypt/live/api.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.example.com/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Host              $host;
        proxy_set_header X-Real-IP         $remote_addr;
        proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host  $host;
        # WebSocket and SSE support
        proxy_set_header Upgrade           $http_upgrade;
        proxy_set_header Connection        "upgrade";
        proxy_buffering off;
    }
}
```

### Example Caddyfile (Automatic HTTPS)

```caddyfile
api.example.com {
    reverse_proxy 127.0.0.1:8080 {
        flush_interval -1
    }
}
```

## Cross-Platform OpenSSL Resolution

`uplift` loads OpenSSL lazily at runtime without requiring C headers or compile-time linking:

| Platform | Shared Libraries Searched |
| --- | --- |
| Linux | `libssl.so.3`, `libssl.so.1.1`, `libssl.so` |
| macOS | `/opt/homebrew/opt/openssl@3/lib/libssl.3.dylib`, `/usr/local/opt/openssl@3/lib/libssl.3.dylib`, `libssl.3.dylib`, `libssl.dylib` |
| Windows | `libssl-3-x64.dll`, `libssl-1_1-x64.dll`, `C:/Program Files/OpenSSL-Win64/bin/libssl-3-x64.dll`, `C:/Program Files/Git/mingw64/bin/libssl-3-x64.dll` |

Check availability programmatically via `tlsAvailable()` before starting a TLS listener.

## Runnable Example

See [examples/08_https_tls_alpn.up](../../examples/08_https_tls_alpn.up) for a complete runnable HTTPS server with ALPN, verified CA client, CORS, security headers, and compression.

## API Reference

- Module Reference: [docs/api/protocol_tls.md](../api/protocol_tls.md) and [docs/api/app_app.md](../api/app_app.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
