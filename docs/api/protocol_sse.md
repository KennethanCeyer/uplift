# Module `protocol.sse`

Source: `src/protocol/sse.up`

Server-Sent Events (SSE) protocol implementation featuring stackful side coroutine event generators, Last-Event-ID replay, heartbeat frames, and cooperative cancellation.

## Classes

### `SseEvent`

```up
class SseEvent
```

Single WHATWG Server-Sent Event record with optional ID, event type, retry interval, and multi-line data payload.

#### Fields

| Field | Declaration |
| --- | --- |
| `id` | `id: str` |
| `eventType` | `eventType: str` |
| `data` | `data: str` |
| `retryMs` | `retryMs: int` |

#### `init`

```up
func init(id: str, eventType: str, data: str, retryMs: int)
```

Initializes an SSE event record.

| Parameter | Description |
| --- | --- |
| `id` | Optional event identifier for `Last-Event-ID` resumption. |
| `eventType` | Optional named event type (empty for default `message` event). |
| `data` | Event payload text (newlines automatically split into multiple `data:` lines). |
| `retryMs` | Reconnection delay hint in milliseconds, or `<= 0` to omit. |

#### `encode`

```up
func encode() -> str
```

Encodes this event into an RFC/WHATWG wire-compliant SSE frame ending in `\n\n`.

**Returns:** Wire-formatted SSE text block.

**Example:**

```up
frame = SseEvent("1", "update", "hello", 3000).encode()
```

### `SseStream`

```up
class SseStream
```

RAII single-client Server-Sent Events stream writer supporting structured JSON/Map events, auto-incrementing IDs, heartbeats, and `with` cleanup.

#### Fields

| Field | Declaration |
| --- | --- |
| `fd` | `fd: int` |
| `owned` | `owned: bool` |
| `closed` | `closed: bool` |
| `nextId` | `nextId: int` |

#### `init`

```up
func init(fd: int, owned: bool)
```

Initializes an SSE stream over `fd` (prefer `openSseStream` to transmit HTTP 200 SSE headers automatically).

| Parameter | Description |
| --- | --- |
| `fd` | Connected client TCP socket descriptor. |
| `owned` | True when `close()` should close `fd`. |

#### `isOpen`

```up
func isOpen() -> bool
```

Returns true if the stream is open and the remote peer has not closed the socket.

**Returns:** True while writable.

#### `sendWithId`

```up
func sendWithId(id: str, eventType: str, data: str) -> bool
```

Sends an SSE event with an explicit ID, event type, and payload string.

| Parameter | Description |
| --- | --- |
| `id` | Event ID string (or empty to omit). |
| `eventType` | Named SSE event type. |
| `data` | Event payload text. |

**Returns:** True on successful write.

#### `send`

```up
func send(eventType: str, data: str) -> bool
```

Sends an SSE event using an auto-incrementing sequence ID.

| Parameter | Description |
| --- | --- |
| `eventType` | Named SSE event type. |
| `data` | Event payload text. |

**Returns:** True on successful write.

#### `sendJson`

```up
func sendJson(eventType: str, val: Json) -> bool
```

Serializes a `Json` value and writes it as a named SSE event with auto-incrementing ID.

| Parameter | Description |
| --- | --- |
| `eventType` | Named SSE event type. |
| `val` | Structured `Json` payload. |

**Returns:** True on successful write.

#### `sendMap`

```up
func sendMap(eventType: str, fields: Map<str,str>) -> bool
```

Encodes a `Map<str, str>` as JSON and writes it as a named SSE event with auto-incrementing ID.

| Parameter | Description |
| --- | --- |
| `eventType` | Named SSE event type. |
| `fields` | String key-value map. |

**Returns:** True on successful write.

#### `sendRetry`

```up
func sendRetry(retryMs: int) -> bool
```

Sends a reconnection delay directive (`retry: <ms>\n\n`) to the EventSource client.

| Parameter | Description |
| --- | --- |
| `retryMs` | Client reconnect interval in milliseconds. |

**Returns:** True on successful write.

#### `heartbeat`

```up
func heartbeat() -> bool
```

Sends a comment-only `: heartbeat` keep-alive frame to prevent proxy idle timeouts.

**Returns:** True on successful write.

#### `close`

```up
func close()
```

Closes this SSE stream (and closes `fd` when `owned` is true) idempotently (enables `with openSseStream(fd, "") as s { ... }`).

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring owned SSE descriptors are never leaked.

### `SseBroker`

```up
class SseBroker
```

In-memory SSE topic broker supporting global and per-topic channels, `Last-Event-ID` replay history, structured JSON/Map events, dead-peer pruning, and RAII `with` lifecycle.

#### Fields

