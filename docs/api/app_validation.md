# Module `app.validation`

Source: `src/app/validation.up`

Declarative request schema validation for Path, Query, Header, and JSON Body inputs with automatic RFC 7807 `422 Unprocessable Entity` field errors and OpenAPI 3.1 schema generation.

## Classes

### `FieldRule`

```up
class FieldRule
```

Single declarative validation rule for a Path, Query, Header, or JSON Body field.

#### Fields

| Field | Declaration |
| --- | --- |
| `location` | `location: str` |
| `name` | `name: str` |
| `fieldType` | `fieldType: str` |
| `required` | `required: bool` |
| `hasMinVal` | `hasMinVal: bool` |
| `minVal` | `minVal: int` |
| `hasMaxVal` | `hasMaxVal: bool` |
| `maxVal` | `maxVal: int` |
| `hasMinLen` | `hasMinLen: bool` |
| `minLen` | `minLen: int` |
| `hasMaxLen` | `hasMaxLen: bool` |
| `maxLen` | `maxLen: int` |
| `pattern` | `pattern: str` |
| `enumValues` | `enumValues: List<str>` |
| `description` | `description: str` |

#### `init`

```up
func init(location: str, name: str, fieldType: str, required: bool)
```

Initializes a field validation rule.

| Parameter | Description |
| --- | --- |
| `location` | Parameter location (`path`, `query`, `header`, or `body`). |
| `name` | Parameter or JSON property name. |
| `fieldType` | Expected data type (`string`, `int`, `float`, `bool`, `email`, `uuid`, or `array`). |
| `required` | True when missing/empty values fail validation. |

#### `toJsonObj`

```up
func toJsonObj() -> Json
```

Serializes this field rule to a JSON object for multi-worker config transfer.

**Returns:** JSON object representation.

#### `toOpenApiSchema`

```up
func toOpenApiSchema() -> Json
```

Converts this field rule into an OpenAPI 3.1 JSON Schema object with type, format, range, length, pattern, and enum constraints.

**Returns:** OpenAPI 3.1 schema `Json` object.

### `ValidationResult`

```up
class ValidationResult
```

Outcome of validating an `HttpRequest` against a `RequestSchema`, with typed extracted values and RFC 7807 `422` builder.

#### Fields

| Field | Declaration |
| --- | --- |
| `ok` | `ok: bool` |
| `errors` | `errors: List<ProblemFieldError>` |
| `values` | `values: Map<str,str>` |

#### `init`

```up
func init()
```

Initializes a clean validation result.

#### `addError`

```up
func addError(location: str, field: str, code: str, message: str)
```

Appends a field-level validation error and marks `ok = false`.

| Parameter | Description |
| --- | --- |
| `location` | Request section (`path`, `query`, `header`, or `body`). |
| `field` | Field name. |
| `code` | Short error code (`required`, `type`, `min`, `max`, `minLength`, `maxLength`, `pattern`, `enum`, `unknown`). |
| `message` | Human-readable error message. |

#### `toProblemDetails`

```up
func toProblemDetails(instance: str, requestId: str) -> ProblemDetails
```

Converts validation failures into a standardized RFC 7807 `422 Unprocessable Entity` `ProblemDetails` object.

| Parameter | Description |
| --- | --- |
| `instance` | Request path (e.g. `req.path`). |
| `requestId` | Correlation `X-Request-Id` string. |

**Returns:** Populated `ProblemDetails` with structured `errors` array.

### `RequestSchema`

```up
class RequestSchema
```

Declarative HTTP request validation schema combining Path, Query, Header, and JSON Body rules with OpenAPI 3.1 auto-export.

#### Fields

| Field | Declaration |
| --- | --- |
| `rules` | `rules: List<FieldRule>` |
| `rejectUnknownBodyFields` | `rejectUnknownBodyFields: bool` |

#### `init`

```up
func init()
```

Initializes an empty request validation schema.

#### `strictBody`

```up
func strictBody(enabled: bool) -> RequestSchema
```

Rejects unexpected extra properties in the JSON request body when `enabled` is true.

| Parameter | Description |
| --- | --- |
| `enabled` | True to enable strict additionalProperties=false checking. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `addRule`

```up
func addRule(rule: FieldRule) -> RequestSchema
```

Appends a custom `FieldRule` to this schema.

| Parameter | Description |
| --- | --- |
| `rule` | Configured `FieldRule`. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `pathInt`

```up
func pathInt(name: str, minVal: int, maxVal: int) -> RequestSchema
```

