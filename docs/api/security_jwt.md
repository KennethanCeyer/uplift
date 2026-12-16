# Module `security.jwt`

Source: `src/security/jwt.up`

RFC 7519 JSON Web Token (JWT) HS256 signing, constant-time verification, claim validation, and Bearer authentication helpers.

## Classes

### `JwtClaims`

```up
class JwtClaims
```

Standard and custom RFC 7519 JWT claim set.

#### Fields

| Field | Declaration |
| --- | --- |
| `sub` | `sub: str` |
| `iss` | `iss: str` |
| `aud` | `aud: str` |
| `exp` | `exp: int` |
| `iat` | `iat: int` |
| `nbf` | `nbf: int` |
| `jti` | `jti: str` |
| `scope` | `scope: str` |
| `roles` | `roles: List<str>` |
| `custom` | `custom: Map<str,str>` |

#### `init`

```up
func init(sub: str)
```

Initializes a JwtClaims object for subject `sub`.

| Parameter | Description |
| --- | --- |
| `sub` | Subject identifier (user or client ID). |

#### `hasScope`

```up
func hasScope(requiredScope: str) -> bool
```

Checks whether the space-delimited `scope` claim grants `requiredScope`.

| Parameter | Description |
| --- | --- |
| `requiredScope` | Target OAuth scope name. |

**Returns:** True if granted, false otherwise.

#### `hasAllScopes`

```up
func hasAllScopes(required: List<str>) -> bool
```

Checks whether all scopes in `required` are granted by this claim set.

| Parameter | Description |
| --- | --- |
| `required` | List of required scope names. |

**Returns:** True if every scope is present.

#### `hasRole`

```up
func hasRole(role: str) -> bool
```

Checks whether `role` is present in the `roles` claim list.

| Parameter | Description |
| --- | --- |
| `role` | Role name (for example `admin`). |

**Returns:** True if the role is assigned.

#### `toJson`

```up
func toJson() -> str
```

Serializes this claim set into a compact RFC 7519 JSON payload string.

**Returns:** JSON payload string.

### `JwtVerifyResult`

```up
class JwtVerifyResult
```

Result returned by JWT signature and claim verification.

#### Fields

| Field | Declaration |
| --- | --- |
| `ok` | `ok: bool` |
| `error` | `error: str` |
| `claims` | `claims: JwtClaims` |

#### `init`

```up
func init(ok: bool, error: str, claims: JwtClaims)
```

Initializes a JwtVerifyResult.

| Parameter | Description |
| --- | --- |
| `ok` | True when token signature and claims are valid. |
| `error` | Error reason when `ok` is false. |
| `claims` | Decoded claims when `ok` is true. |

### `JwtConfig`

```up
class JwtConfig
```

Configuration for HS256 JWT signing and strict verification.

#### Fields

| Field | Declaration |
| --- | --- |
| `secret` | `secret: str` |
| `issuer` | `issuer: str` |
| `audience` | `audience: str` |
| `clockSkewSec` | `clockSkewSec: int` |
| `defaultTtlSec` | `defaultTtlSec: int` |

#### `init`

```up
func init(secret: str, issuer: str, audience: str)
```

Initializes JWT configuration.

| Parameter | Description |
| --- | --- |
| `secret` | HMAC-SHA256 signing secret key. |
| `issuer` | Expected and emitted `iss` claim (empty to skip issuer check). |
| `audience` | Expected and emitted `aud` claim (empty to skip audience check). |

### `JwtService`

```up
class JwtService
```

HS256 JWT issuer and constant-time verifier.

#### Fields

| Field | Declaration |
| --- | --- |
| `config` | `config: JwtConfig` |

#### `init`

```up
func init(config: JwtConfig)
```

Creates a JwtService bound to `config`.

| Parameter | Description |
| --- | --- |
| `config` | Signing secret, issuer, audience, and TTL settings. |

#### `sign`

```up
func sign(claims: JwtClaims) -> str
```

