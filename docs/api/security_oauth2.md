# Module `security.oauth2`

Source: `src/security/oauth2.up`

RFC 6749 OAuth 2.0 authorization server with PKCE (RFC 7636), Refresh Token rotation, Introspection (RFC 7662), Revocation (RFC 7009), and Discovery Metadata (RFC 8414).

## Classes

### `OAuthClient`

```up
class OAuthClient
```

Registered OAuth 2.0 client application definition.

#### Fields

| Field | Declaration |
| --- | --- |
| `clientId` | `clientId: str` |
| `clientSecret` | `clientSecret: str` |
| `redirectUris` | `redirectUris: list<str>` |
| `allowedScopes` | `allowedScopes: list<str>` |
| `grantTypes` | `grantTypes: list<str>` |
| `confidential` | `confidential: bool` |

#### `init`

```up
func init(clientId: str, clientSecret: str, confidential: bool)
```

Initializes a registered OAuth 2.0 client.

| Parameter | Description |
| --- | --- |
| `clientId` | Public client identifier. |
| `clientSecret` | Client secret (empty for public PKCE clients). |
| `confidential` | True for confidential backend clients, false for public clients. |

#### `allowsGrant`

```up
func allowsGrant(grantType: str) -> bool
```

Checks if `grantType` is permitted for this client.

| Parameter | Description |
| --- | --- |
| `grantType` | OAuth grant type string. |

**Returns:** True if allowed.

#### `allowsRedirect`

```up
func allowsRedirect(uri: str) -> bool
```

Checks if `uri` is in this client's registered `redirectUris`.

| Parameter | Description |
| --- | --- |
| `uri` | Candidate redirect URI. |

**Returns:** True if registered.

#### `resolveScopes`

```up
func resolveScopes(requested: str) -> str
```

Filters and validates requested space-separated scopes against `allowedScopes`.

| Parameter | Description |
| --- | --- |
| `requested` | Requested scope string (defaults to all allowed scopes when empty). |

**Returns:** Validated space-separated scope string, or `""` if an unauthorized scope was requested.

### `OAuthAuthCode`

```up
class OAuthAuthCode
```

Short-lived single-use OAuth 2.0 authorization code record.

#### Fields

| Field | Declaration |
| --- | --- |
| `code` | `code: str` |
| `clientId` | `clientId: str` |
| `subject` | `subject: str` |
| `redirectUri` | `redirectUri: str` |
| `scope` | `scope: str` |
| `codeChallenge` | `codeChallenge: str` |
| `codeChallengeMethod` | `codeChallengeMethod: str` |
| `expiresAt` | `expiresAt: int` |
| `used` | `used: bool` |

#### `init`

```up
func init(code: str, clientId: str, subject: str, redirectUri: str, scope: str, codeChallenge: str, codeChallengeMethod: str, expiresAt: int)
```

Initializes an authorization code record.

### `OAuthRefreshRecord`

```up
class OAuthRefreshRecord
```

Stored OAuth 2.0 refresh token state supporting rotation and revocation.

#### Fields

| Field | Declaration |
| --- | --- |
| `token` | `token: str` |
| `clientId` | `clientId: str` |
| `subject` | `subject: str` |
| `scope` | `scope: str` |
| `expiresAt` | `expiresAt: int` |
| `revoked` | `revoked: bool` |

#### `init`

```up
func init(token: str, clientId: str, subject: str, scope: str, expiresAt: int)
```

Initializes a refresh token record.

### `OAuthAuthorizeResult`

```up
class OAuthAuthorizeResult
```

Result returned by `/oauth/authorize`.

#### Fields

| Field | Declaration |
| --- | --- |
| `ok` | `ok: bool` |
| `error` | `error: str` |
| `errorDescription` | `errorDescription: str` |
| `code` | `code: str` |
| `state` | `state: str` |
| `redirectLocation` | `redirectLocation: str` |

#### `init`

```up
func init(ok: bool, error: str, errorDescription: str)
```

