# Module `app.observability`

Source: `src/app/observability.up`

HTTP request observability: microsecond latency formatting, colored developer logs, structured JSON access logs, and Prometheus `/metrics` text exposition.

## Classes

### `PrometheusMetrics`

```up
class PrometheusMetrics
```

Prometheus HTTP metrics collector tracking request counts, status classes, latency histogram buckets, active connections, and RSS memory.

#### Fields

| Field | Declaration |
| --- | --- |
| `totalRequests` | `totalRequests: int` |
| `status2xx` | `status2xx: int` |
| `status3xx` | `status3xx: int` |
| `status4xx` | `status4xx: int` |
| `status5xx` | `status5xx: int` |
| `durationSumUs` | `durationSumUs: int` |
| `bucketBoundsUs` | `bucketBoundsUs: List<int>` |
| `bucketLabels` | `bucketLabels: List<str>` |
| `bucketCounts` | `bucketCounts: List<int>` |
| `methodCounts` | `methodCounts: Map<str,int>` |
| `activeConnections` | `activeConnections: int` |
| `activeConnAtomHandle` | `activeConnAtomHandle: int` |
| `reqCountAtomHandle` | `reqCountAtomHandle: int` |

#### `init`

```up
func init()
```

Initializes a Prometheus metrics registry with standard web latency buckets (`1ms`..`2.5s` + `+Inf`).

#### `bindAtomics`

```up
func bindAtomics(activeConnHandle: int, reqCountHandle: int)
```

Attaches optional cross-worker atomic handles for active connections and total request count.

| Parameter | Description |
| --- | --- |
| `activeConnHandle` | Shared atomic handle for active sockets (`0` if single-worker/in-process). |
| `reqCountHandle` | Shared atomic handle for total requests (`0` if single-worker/in-process). |

#### `record`

```up
func record(method: str, statusCode: int, latencyUs: int)
```

Records one completed HTTP request with method, status code, and latency in microseconds.

| Parameter | Description |
| --- | --- |
| `method` | HTTP method verb. |
| `statusCode` | HTTP status code. |
| `latencyUs` | Elapsed duration in microseconds. |

#### `renderPrometheusText`

```up
func renderPrometheusText() -> str
```

Renders all collected metrics in standard Prometheus text exposition format (`version=0.0.4`).

**Returns:** Prometheus scrape payload string.

## Functions

### `formatLatencyMsImpl`

```up
func formatLatencyMsImpl(latencyUs: int) -> str
```

Formats microsecond request latency into a compact millisecond string with two decimal places (e.g. `1.25ms`).

| Parameter | Description |
| --- | --- |
| `latencyUs` | Elapsed duration in microseconds. |

**Returns:** Formatted millisecond string.

### `formatAccessLogLineImpl`

```up
func formatAccessLogLineImpl(method: str, path: str, statusCode: int, latencyUs: int, clientIp: str, requestId: str, colorize: bool) -> str
```

Formats a structured HTTP request log line with method, path, status, millisecond latency, client IP, and `X-Request-Id`.
When `colorize` is true, applies ANSI colors suited for local development terminals.

| Parameter | Description |
| --- | --- |
| `method` | HTTP request verb. |
| `path` | Request path. |
| `statusCode` | HTTP response status code. |
| `latencyUs` | Total handling latency in microseconds. |
| `clientIp` | Originating client IP address. |
| `requestId` | Request correlation identifier (`X-Request-Id`), or empty string. |
| `colorize` | True to emit ANSI color escapes for development mode. |

**Returns:** Formatted single-line access log entry.

### `formatJsonAccessLogLine`

```up
func formatJsonAccessLogLine(method: str, path: str, statusCode: int, latencyUs: int, clientIp: str, requestId: str, bytesSent: int) -> str
```

Formats a structured single-line JSON access log entry suitable for Datadog, Loki, Cloud Logging, or OpenTelemetry ingestion.

| Parameter | Description |
| --- | --- |
| `method` | HTTP method verb. |
| `path` | Request path. |
| `statusCode` | HTTP response status code. |
| `latencyUs` | Elapsed duration in microseconds. |
| `clientIp` | Resolved client IP address. |
| `requestId` | Correlation `X-Request-Id`. |
| `bytesSent` | Response body byte length. |

**Returns:** Compact JSON log object string.

### `formatUsAsSeconds`

```up
func formatUsAsSeconds(totalUs: int) -> str
```

Formats microseconds into a decimal seconds string with 6 fractional digits for Prometheus `_sum` metrics.

| Parameter | Description |
| --- | --- |
| `totalUs` | Accumulated duration in microseconds. |

**Returns:** Decimal seconds string such as `"0.012450"`.

