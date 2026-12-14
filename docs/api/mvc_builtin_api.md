# Module `mvc.builtin_api`

Source: `src/mvc/builtin_api.up`

Built-in annotated REST API DTOs and MVC controllers powering uplift's live `/openapi.json` and `/docs` endpoints.

## Classes

### `HealthDto`

```up
class HealthDto
```

Health check response DTO.

#### Fields

| Field | Declaration |
| --- | --- |
| `status` | `status: str` |
| `server` | `server: str` |

#### `init`

```up
func init(status: str, server: str)
```

Initializes a HealthDto instance.

| Parameter | Description |
| --- | --- |
| `status` | Service health status. |
| `server` | Server engine name. |

### `UserDto`

```up
class UserDto
```

User projection DTO returned by `/api/users/:id`.

#### Fields

| Field | Declaration |
| --- | --- |
| `id` | `id: str` |
| `name` | `name: str` |
| `format` | `format: str` |
| `ok` | `ok: bool` |

#### `init`

```up
func init(id: str, name: str, format: str, ok: bool)
```

Initializes a UserDto instance.

| Parameter | Description |
| --- | --- |
| `id` | Unique user identifier. |
| `name` | Display name. |
| `format` | Output format. |
| `ok` | Operation status flag. |

### `EchoPayloadDto`

```up
class EchoPayloadDto
```

Echo request body DTO for `POST /api/echo`.

#### Fields

| Field | Declaration |
| --- | --- |
| `message` | `message: str` |

#### `init`

```up
func init(message: str)
```

Initializes an EchoPayloadDto instance.

| Parameter | Description |
| --- | --- |
| `message` | Payload text. |

### `ErrorDto`

```up
class ErrorDto
```

Standard JSON error DTO.

#### Fields

| Field | Declaration |
| --- | --- |
| `error` | `error: str` |
| `path` | `path: str` |

#### `init`

```up
func init(error: str, path: str)
```

Initializes an ErrorDto instance.

| Parameter | Description |
| --- | --- |
| `error` | Error reason. |
| `path` | Request path. |

### `TokenRequestDto`

```up
class TokenRequestDto
```

OAuth 2.0 token request payload DTO for `POST /oauth/token`.

#### Fields

| Field | Declaration |
| --- | --- |
| `grantType` | `grantType: str` |
| `clientId` | `clientId: str` |
| `clientSecret` | `clientSecret: str` |
| `scope` | `scope: str` |

#### `init`

```up
func init(grantType: str, clientId: str, clientSecret: str, scope: str)
```

Initializes a TokenRequestDto.

### `TokenResponseDto`

```up
class TokenResponseDto
```

OAuth 2.0 token response DTO returning an HS256 JWT access token.

#### Fields

| Field | Declaration |
| --- | --- |
| `accessToken` | `accessToken: str` |
| `tokenType` | `tokenType: str` |
| `expiresIn` | `expiresIn: int` |
| `scope` | `scope: str` |

#### `init`

```up
func init(accessToken: str, tokenType: str, expiresIn: int, scope: str)
```

Initializes a TokenResponseDto.

### `AuthPrincipalDto`

```up
class AuthPrincipalDto
```

Authenticated caller identity DTO returned by `GET /api/me`.

#### Fields

| Field | Declaration |
| --- | --- |
| `sub` | `sub: str` |
| `iss` | `iss: str` |
| `scope` | `scope: str` |
| `authenticated` | `authenticated: bool` |

#### `init`

```up
func init(sub: str, iss: str, scope: str, authenticated: bool)
```

Initializes an AuthPrincipalDto.

### `McpRequestDto`

```up
class McpRequestDto
```

Model Context Protocol JSON-RPC 2.0 request envelope DTO for `POST /mcp`.

#### Fields

| Field | Declaration |
| --- | --- |
| `jsonrpc` | `jsonrpc: str` |
| `id` | `id: int` |
| `method` | `method: str` |

#### `init`

```up
func init(jsonrpc: str, id: int, method: str)
```

Initializes an McpRequestDto.

### `BuiltInSystemController`

```up
class BuiltInSystemController
```

Built-in system and REST MVC controller describing uplift's default HTTP routes for live OpenAPI 3.1 generation.

#### `health`

```up
func health() -> str
```

Returns service health metadata.

#### `listRoutes`

```up
func listRoutes() -> str
```

Lists registered routes with optional HTTP method filtering.

### `BuiltInRestController`

```up
class BuiltInRestController
```

Built-in REST API controller exposing user lookup and payload echo endpoints.

#### `apiJson`

```up
func apiJson() -> str
```

Returns a zero-copy benchmark JSON greeting.

#### `getUser`

```up
func getUser(id: str) -> str
```

Looks up a user projection by path identifier.

#### `echoBody`

```up
func echoBody(body: str) -> str
```

Echoes the raw request body back with its byte length.

#### `getMe`

```up
func getMe() -> str
```

Returns the verified JWT claims for the current Bearer token caller.

### `BuiltInAuthController`

```up
class BuiltInAuthController
```

Built-in OAuth 2.0 and JWT authentication controller.

#### `token`

```up
func token() -> str
```

Exchanges OAuth 2.0 client credentials, PKCE authorization codes, or refresh tokens for signed HS256 JWT access tokens.

#### `authorize`

```up
func authorize() -> str
```

Issues a single-use OAuth 2.0 authorization code for Authorization Code + PKCE flows.

#### `introspect`

```up
func introspect() -> str
```

Introspects an access JWT or refresh token per RFC 7662.

#### `revoke`

```up
func revoke() -> str
```

Revokes an active JWT access token or refresh token per RFC 7009.

### `BuiltInMcpController`

```up
class BuiltInMcpController
```

Built-in Model Context Protocol (MCP 2025-03-26) HTTP JSON-RPC 2.0 controller.

#### `handleMcp`

```up
func handleMcp() -> str
```

Handles MCP JSON-RPC 2.0 requests (initialize, ping, tools/list, tools/call, resources/list, resources/read, prompts/list, prompts/get).

## Functions

### `buildBuiltInOpenApiJson`

```up
func buildBuiltInOpenApiJson() -> str
```

Builds the live OpenAPI 3.1.0 JSON specification from all compiled `@controller` and `@schemaField` annotations.

**Returns:** Serialized OpenAPI 3.1.0 JSON string.

### `buildBuiltInDocsHtml`

```up
func buildBuiltInDocsHtml() -> str
```

Builds the monochrome HTML documentation explorer bound to `/openapi.json`.

**Returns:** Self-contained HTML page string.

