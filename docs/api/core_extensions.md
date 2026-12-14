# Module `core.extensions`

Source: `src/core/extensions.up`

Idiomatic up type receiver extensions and declarative upquery helpers for routes, strings, spans, and request telemetry.

## Type Receiver Extensions

### `str.normalizePath`

```up
func str.normalizePath() -> str
```

Strips trailing slashes from a URL path while preserving root `/`.

**Returns:** Normalized URL path string.

**Example:**

```up
p = "/api/v1/users/".normalizePath()
```

### `str.eqIgnoreAsciiCase`

```up
func str.eqIgnoreAsciiCase(other: str) -> bool
```

Performs zero-copy ASCII lowercase comparison between two header names without heap allocation.

| Parameter | Description |
| --- | --- |
| `other` | Target string to compare case-insensitively. |

**Returns:** True when both strings match ignoring ASCII letter case.

### `str.jsonEscape`

```up
func str.jsonEscape() -> str
```

Escapes a string for safe embedding inside a JSON string literal.

**Returns:** JSON-escaped string content without surrounding quotes.

### `StrSpan.trimAscii`

```up
func StrSpan.trimAscii() -> str
```

Trims leading and trailing ASCII spaces and tabs from a StrSpan and materializes a trimmed string.

**Returns:** Trimmed string value.

### `StrSpan.eqIgnoreCase`

```up
func StrSpan.eqIgnoreCase(target: str) -> bool
```

Compares a zero-copy StrSpan against a string ignoring ASCII case with zero heap allocations.

| Parameter | Description |
| --- | --- |
| `target` | Expected string value. |

**Returns:** True if the span equals `target` case-insensitively.

### `List<RouteMeta>.byMethod`

```up
func List<RouteMeta>.byMethod(method: str) -> List<RouteMeta>
```

Queries all routes matching a specific HTTP method ordered by descending priority using upquery.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP method verb such as `GET`. |

**Returns:** Filtered and priority-sorted list of RouteMeta entries.

### `List<RouteMeta>.patternsByTag`

```up
func List<RouteMeta>.patternsByTag(tag: str) -> List<str>
```

Queries all route patterns belonging to a documentation tag using upquery.

| Parameter | Description |
| --- | --- |
| `tag` | Route group tag name. |

**Returns:** Sorted list of matching route pattern strings.

### `List<RequestRecord>.slowest`

```up
func List<RequestRecord>.slowest(minLatencyUs: int, limit: int) -> List<RequestRecord>
```

Queries the slowest requests exceeding a latency threshold using upquery.

| Parameter | Description |
| --- | --- |
| `minLatencyUs` | Minimum latency filter in microseconds. |
| `limit` | Maximum number of slowest records to return. |

**Returns:** Top slowest RequestRecord entries ordered by descending latency.

### `List<RequestRecord>.errorPaths`

```up
func List<RequestRecord>.errorPaths() -> List<str>
```

Queries error request paths (HTTP status >= 400) using upquery.

**Returns:** List of request paths that resulted in 4xx or 5xx responses.

## Functions

### `countSlowOrCancelled`

```up
func countSlowOrCancelled(records: List<RequestRecord>, thresholdUs: int) -> int
```

Counts requests that exceeded a latency threshold or were cancelled using upquery.

| Parameter | Description |
| --- | --- |
| `records` | Completed request records. |
| `thresholdUs` | Latency threshold in microseconds. |

**Returns:** Number of slow or cancelled requests.

