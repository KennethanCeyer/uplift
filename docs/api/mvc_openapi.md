# Module `mvc.openapi`

Source: `src/mvc/openapi.up`

OpenAPI 3.1.0 specification generator and interactive monochrome HTML documentation renderer driven by up `@` annotations.

## Classes

### `OpenApiGenerator`

```up
class OpenApiGenerator
```

Builds an OpenAPI 3.1.0 JSON document from compiled `@apiInfo`, `@route.group`, `@routeGroup`, `@controller`, `@apiTag`, `@apiParam`, `@apiRequestBody`, `@apiResponse`, and `@schemaField` decorators.

#### Fields

| Field | Declaration |
| --- | --- |
| `title` | `title: str` |
| `version` | `version: str` |
| `description` | `description: str` |
| `serverUrl` | `serverUrl: str` |

#### `init`

```up
func init(title: str, version: str, description: str, serverUrl: str)
```

Initializes an OpenAPI 3.1.0 generator with fallback metadata overridden by `@apiInfo` when present.

| Parameter | Description |
| --- | --- |
| `title` | API title. |
| `version` | Semantic API version string. |
| `description` | High-level API description. |
| `serverUrl` | Default base server URL (for example `http://127.0.0.1:8080`). |

#### `buildSchemas`

```up
func buildSchemas(records: list<AnnotationRecord>) -> Json
```

Builds the `components.schemas` JSON object from `@schemaField` and `@apiSchema` decorators.

| Parameter | Description |
| --- | --- |
| `records` | Parsed `AnnotationRecord` list. |

**Returns:** JSON object mapping schema names to JSON Schema 2020-12 definitions.

#### `generateJson`

```up
func generateJson(records: list<AnnotationRecord>, registry: MvcRegistry) -> str
```

Generates a complete OpenAPI 3.1.0 JSON string for all routes in `registry` and metadata in `records`.

| Parameter | Description |
| --- | --- |
| `records` | Parsed `AnnotationRecord` list. |
| `registry` | Populated `MvcRegistry`. |

**Returns:** Serialized OpenAPI 3.1.0 JSON specification.

#### `generateFromReflect`

```up
func generateFromReflect(registry: MvcRegistry) -> str
```

Generates an OpenAPI 3.1.0 JSON specification directly from compile-time `reflect.annotationsJson()`.

| Parameter | Description |
| --- | --- |
| `registry` | Populated `MvcRegistry`. |

**Returns:** Serialized OpenAPI 3.1.0 JSON string.

#### `renderDocsHtml`

```up
func renderDocsHtml(specPath: str) -> str
```

Renders a full-featured interactive monochrome OpenAPI 3.1.0 API explorer with Try-It-Out live requests, JWT/OAuth2 authorization, cURL generation, and schema inspection.

| Parameter | Description |
| --- | --- |
| `specPath` | URL path serving the OpenAPI JSON document (for example `/openapi.json`). |

**Returns:** Self-contained HTML document string.

## Functions

### `upTypeToOpenApiType`

```up
func upTypeToOpenApiType(upType: str) -> str
```

Maps an up type name (`str`, `int`, `float`, `bool`, `list<T>`) to its corresponding JSON Schema / OpenAPI 3.1 primitive type.

| Parameter | Description |
| --- | --- |
| `upType` | Declared up field type string. |

**Returns:** JSON Schema type name (`string`, `integer`, `number`, `boolean`, `array`, or `object`).

### `extractPathParamNames`

```up
func extractPathParamNames(routePath: str) -> list<str>
```

Extracts path parameter names (for example `:id` or `*filepath`) from an uplift route path.

| Parameter | Description |
| --- | --- |
| `routePath` | Route pattern such as `/api/v1/users/:id`. |

**Returns:** List of parameter names in order of appearance.