Initializes an authorization endpoint result.

### `OAuthTokenResponse`

```up
class OAuthTokenResponse
```

Structured RFC 6749 `/oauth/token` response payload.

#### Fields

| Field | Declaration |
| --- | --- |
| `ok` | `ok: bool` |
| `statusCode` | `statusCode: int` |
| `error` | `error: str` |
| `errorDescription` | `errorDescription: str` |
| `accessToken` | `accessToken: str` |
| `tokenType` | `tokenType: str` |
| `expiresIn` | `expiresIn: int` |
| `refreshToken` | `refreshToken: str` |
| `scope` | `scope: str` |

#### `init`

```up
func init(ok: bool, statusCode: int, error: str, errorDescription: str)
```

Initializes an OAuth token response.

#### `toJson`

```up
func toJson() -> str
```

Serializes this token or error response as RFC 6749 JSON.

**Returns:** JSON response string.

### `OAuth2Provider`

```up
class OAuth2Provider
```

In-process OAuth 2.0 authorization server issuing HS256 JWT access tokens.

#### Fields

| Field | Declaration |
| --- | --- |
| `issuer` | `issuer: str` |
| `jwt` | `jwt: JwtService` |
| `clients` | `clients: Map<str,OAuthClient>` |
| `codes` | `codes: Map<str,OAuthAuthCode>` |
| `refreshTokens` | `refreshTokens: Map<str,OAuthRefreshRecord>` |
| `revokedJtis` | `revokedJtis: Map<str,int>` |
| `accessTtlSec` | `accessTtlSec: int` |
| `refreshTtlSec` | `refreshTtlSec: int` |
| `codeTtlSec` | `codeTtlSec: int` |

#### `init`

```up
func init(issuer: str, jwt: JwtService)
```

Initializes an OAuth2Provider backed by `jwt`.

| Parameter | Description |
| --- | --- |
| `issuer` | Authorization server base URL (for example `http://127.0.0.1:8080`). |
| `jwt` | Configured JwtService used to sign and verify Bearer JWT access tokens. |

#### `registerClient`

```up
func registerClient(client: OAuthClient)
```

Registers an OAuth 2.0 client application.

| Parameter | Description |
| --- | --- |
| `client` | Configured OAuthClient instance. |

#### `authorize`

```up
func authorize(clientId: str, redirectUri: str, scope: str, state: str, subject: str, codeChallenge: str, codeChallengeMethod: str) -> OAuthAuthorizeResult
```

Issues a single-use authorization code for Authorization Code + PKCE flows.

| Parameter | Description |
| --- | --- |
| `clientId` | Registered client ID. |
| `redirectUri` | Callback URI matching client registration. |
| `scope` | Requested space-separated scopes. |
| `state` | Opaque client CSRF state echoed back in redirect URL. |
| `subject` | Authenticated user subject identifier. |
| `codeChallenge` | Optional PKCE code challenge (required for public clients). |
| `codeChallengeMethod` | PKCE method (`S256` or `plain`). |

**Returns:** OAuthAuthorizeResult containing the issued code and redirect URL.

#### `exchangeToken`

```up
func exchangeToken(params: Map<str,str>, authHeader: str) -> OAuthTokenResponse
```

Handles RFC 6749 `/oauth/token` exchanges for `client_credentials`, `authorization_code`, and `refresh_token`.

| Parameter | Description |
| --- | --- |
| `params` | Parsed form or JSON token request parameters. |
| `authHeader` | Optional HTTP Basic Authorization header. |

**Returns:** OAuthTokenResponse with issued JWT access token or structured RFC 6749 error.

#### `verifyAccessToken`

```up
func verifyAccessToken(token: str, requiredScopes: list<str>) -> JwtVerifyResult
```

Verifies a Bearer JWT access token, enforcing signature, claims, revocation list, and scopes.

| Parameter | Description |
| --- | --- |
| `token` | Raw JWT string (or full `Bearer <token>` header). |
| `requiredScopes` | Required scope names. |