Requires integer path parameter `name` within `[minVal, maxVal]`.

| Parameter | Description |
| --- | --- |
| `name` | Route path parameter name (e.g. `id`). |
| `minVal` | Minimum inclusive value. |
| `maxVal` | Maximum inclusive value. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `pathPattern`

```up
func pathPattern(name: str, pattern: str) -> RequestSchema
```

Requires string path parameter `name` matching regex `pattern`.

| Parameter | Description |
| --- | --- |
| `name` | Route path parameter name. |
| `pattern` | Regex pattern (e.g. `^[a-z0-9-]+$`). |

**Returns:** This `RequestSchema` for fluent chaining.

#### `queryInt`

```up
func queryInt(name: str, required: bool, minVal: int, maxVal: int) -> RequestSchema
```

Declares an integer query parameter `name` with optional requirement and `[minVal, maxVal]` bounds.

| Parameter | Description |
| --- | --- |
| `name` | Query parameter name. |
| `required` | True if mandatory. |
| `minVal` | Minimum inclusive value. |
| `maxVal` | Maximum inclusive value. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `queryEnum`

```up
func queryEnum(name: str, required: bool, allowed: List<str>) -> RequestSchema
```

Declares a string query parameter constrained to an allowed enum list.

| Parameter | Description |
| --- | --- |
| `name` | Query parameter name. |
| `required` | True if mandatory. |
| `allowed` | Allowed enum string values. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `headerRequired`

```up
func headerRequired(name: str, pattern: str) -> RequestSchema
```

Requires an HTTP request header `name` with optional regex pattern.

| Parameter | Description |
| --- | --- |
| `name` | Header name (case-insensitive). |
| `pattern` | Optional regex pattern (`""` skips pattern check). |

**Returns:** This `RequestSchema` for fluent chaining.

#### `bodyStr`

```up
func bodyStr(name: str, required: bool, minLen: int, maxLen: int, pattern: str) -> RequestSchema
```

Declares a JSON body string field with length bounds and optional pattern.

| Parameter | Description |
| --- | --- |
| `name` | JSON property name. |
| `required` | True if mandatory. |
| `minLen` | Minimum string length (`< 0` disables). |
| `maxLen` | Maximum string length (`< 0` disables). |
| `pattern` | Optional regex pattern (`""` disables). |

**Returns:** This `RequestSchema` for fluent chaining.

#### `bodyEmail`

```up
func bodyEmail(name: str, required: bool) -> RequestSchema
```

Declares a JSON body email field.

| Parameter | Description |
| --- | --- |
| `name` | JSON property name. |
| `required` | True if mandatory. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `bodyInt`

```up
func bodyInt(name: str, required: bool, minVal: int, maxVal: int) -> RequestSchema
```

Declares a JSON body integer field with `[minVal, maxVal]` range bounds.

| Parameter | Description |
| --- | --- |
| `name` | JSON property name. |
| `required` | True if mandatory. |
| `minVal` | Minimum inclusive value. |
| `maxVal` | Maximum inclusive value. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `bodyBool`

```up
func bodyBool(name: str, required: bool) -> RequestSchema
```

Declares a JSON body boolean field.

| Parameter | Description |
| --- | --- |
| `name` | JSON property name. |
| `required` | True if mandatory. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `bodyEnum`

```up
func bodyEnum(name: str, required: bool, allowed: List<str>) -> RequestSchema
```

Declares a JSON body string field constrained to an allowed enum list.

| Parameter | Description |
| --- | --- |
| `name` | JSON property name. |
| `required` | True if mandatory. |
| `allowed` | Allowed string values. |

**Returns:** This `RequestSchema` for fluent chaining.

#### `validate`

```up
func validate(req: HttpRequest) -> ValidationResult
```

Validates `req` against every configured Path, Query, Header, and JSON Body rule.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request with matched route `params`. |

**Returns:** `ValidationResult` (`ok == true` when all constraints hold).

#### `toOpenApiParameters`

```up
func toOpenApiParameters() -> Json
```

Exports all Path, Query, and Header rules as an OpenAPI 3.1 `parameters` JSON array.

**Returns:** OpenAPI 3.1 `parameters` array.

#### `toOpenApiRequestBody`

```up
func toOpenApiRequestBody() -> Json
```

Exports all JSON Body rules as an OpenAPI 3.1 `requestBody` object (or empty object if no body rules exist).

**Returns:** OpenAPI 3.1 `requestBody` JSON object.