| Field | Declaration |
| --- | --- |
| `maxHistory` | `maxHistory: int` |
| `nextSeq` | `nextSeq: int` |
| `historyIds` | `historyIds: list<int>` |
| `historyFrames` | `historyFrames: list<str>` |
| `subscriberFds` | `subscriberFds: list<int>` |
| `topicSubs` | `topicSubs: Map<str,list<int>>` |
| `topicHistIds` | `topicHistIds: Map<str,list<int>>` |
| `topicHistFrames` | `topicHistFrames: Map<str,list<str>>` |

#### `init`

```up
func init(maxHistory: int)
```

Initializes an SSE pub/sub broker with bounded replay history.

| Parameter | Description |
| --- | --- |
| `maxHistory` | Maximum number of recent events retained per stream for `Last-Event-ID` catch-up. |

#### `subscribe`

```up
func subscribe(fd: int, lastEventId: int) -> int
```

Registers a client socket as an active global SSE subscriber and replays any missed events after `lastEventId`.

| Parameter | Description |
| --- | --- |
| `fd` | Client TCP socket file descriptor. |
| `lastEventId` | Last received event ID from `Last-Event-ID` header, or `0` for none. |

**Returns:** Number of replayed historical events delivered immediately, or `-1` on header write error.

#### `joinTopicRaw`

```up
func joinTopicRaw(topic: str, fd: int, lastEventId: int) -> int
```

Registers a client socket on a named topic without writing HTTP headers (for joining additional topics on an already-upgraded SSE stream) and replays missed topic events after `lastEventId`.

| Parameter | Description |
| --- | --- |
| `topic` | Logical topic or channel name (e.g. `"orders"`, `"room:general"`). |
| `fd` | Client TCP socket file descriptor. |
| `lastEventId` | Last received event ID from `Last-Event-ID`, or `0`. |

**Returns:** Number of replayed historical events delivered immediately.

#### `joinTopic`

```up
func joinTopic(topic: str, fd: int, lastEventId: int) -> int
```

Writes HTTP/1.1 SSE response headers to `fd`, subscribes it to `topic`, and replays missed topic events after `lastEventId`.

| Parameter | Description |
| --- | --- |
| `topic` | Logical topic or channel name. |
| `fd` | Client TCP socket file descriptor. |
| `lastEventId` | Last received event ID from `Last-Event-ID`, or `0`. |

**Returns:** Number of replayed events delivered, or `-1` on header write error.

#### `leaveTopic`

```up
func leaveTopic(topic: str, fd: int) -> bool
```

Removes `fd` from a specific topic and prunes the topic list when empty.

| Parameter | Description |
| --- | --- |
| `topic` | Target topic name. |
| `fd` | Client socket descriptor. |

**Returns:** True if `fd` was removed from `topic`.

#### `unsubscribe`

```up
func unsubscribe(fd: int)
```

Unsubscribes `fd` from both the global stream and every joined topic (safe inside `out { broker.unsubscribe(fd) }`).

| Parameter | Description |
| --- | --- |
| `fd` | Client socket descriptor to remove. |

#### `publish`

```up
func publish(eventType: str, data: str) -> int
```

Publishes a new SSE event to global replay history and broadcasts it to every global subscriber, pruning closed sockets.

| Parameter | Description |
| --- | --- |
| `eventType` | Named SSE event type. |
| `data` | Event payload text. |

**Returns:** Number of active subscribers that received the broadcast.

#### `publishJson`

```up
func publishJson(eventType: str, val: Json) -> int
```

Serializes a `Json` value and broadcasts it to all global SSE subscribers.

| Parameter | Description |
| --- | --- |
| `eventType` | Named SSE event type. |
| `val` | Structured `Json` payload. |

**Returns:** Number of active subscribers delivered.

#### `publishMap`

```up
func publishMap(eventType: str, fields: Map<str,str>) -> int
```

Encodes a `Map<str, str>` as JSON and broadcasts it to all global SSE subscribers.

| Parameter | Description |
| --- | --- |
| `eventType` | Named SSE event type. |
| `fields` | String key-value map. |

**Returns:** Number of active subscribers delivered.

#### `publishTopic`

```up
func publishTopic(topic: str, eventType: str, data: str) -> int
```

Publishes an SSE event scoped to `topic`, retaining bounded per-topic replay history and pruning disconnected peers.

| Parameter | Description |
| --- | --- |
| `topic` | Target topic name. |
| `eventType` | Named SSE event type. |
| `data` | Event payload text. |

**Returns:** Number of active topic subscribers delivered.

#### `publishTopicJson`

```up
func publishTopicJson(topic: str, eventType: str, val: Json) -> int
```

Serializes a `Json` value and publishes it to `topic`.

| Parameter | Description |
| --- | --- |
| `topic` | Target topic name. |
| `eventType` | Named SSE event type. |
| `val` | Structured `Json` payload. |

**Returns:** Number of active topic subscribers delivered.

#### `publishTopicMap`

