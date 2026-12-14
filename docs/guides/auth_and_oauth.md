# Authentication: JWT and OAuth 2.0

`uplift` includes native, zero-dependency implementations of [RFC 7519](https://datatracker.ietf.org/doc/html/rfc7519) HS256 JSON Web Tokens (`src/security/jwt.up`) and [OAuth 2.0](https://datatracker.ietf.org/doc/html/rfc6749) (`src/security/oauth2.up`) built on `up`'s native `crypto` module (`hmacSha256`, `sha256`, `hexDecode`, `base64Encode`, `randomHex`, and constant-time `constEq`).

## Built-In Endpoints

Every `uplift` HTTP server exposes OAuth 2.0 and JWT inspection routes out of the box:

| Method | Path | Standard | Purpose |
| --- | --- | --- | --- |
| `GET` | `/.well-known/oauth-authorization-server` | RFC 8414 | Authorization server discovery metadata |
| `POST` | `/oauth/token` | RFC 6749 | Issues HS256 JWT access tokens (`client_credentials`, `authorization_code`, `refresh_token`) |
| `GET` | `/oauth/authorize` | RFC 6749 + RFC 7636 | Issues single-use authorization codes with optional PKCE (`S256` or `plain`) |
| `POST` | `/oauth/introspect` | RFC 7662 | Returns token active status and verified claims |
| `POST` | `/oauth/revoke` | RFC 7009 | Revokes refresh tokens or active JWT `jti` identifiers immediately |
| `GET` | `/api/me` | RFC 6750 | Protected demo endpoint requiring a valid Bearer JWT with the `read` scope |

Configure the signing key in production using `UPLIFT_JWT_SECRET`:

```bash
export UPLIFT_JWT_SECRET="$(openssl rand -hex 32)"
./uplift serve --host 127.0.0.1 --port 8080 --workers 4
```

If `UPLIFT_JWT_SECRET` is unset, `uplift` uses a development secret and registers two built-in demo clients (`uplift-demo` / `uplift-secret` for confidential `client_credentials` and `authorization_code` flows, and `uplift-spa` for public PKCE flows).

## Quick Verification with `curl`

### 1. Client Credentials Flow

Request an HS256 JWT access token using form-urlencoded or JSON credentials (HTTP Basic Auth is also accepted):

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8080/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=uplift-demo&client_secret=uplift-secret&scope=read%20write%20mcp" \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
```

Call a protected route with the Bearer token:

```bash
curl -s http://127.0.0.1:8080/api/me \
  -H "Authorization: Bearer $TOKEN"
```

### 2. Token Introspection and Revocation

```bash
# Inspect active status and claims (RFC 7662)
curl -s -X POST http://127.0.0.1:8080/oauth/introspect \
  -d "token=$TOKEN"

# Revoke the token's jti immediately (RFC 7009)
curl -s -X POST http://127.0.0.1:8080/oauth/revoke \
  -d "token=$TOKEN"

# Subsequent calls to /api/me return HTTP 401
curl -i http://127.0.0.1:8080/api/me \
  -H "Authorization: Bearer $TOKEN"
```

### 3. Authorization Code + PKCE (`S256`) and Refresh Token Rotation

```bash
# Compute a PKCE S256 challenge from a high-entropy verifier, then request a code:
curl -s "http://127.0.0.1:8080/oauth/authorize?response_type=code&client_id=uplift-spa&redirect_uri=http://127.0.0.1:8080/docs&scope=read&state=xyz&code_challenge=$CHALLENGE&code_challenge_method=S256"

# Exchange the code + code_verifier for an access_token and refresh_token:
curl -s -X POST http://127.0.0.1:8080/oauth/token \
  -d "grant_type=authorization_code&client_id=uplift-spa&redirect_uri=http://127.0.0.1:8080/docs&code=$CODE&code_verifier=$VERIFIER"

# Rotate the refresh token (previous refresh token is invalidated upon use):
curl -s -X POST http://127.0.0.1:8080/oauth/token \
  -d "grant_type=refresh_token&client_id=uplift-spa&refresh_token=$REFRESH_TOKEN"
```

## Using `JwtService` and `OAuth2Provider` in `up` Code

Sign and verify HS256 tokens directly in controllers or `@middlewareDef` guards:

```up
import JwtConfig, JwtClaims, JwtService, authenticateBearer from security.jwt
import OAuth2Provider, OAuthClient from security.oauth2

cfg = JwtConfig("your-32-byte-secret", "https://api.example.com", "my-api")
cfg.defaultTtlSec = 3600
cfg.leewaySec = 10
jwt = JwtService(cfg)

claims = JwtClaims("user:42")
claims.scope = "read write"
claims.roles.push("admin")
token = jwt.sign(claims)

res = authenticateBearer(jwt, "Bearer " + token, ["read"])
if res.ok {
    // res.claims.sub == "user:42"
}
```

Register custom OAuth 2.0 clients on an `OAuth2Provider`:

```up
provider = OAuth2Provider("https://api.example.com", jwt)

svc = OAuthClient("billing-worker", "secret-key", true)
svc.allowedGrants = ["client_credentials"]
svc.allowedScopes = ["read", "billing:write"]
provider.registerClient(svc)

spa = OAuthClient("web-app", "", false)
spa.requirePkce = true
spa.allowedGrants = ["authorization_code", "refresh_token"]
spa.allowedScopes = ["read", "write"]
spa.redirectUris = ["https://app.example.com/callback"]
provider.registerClient(spa)
```

## Security Properties

- **Constant-time signature validation:** HS256 MAC comparisons use `crypto.constEq`, preventing timing side channels.
- **Strict algorithm pinning:** Tokens declaring `alg: none` or any algorithm other than `HS256` are rejected before signature comparison.
- **Temporal and claim checks:** `exp`, `nbf`, `iss`, `aud`, and required space-delimited `scope` values are enforced on every verification call.
- **Single-use codes and rotating refresh tokens:** Authorization codes expire after one exchange, and `refresh_token` grants invalidate the consumed refresh token while issuing a fresh pair.
- **Documenting protected routes:** Annotate endpoints with `@apiSecurity("bearerAuth", scopes = "read")` so `/openapi.json` emits `security` requirements and `/docs` displays the `Auth` badge and injects the active Bearer token automatically.

## API Reference

- Module Reference: [docs/api/security_jwt.md](../api/security_jwt.md) and [docs/api/security_oauth2.md](../api/security_oauth2.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