#### `toJson`

```up
func toJson() -> str
```

Serializes this `RequestSchema` to JSON for multi-worker config transfer.

**Returns:** JSON string representation.

## Functions

### `parseFieldRuleJson`

```up
func parseFieldRuleJson(j: Json) -> FieldRule
```

Reconstructs a `FieldRule` from a JSON object created by `FieldRule.toJsonObj()`.

| Parameter | Description |
| --- | --- |
| `j` | Parsed JSON object. |

**Returns:** Reconstructed `FieldRule`.

### `parseStrictSignedInt`

```up
func parseStrictSignedInt(raw: str, okBox: List<bool>) -> int
```

Parses a signed decimal integer strictly (optional leading `-` followed only by ASCII digits `0..9`).

| Parameter | Description |
| --- | --- |
| `raw` | Input numeric string. |
| `okBox` | Single-element mutable list set to `[true]` when valid. |

**Returns:** Parsed integer value (`0` if invalid).

### `isValidEmail`

```up
func isValidEmail(raw: str) -> bool
```

Validates whether `raw` is a well-formed RFC 5322-compatible simplified email address (`local@domain.tld`).

| Parameter | Description |
| --- | --- |
| `raw` | Candidate email string. |

**Returns:** True if syntactically valid email.

### `isValidUuid`

```up
func isValidUuid(raw: str) -> bool
```

Validates whether `raw` is a canonical 36-character UUID (`xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`).

| Parameter | Description |
| --- | --- |
| `raw` | Candidate UUID string. |

**Returns:** True if valid hex UUID format.

### `matchPatternAtom`

```up
func matchPatternAtom(pat: str, pIdx: int, b: int, nextPBox: List<int>) -> bool
```

Tests whether single byte `b` matches a character class token (e.g. `[a-z0-9_-]`, `\d`, `\w`, `.`, or literal byte).

| Parameter | Description |
| --- | --- |
| `pat` | Full pattern string. |
| `pIdx` | Start index of the atom in `pat`. |
| `b` | Candidate ASCII byte from input string. |
| `nextPBox` | Single-element list receiving the pattern index immediately after this atom. |

**Returns:** True if byte `b` matches the atom.

### `matchRegexHere`

```up
func matchRegexHere(pat: str, pIdx: int, text: str, tIdx: int) -> bool
```

Recursive backtracking regex-subset matcher supporting `^`, `$`, `.`, `\d`, `\w`, `\s`, `[a-z0-9_-]`, `[^...]`, `*`, `+`, and `?`.

| Parameter | Description |
| --- | --- |
| `pat` | Pattern string. |
| `pIdx` | Current index in `pat`. |
| `text` | Input string. |
| `tIdx` | Current index in `text`. |

**Returns:** True if pattern from `pIdx` matches `text` from `tIdx`.

### `matchValidationPattern`

```up
func matchValidationPattern(pattern: str, text: str) -> bool
```

Evaluates a regex pattern (`^`, `$`, `[a-z0-9_-]`, `\d`, `\w`, `*`, `+`, `?`, `.`) against `text`.

| Parameter | Description |
| --- | --- |
| `pattern` | Regular expression pattern string. |
| `text` | Candidate string to validate. |

**Returns:** True if `text` matches `pattern`.

### `validateStringScalar`

```up
func validateStringScalar(rule: FieldRule, raw: str, out: ValidationResult)
```

Validates a string value against `rule` (type, bounds, length, enum, pattern) and records any violations into `out`.

| Parameter | Description |
| --- | --- |
| `rule` | Active `FieldRule`. |
| `raw` | Extracted raw string value. |
| `out` | Destination `ValidationResult`. |

### `validateJsonBodyRule`

```up
func validateJsonBodyRule(rule: FieldRule, bodyObj: Json, out: ValidationResult)
```

Validates a single JSON body property against `rule` and appends any errors to `out`.

| Parameter | Description |
| --- | --- |
| `rule` | Active body `FieldRule`. |
| `bodyObj` | Parsed top-level JSON object. |
| `out` | Destination `ValidationResult`. |

### `parseRequestSchemaJson`

```up
func parseRequestSchemaJson(rawJson: str) -> RequestSchema
```

Reconstructs a `RequestSchema` from a JSON string produced by `RequestSchema.toJson()`.

| Parameter | Description |
| --- | --- |
| `rawJson` | Serialized schema JSON string. |

**Returns:** Reconstructed `RequestSchema`.

