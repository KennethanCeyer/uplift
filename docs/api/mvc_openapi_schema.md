# Module `mvc.openapi_schema`

Source: `src/mvc/openapi_schema.up`

OpenAPI 3.1.0 schema, operation, parameter, response, and security-scheme JSON builders with declarative `RequestSchema` integration.

## Classes

### `OpenApiAnnotationIndex`

```up
class OpenApiAnnotationIndex
```

Indexed OpenAPI metadata extracted from compile-time `@` annotations prior to path-item assembly.

#### Fields

| Field | Declaration |
| --- | --- |
| `title` | `title: str` |
| `version` | `version: str` |
| `description` | `description: str` |
| `serverUrl` | `serverUrl: str` |
| `tagDescs` | `tagDescs: Map<str,str>` |
| `tagOrder` | `tagOrder: List<str>` |
| `paramsByMethod` | `paramsByMethod: Map<str,List<AnnotationRecord>>` |
| `reqBodyByMethod` | `reqBodyByMethod: Map<str,AnnotationRecord>` |
| `respsByMethod` | `respsByMethod: Map<str,List<AnnotationRecord>>` |
| `secByMethod` | `secByMethod: Map<str,List<AnnotationRecord>>` |
| `secByClass` | `secByClass: Map<str,List<AnnotationRecord>>` |

#### `init`

```up
func init(title: str, version: str, description: str, serverUrl: str)
```

Initializes an empty annotation index seeded with fallback API info.

| Parameter | Description |
| --- | --- |
| `title` | Default API title. |
| `version` | Default API version. |
| `description` | Default API description. |
| `serverUrl` | Default server URL. |

## Functions

### `mapUpTypeToOpenApiType`

```up
func mapUpTypeToOpenApiType(upType: str) -> str
```

Maps an up type name (`str`, `int`, `float`, `bool`, `List<T>`) to its corresponding JSON Schema / OpenAPI 3.1 primitive type.

| Parameter | Description |
| --- | --- |
| `upType` | Declared up field type string. |

**Returns:** JSON Schema type name (`string`, `integer`, `number`, `boolean`, `array`, or `object`).

### `extractRoutePathParamNames`

```up
func extractRoutePathParamNames(routePath: str) -> List<str>
```

Extracts path parameter names (for example `:id` or `*filepath`) from an uplift route path.

| Parameter | Description |
| --- | --- |
| `routePath` | Route pattern such as `/api/v1/users/:id`. |

**Returns:** List of parameter names in order of appearance.

### `indexOpenApiAnnotations`

```up
func indexOpenApiAnnotations(records: List<AnnotationRecord>, title: str, version: str, description: str, serverUrl: str) -> OpenApiAnnotationIndex
```

Indexes `@apiInfo`, `@apiTag`, `@apiParam`, `@apiRequestBody`, `@apiResponse`, and `@apiSecurity` records.

| Parameter | Description |
| --- | --- |
| `records` | Parsed `AnnotationRecord` list. |
| `title` | Fallback API title. |
| `version` | Fallback API version. |
| `description` | Fallback API description. |
| `serverUrl` | Fallback server URL. |

**Returns:** Populated `OpenApiAnnotationIndex`.

### `buildOpenApiSchemasFromRecords`

```up
func buildOpenApiSchemasFromRecords(records: List<AnnotationRecord>) -> Json
```

Builds the `components.schemas` JSON object from `@schemaField` and `@apiSchema` decorators.

| Parameter | Description |
| --- | --- |
| `records` | Parsed `AnnotationRecord` list. |

**Returns:** JSON object mapping schema names to JSON Schema 2020-12 definitions.

### `buildOpenApiOpParams`

```up
func buildOpenApiOpParams(rt: MvcRouteSpec, mk: str, idx: OpenApiAnnotationIndex, routeSchema: RequestSchema?) -> Json
```

Builds the OpenAPI 3.1 `parameters` array for a single route from `@apiParam`, optional `RequestSchema`, and undeclared `:param` segments.

| Parameter | Description |
| --- | --- |
| `rt` | Matched `MvcRouteSpec`. |
| `mk` | Annotation method key. |
| `idx` | Indexed OpenAPI annotations. |
| `routeSchema` | Optional declarative `RequestSchema` bound to this route. |

**Returns:** JSON array of parameter objects.

### `buildOpenApiOpResponses`

```up
func buildOpenApiOpResponses(mk: str, idx: OpenApiAnnotationIndex, hasValidationSchema: bool) -> Json
```

Builds the OpenAPI 3.1 `responses` object for a single route, appending an automatic RFC 7807 `422` response when a `RequestSchema` is attached.

| Parameter | Description |
| --- | --- |
| `mk` | Annotation method key. |
| `idx` | Indexed OpenAPI annotations. |
| `hasValidationSchema` | True when a declarative `RequestSchema` guards this route. |

**Returns:** OpenAPI 3.1 `responses` JSON object.

### `buildOpenApiOperation`

```up
func buildOpenApiOperation(rt: MvcRouteSpec, oaPath: str, idx: OpenApiAnnotationIndex, routeSchema: RequestSchema?) -> Json
```

Builds a complete OpenAPI 3.1 Operation object for a single `MvcRouteSpec`, merging decorator metadata and optional `RequestSchema`.

| Parameter | Description |
| --- | --- |
| `rt` | Route specification from `MvcRegistry`. |
| `oaPath` | OpenAPI `{param}` path template. |
| `idx` | Indexed OpenAPI annotations. |
| `routeSchema` | Optional declarative `RequestSchema` attached to `METHOD PATH`. |

**Returns:** OpenAPI 3.1 Operation JSON object.

### `buildOpenApiSecuritySchemes`

```up
func buildOpenApiSecuritySchemes() -> Json
```

Builds the standard `components.securitySchemes` block (JWT Bearer + OAuth 2.0 Client Credentials / Auth Code + PKCE).

**Returns:** OpenAPI 3.1 `securitySchemes` JSON object.

