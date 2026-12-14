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

## Functions

### `buildBuiltInOpenApiJson`

```up
func buildBuiltInOpenApiJson() -> str
```

Builds the live OpenAPI 3.1.0 JSON specification from all compiled `@Controller` and `@SchemaField` annotations.

**Returns:** Serialized OpenAPI 3.1.0 JSON string.

### `buildBuiltInDocsHtml`

```up
func buildBuiltInDocsHtml() -> str
```

Builds the monochrome HTML documentation explorer bound to `/openapi.json`.

**Returns:** Self-contained HTML page string.

