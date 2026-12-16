# Examples

Every example is self-contained, lint-verified, and runs directly with `up run` from the repository root (no manual build step required).

## Core & Real-Time Examples

| # | File | Topic | Run |
| --- | --- | --- | --- |
| 01 | [01_hello_rest.up](./01_hello_rest.up) | Multi-worker REST API using `with` cleanup | `up run examples/01_hello_rest.up` |
| 02 | [02_routing_middleware.up](./02_routing_middleware.up) | Router, `upquery`, middleware chain, telemetry | `up run examples/02_routing_middleware.up` |
| 03 | [03_static_files.up](./03_static_files.up) | Zero-copy `sendfile(2)`, ETag `304`, Range `206` | `up run examples/03_static_files.up` |
| 04 | [04_sse_stream.up](./04_sse_stream.up) | `side` SSE streaming, topic pub/sub, `Last-Event-ID` | `up run examples/04_sse_stream.up` |
| 05 | [05_websocket_tcp.up](./05_websocket_tcp.up) | WebSocket room hub casts, join/leave, and raw TCP echo | `up run examples/05_websocket_tcp.up` |
| 06 | [06_cancellation.up](./06_cancellation.up) | Hierarchical tokens and deadlines with `with` | `up run examples/06_cancellation.up` |
| 07 | [07_mvc_rest_openapi.up](./07_mvc_rest_openapi.up) | Declarative `@routeGroup` MVC REST and OpenAPI 3.1.0 | `UP_PATH=src up run examples/07_mvc_rest_openapi.up` |

## HTTPS, Security, Forms, Auth & Production Blueprints

| # | File | Topic | Run |
| --- | --- | --- | --- |
| 08 | [08_https_tls_alpn.up](./08_https_tls_alpn.up) | Native TLS 1.2/1.3 HTTPS, ALPN (`h2` & `http/1.1`), verified CA client, CORS & gzip (`--serve` for live port `8443`) | `UP_PATH=src up run examples/08_https_tls_alpn.up` |
| 09 | [09_cors_security_csrf.up](./09_cors_security_csrf.up) | Multi-origin & wildcard subdomain CORS, credentials, CSP/HSTS/COOP headers, CSRF double-submit, Trust Proxy, HTTP->HTTPS `308` redirect | `UP_PATH=src up run examples/09_cors_security_csrf.up` |
| 10 | [10_cookies_forms_uploads_compression.up](./10_cookies_forms_uploads_compression.up) | `CookieOptions`, HMAC-SHA256 signed cookies, URL-encoded forms, `multipart/form-data` uploads, gzip compression, Basic Auth, RFC 9457 Problem Details | `UP_PATH=src up run examples/10_cookies_forms_uploads_compression.up` |
| 11 | [11_auth_jwt_oauth2.up](./11_auth_jwt_oauth2.up) | HS256 JWT `@middleware`, OAuth 2.0 Client Credentials, Authorization Code + PKCE `S256`, Refresh Rotation, Introspection & Revocation | `UP_PATH=src up run examples/11_auth_jwt_oauth2.up` |
| 12 | [12_production_api_blueprint.up](./12_production_api_blueprint.up) | Full production microservice: `@route.group`, `@middleware`, `@interceptor`, CORS, CSP/HSTS, gzip, `/healthz` & `/readyz`, OpenAPI 3.1.0, and companion MCP server (`--serve` for live server) | `UP_PATH=src up run examples/12_production_api_blueprint.up` |

## Quick Verification

All non-blocking self-verifying examples (`02`, `04`, `05`, `06`, `07`, `08`, `09`, `10`, `11`, `12`) run end-to-end and exit cleanly:

```bash
up run examples/02_routing_middleware.up
up run examples/04_sse_stream.up
up run examples/05_websocket_tcp.up
up run examples/06_cancellation.up
UP_PATH=src up run examples/07_mvc_rest_openapi.up
UP_PATH=src up run examples/08_https_tls_alpn.up
UP_PATH=src up run examples/09_cors_security_csrf.up
UP_PATH=src up run examples/10_cookies_forms_uploads_compression.up
UP_PATH=src up run examples/11_auth_jwt_oauth2.up
UP_PATH=src up run examples/12_production_api_blueprint.up
```

The interactive server examples (`01`, `03`, `04 --serve`, `05 --ws`, `05 --tcp`, `08 -- --serve`, and `12 -- --serve`) print ready-to-run `curl` or `nc` commands on startup and shut down cleanly on `Ctrl+C`.