Signs `claims` into an RFC 7519 HS256 compact JWT string (`header.payload.signature`).

| Parameter | Description |
| --- | --- |
| `claims` | Claim set to encode and sign. |

**Returns:** Compact JWT string.

#### `signAt`

```up
func signAt(claims: JwtClaims, nowSec: int) -> str
```

Signs `claims` using explicit epoch timestamp `nowSec` for deterministic tests.

| Parameter | Description |
| --- | --- |
| `claims` | Claim set to encode and sign. |
| `nowSec` | Current Unix epoch timestamp in seconds. |

**Returns:** Compact JWT string.

#### `verify`

```up
func verify(token: str) -> JwtVerifyResult
```

Verifies compact JWT signature, algorithm header, expiry, not-before, issuer, and audience.

| Parameter | Description |
| --- | --- |
| `token` | Compact JWT string. |

**Returns:** JwtVerifyResult containing parsed claims or failure reason.

#### `verifyAt`

```up
func verifyAt(token: str, nowSec: int) -> JwtVerifyResult
```

Verifies a compact JWT at explicit Unix epoch timestamp `nowSec`.

| Parameter | Description |
| --- | --- |
| `token` | Compact JWT string. |
| `nowSec` | Evaluation timestamp in seconds. |

**Returns:** JwtVerifyResult containing parsed claims or failure reason.

## Functions

### `base64UrlEncode`

```up
func base64UrlEncode(raw: str) -> str
```

Encodes a raw string into unpadded URL-safe Base64 (RFC 4648 Section 5).

| Parameter | Description |
| --- | --- |
| `raw` | Input bytes as string. |

**Returns:** Base64url string without trailing `=` padding.

### `base64UrlDecode`

```up
func base64UrlDecode(b64u: str) -> str
```

Decodes an unpadded or padded URL-safe Base64 string back to raw bytes.

| Parameter | Description |
| --- | --- |
| `b64u` | Base64url encoded string. |

**Returns:** Decoded byte string.

### `jwtHexNibble`

```up
func jwtHexNibble(b: int) -> int
```

Converts an ASCII hex digit byte into its integer value (0..15).

| Parameter | Description |
| --- | --- |
| `b` | ASCII byte code. |

**Returns:** Integer 0..15, or 0 for non-hex characters.

### `base64UrlEncodeHex`

```up
func base64UrlEncodeHex(hexStr: str) -> str
```

Binary-safe unpadded Base64url encoding directly from a lowercase/uppercase hex string.
Preserves embedded `0x00` bytes without C-string NUL truncation (RFC 4648 Section 5).

| Parameter | Description |
| --- | --- |
| `hexStr` | Even-length hexadecimal byte string. |

**Returns:** Unpadded Base64url string.

### `jwtClaimsFromJson`

```up
func jwtClaimsFromJson(rawJson: str) -> JwtClaims?
```

Parses a JSON payload string into a `JwtClaims` object.

| Parameter | Description |
| --- | --- |
| `rawJson` | Decoded JWT payload JSON string. |

**Returns:** Populated `JwtClaims`, or `nil` if the JSON is invalid.

### `extractBearerToken`

```up
func extractBearerToken(authHeader: str) -> str
```

Extracts the raw token from an HTTP `Authorization: Bearer <token>` header.

| Parameter | Description |
| --- | --- |
| `authHeader` | Raw HTTP Authorization header value. |

**Returns:** Extracted token string, or empty string if absent or not a Bearer scheme.

### `authenticateBearer`

```up
func authenticateBearer(jwt: JwtService, authHeader: str, requiredScopes: List<str>) -> JwtVerifyResult
```

Validates an HTTP `Authorization: Bearer <jwt>` header and enforces optional required scopes.

| Parameter | Description |
| --- | --- |
| `jwt` | Configured JwtService instance. |
| `authHeader` | Raw HTTP Authorization header value. |
| `requiredScopes` | List of scopes required for the endpoint (empty for any valid token). |

**Returns:** JwtVerifyResult indicating authorization outcome.