```up
func publishTopicMap(topic: str, eventType: str, fields: Map<str,str>) -> int
```

Encodes a `Map<str, str>` as JSON and publishes it to `topic`.

| Parameter | Description |
| --- | --- |
| `topic` | Target topic name. |
| `eventType` | Named SSE event type. |
| `fields` | String key-value map. |

**Returns:** Number of active topic subscribers delivered.

#### `subscriberCount`

```up
func subscriberCount() -> int
```

Returns the current count of connected global subscribers.

**Returns:** Active global subscriber count.

#### `topicSubscriberCount`

```up
func topicSubscriberCount(topic: str) -> int
```

Returns the current count of connected subscribers in `topic`.

| Parameter | Description |
| --- | --- |
| `topic` | Topic name. |

**Returns:** Active subscriber count for `topic`.

#### `broadcastHeartbeat`

```up
func broadcastHeartbeat() -> int
```

Sends a keep-alive heartbeat comment to every active global and topic subscriber and prunes dead connections.

**Returns:** Count of global subscribers still alive after heartbeat.

#### `close`

```up
func close()
```

Clears all subscriber lists and replay histories idempotently (enables `with SseBroker(64) as broker { ... }`).

## Side Coroutines

### `sseEventGenerator`

```up
side func sseEventGenerator(topic: str, count: int, startId: int) -> str
```

Cooperative stackful side coroutine yielding a bounded sequence of SSE frames without buffering the stream in memory.

| Parameter | Description |
| --- | --- |
| `topic` | Event type name attached to each yielded frame. |
| `count` | Total number of events to generate. |
| `startId` | First numeric event ID (supports `Last-Event-ID` resumption). |

**Returns:** Empty string once all events have been yielded.

**Example:**

```up
stream = side sseEventGenerator("tick", 5, 1)
```

### `chunkedPayloadGenerator`

```up
side func chunkedPayloadGenerator(payload: str, chunkSize: int) -> str
```

Cooperative stackful side coroutine yielding HTTP/1.1 chunked frames from a payload buffer.

| Parameter | Description |
| --- | --- |
| `payload` | Source payload string. |
| `chunkSize` | Maximum bytes per yielded chunk. |

**Returns:** Final zero-length HTTP chunk terminator.

## Functions

### `sseResponseHeaders`

```up
func sseResponseHeaders(extraHeaders: str) -> str
```

Returns the standard HTTP/1.1 response header block for an SSE event stream.

| Parameter | Description |
| --- | --- |
| `extraHeaders` | Optional extra headers each terminated with `\r\n`. |

**Returns:** Wire-ready SSE HTTP/1.1 response header block.

### `sseHeartbeatFrame`

```up
func sseHeartbeatFrame() -> str
```

Returns a comment-only SSE keep-alive heartbeat frame (`: heartbeat\n\n`).

**Returns:** SSE heartbeat frame string.

### `parseLastEventId`

```up
func parseLastEventId(headerVal: str) -> int
```

Parses a client `Last-Event-ID` HTTP header value into a positive sequence number, or `0` when absent or invalid.

| Parameter | Description |
| --- | --- |
| `headerVal` | Raw `Last-Event-ID` header value. |

**Returns:** Parsed positive event ID, or `0`.

### `sseJsonEvent`

```up
func sseJsonEvent(id: str, eventType: str, fields: Map<str,str>) -> SseEvent
```

Builds an `SseEvent` whose `data` field is a deterministic JSON object encoded from `fields`.

| Parameter | Description |
| --- | --- |
| `id` | Optional event identifier for `Last-Event-ID` resumption. |
| `eventType` | Named SSE event type. |
| `fields` | String key-value map serialized as JSON. |

**Returns:** Populated `SseEvent`.

### `openSseStream`

```up
func openSseStream(fd: int, extraHeaders: str) -> SseStream
```

Writes HTTP/1.1 `text/event-stream` response headers to `fd` and returns an RAII `SseStream` owning `fd`.

| Parameter | Description |
| --- | --- |
| `fd` | Connected client TCP socket descriptor. |
| `extraHeaders` | Optional additional response headers terminated with `\r\n`. |

**Returns:** Open `SseStream` (check `isOpen()` if header write failed).

### `pumpSseSideStream`

```up
func pumpSseSideStream(fd: int, gen: side<str>, cancelHandle: int) -> int
```

Streams every frame produced by a `side<str>` SSE generator to `fd` while enforcing cooperative cancellation and coalescing ready frames via vectored `writev2Fd`.

| Parameter | Description |
| --- | --- |
| `fd` | Client TCP socket file descriptor. |
| `gen` | Cooperative stackful side coroutine producing SSE frames. |
| `cancelHandle` | Optional native cancellation token handle, or `0`. |

**Returns:** Number of SSE frames written before completion or cancellation.

