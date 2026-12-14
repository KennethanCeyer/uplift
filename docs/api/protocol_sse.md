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

### `SseBroker`

```up
class SseBroker
```

In-memory SSE topic broker supporting multiple subscribers, replay history for `Last-Event-ID`, and automatic dead-peer eviction.

#### Fields

| Field | Declaration |
| --- | --- |
| `maxHistory` | `maxHistory: int` |
| `nextSeq` | `nextSeq: int` |
| `historyIds` | `historyIds: list<int>` |
| `historyFrames` | `historyFrames: list<str>` |
| `subscriberFds` | `subscriberFds: list<int>` |

#### `init`

```up
func init(maxHistory: int)
```

Initializes an SSE pub/sub broker with bounded replay history.

| Parameter | Description |
| --- | --- |
| `maxHistory` | Maximum number of recent events retained for `Last-Event-ID` catch-up. |

#### `subscribe`

```up
func subscribe(fd: int, lastEventId: int) -> int
```

Registers a client socket as an active SSE subscriber and replays any missed events after `lastEventId`.

| Parameter | Description |
| --- | --- |
| `fd` | Client TCP socket file descriptor. |
| `lastEventId` | Last received event ID from `Last-Event-ID` header, or `0` for none. |

**Returns:** Number of replayed historical events delivered immediately.

#### `publish`

```up
func publish(eventType: str, data: str) -> int
```

Publishes a new SSE event to replay history and broadcasts it to every connected subscriber, pruning closed sockets.

| Parameter | Description |
| --- | --- |
| `eventType` | Named SSE event type. |
| `data` | Event payload text. |

**Returns:** Number of active subscribers that received the broadcast.

#### `subscriberCount`

```up
func subscriberCount() -> int
```

Returns the current count of connected subscribers.

**Returns:** Active subscriber count.

#### `broadcastHeartbeat`

```up
func broadcastHeartbeat() -> int
```

Sends a keep-alive heartbeat comment to every active subscriber and prunes dead connections.

**Returns:** Count of subscribers still alive after heartbeat.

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

