# Module `mvc.openapi`

Source: `src/mvc/openapi.up`

OpenAPI 3.1.0 specification generator and interactive monochrome HTML documentation renderer driven by up `@` annotations and declarative `RequestSchema` definitions.

## Classes

### `OpenApiGenerator`

```up
class OpenApiGenerator
```

Builds an OpenAPI 3.1.0 JSON document from compiled decorators and registered `RequestSchema` definitions.

#### Fields

| Field | Declaration |
| --- | --- |
| `title` | `title: str` |
| `version` | `version: str` |
| `description` | `description: str` |
| `serverUrl` | `serverUrl: str` |
| `extraServerUrls` | `extraServerUrls: List<str>` |
| `extraServerDescs` | `extraServerDescs: List<str>` |
| `contactName` | `contactName: str` |
| `contactUrl` | `contactUrl: str` |
| `contactEmail` | `contactEmail: str` |
| `licenseName` | `licenseName: str` |
| `licenseIdentifier` | `licenseIdentifier: str` |
| `routeSchemas` | `routeSchemas: Map<str,RequestSchema>` |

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

#### `registerRouteSchema`

```up
func registerRouteSchema(method: str, routePath: str, schema: RequestSchema) -> OpenApiGenerator
```

Attaches a declarative `RequestSchema` to `METHOD routePath` so its parameter, body, and `422` schemas auto-populate OpenAPI 3.1 output.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP method verb (e.g. `POST`). |
| `routePath` | Uplift route path (e.g. `/api/users/:id`). |
| `schema` | Declarative `RequestSchema`. |

**Returns:** This `OpenApiGenerator` for fluent chaining.

#### `addServer`

```up
func addServer(url: str, description: str) -> OpenApiGenerator
```

Appends an additional server entry to the generated OpenAPI 3.1.0 `servers` array.

| Parameter | Description |
| --- | --- |
| `url` | Server base URL (e.g. `https://api.example.com`). |
| `description` | Optional environment description (e.g. `Production`). |

**Returns:** This `OpenApiGenerator` for fluent chaining.

#### `withContact`

```up
func withContact(name: str, url: str, email: str) -> OpenApiGenerator
```

Configures the OpenAPI 3.1.0 `info.contact` metadata object.

| Parameter | Description |
| --- | --- |
| `name` | Contact name or team. |
| `url` | Contact URL, or empty to omit. |
| `email` | Contact email address, or empty to omit. |

**Returns:** This `OpenApiGenerator` for fluent chaining.

#### `withLicense`

```up
func withLicense(name: str, identifier: str) -> OpenApiGenerator
```

Configures the OpenAPI 3.1.0 `info.license` metadata object with optional SPDX `identifier`.

| Parameter | Description |
| --- | --- |
| `name` | Human-readable license name (e.g. `Apache 2.0`). |
| `identifier` | Optional SPDX license identifier (e.g. `Apache-2.0`). |

**Returns:** This `OpenApiGenerator` for fluent chaining.

#### `buildSchemas`

```up
func buildSchemas(records: List<AnnotationRecord>) -> Json
```

Builds the `components.schemas` JSON object from `@schemaField` and `@apiSchema` decorators.

| Parameter | Description |
| --- | --- |
| `records` | Parsed `AnnotationRecord` list. |

**Returns:** JSON object mapping schema names to JSON Schema 2020-12 definitions.

#### `generateJson`

```up
func generateJson(records: List<AnnotationRecord>, registry: MvcRegistry) -> str
```

Generates a complete OpenAPI 3.1.0 JSON string for all routes in `registry`, metadata in `records`, and registered `RequestSchema` definitions.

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

Maps an up type name (`str`, `int`, `float`, `bool`, `List<T>`) to its corresponding JSON Schema / OpenAPI 3.1 primitive type.

| Parameter | Description |
| --- | --- |
| `upType` | Declared up field type string. |

**Returns:** JSON Schema type name (`string`, `integer`, `number`, `boolean`, `array`, or `object`).

### `extractPathParamNames`

```up
func extractPathParamNames(routePath: str) -> List<str>
```

Extracts path parameter names (for example `:id` or `*filepath`) from an uplift route path.

| Parameter | Description |
| --- | --- |
| `routePath` | Route pattern such as `/api/v1/users/:id`. |

**Returns:** List of parameter names in order of appearance.