**Returns:** JwtVerifyResult indicating whether access is permitted.

#### `introspect`

```up
func introspect(token: str) -> str
```

Implements RFC 7662 token introspection (`POST /oauth/introspect`).

| Parameter | Description |
| --- | --- |
| `token` | Access JWT or refresh token to inspect. |

**Returns:** JSON introspection object (`{"active": true|false, ...}`).

#### `revoke`

```up
func revoke(token: str) -> bool
```

Implements RFC 7009 token revocation (`POST /oauth/revoke`) for both refresh tokens and JWT access tokens.

| Parameter | Description |
| --- | --- |
| `token` | Refresh token or JWT access token to revoke. |

**Returns:** True if a valid token was revoked, false otherwise.

#### `discoveryMetadataJson`

```up
func discoveryMetadataJson() -> str
```

Returns RFC 8414 OAuth 2.0 Authorization Server Metadata JSON (`/.well-known/oauth-authorization-server`).

**Returns:** Discovery metadata JSON string.

## Functions

### `oauthHexVal`

```up
func oauthHexVal(b: int) -> int
```

Converts an ASCII hex digit byte into its integer value (0..15), or `-1` if invalid.

| Parameter | Description |
| --- | --- |
| `b` | ASCII byte code. |

**Returns:** Integer 0..15 or `-1`.

### `urlDecodeForm`

```up
func urlDecodeForm(s: str) -> str
```

Percent-decodes an `application/x-www-form-urlencoded` component (`+` -> space, `%XX` -> byte).

| Parameter | Description |
| --- | --- |
| `s` | Raw URL-encoded component string. |

**Returns:** Decoded UTF-8 string.

### `parseOAuthBody`

```up
func parseOAuthBody(body: str) -> Map<str,str>
```

Parses an OAuth 2.0 request body supporting both `application/x-www-form-urlencoded` and `application/json`.

| Parameter | Description |
| --- | --- |
| `body` | Raw HTTP request body string. |

**Returns:** Key-value parameter map.

### `parseBasicAuth`

```up
func parseBasicAuth(authHeader: str) -> list<str>
```

Decodes HTTP Basic Authentication header (`Authorization: Basic base64(id:secret)`) into `[clientId, clientSecret]`.

| Parameter | Description |
| --- | --- |
| `authHeader` | Raw Authorization header value. |

**Returns:** Two-element list `[id, secret]`, or empty list when not Basic auth.

### `pkceComputeS256`

```up
func pkceComputeS256(codeVerifier: str) -> str
```

Computes an RFC 7636 PKCE `S256` code challenge (`BASE64URL(SHA256(codeVerifier))`).

| Parameter | Description |
| --- | --- |
| `codeVerifier` | Plaintext PKCE code verifier string. |

**Returns:** Base64url-encoded SHA-256 code challenge.

### `pkceVerify`

```up
func pkceVerify(codeVerifier: str, codeChallenge: str, method: str) -> bool
```

Verifies a PKCE `code_verifier` against stored `code_challenge` and `method` (`S256` or `plain`).

| Parameter | Description |
| --- | --- |
| `codeVerifier` | Client-supplied code verifier. |
| `codeChallenge` | Stored challenge from `/oauth/authorize`. |
| `method` | Challenge method (`S256` or `plain`). |

**Returns:** True if the verifier matches in constant time.

### `createDefaultOAuth2Provider`

```up
func createDefaultOAuth2Provider(issuer: str, secret: str) -> OAuth2Provider
```

Creates a pre-configured development OAuth2Provider with a demo confidential client (`uplift-demo` / `uplift-secret`) and public PKCE client (`uplift-spa`).

| Parameter | Description |
| --- | --- |
| `issuer` | Server base URL (for example `http://127.0.0.1:8080`). |
| `secret` | Signing secret for HS256 JWT tokens. |

**Returns:** Configured OAuth2Provider instance.

