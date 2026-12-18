# Module `protocol.ws_codec`

Source: `src/protocol/ws_codec.up`

Low-level RFC 6455 WebSocket wire framing, client masking/unmasking, close status decoding, and JSON event serialization helpers.

## Classes

### `WsCloseInfo`

```up
class WsCloseInfo
```

Decoded RFC 6455 Close control frame payload containing numeric status code and UTF-8 reason string.

#### Fields

| Field | Declaration |
| --- | --- |
| `code` | `code: int` |
| `reason` | `reason: str` |
| `valid` | `valid: bool` |

#### `init`

```up
func init(code: int, reason: str, valid: bool)
```

Initializes a decoded WebSocket close info record.

| Parameter | Description |
| --- | --- |
| `code` | RFC 6455 close status code (e.g. `1000`, `1001`, `1002`, `1009`). |
| `reason` | Optional UTF-8 close reason string. |
| `valid` | True when payload conforms to RFC 6455 Section 5.5.1. |

## Functions

### `wsComputeAcceptKeyImpl`

```up
func wsComputeAcceptKeyImpl(clientKey: str) -> str
```

Computes the RFC 6455 `Sec-WebSocket-Accept` header value from a client `Sec-WebSocket-Key`.

| Parameter | Description |
| --- | --- |
| `clientKey` | Base64 nonce supplied by the client handshake. |

**Returns:** Base64-encoded SHA-1 digest of `clientKey + RFC 6455 GUID`.

### `wsHandshakeResponseImpl`

```up
func wsHandshakeResponseImpl(clientKey: str) -> str
```

Builds a complete RFC 6455 HTTP/1.1 `101 Switching Protocols` WebSocket handshake response.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client `Sec-WebSocket-Key` header value. |

**Returns:** Wire-formatted HTTP 101 handshake response string.

### `wsEncodeFrameImpl`

```up
func wsEncodeFrameImpl(opcode: int, payload: str, fin: bool) -> str
```

Encodes a payload into an unmasked RFC 6455 server-to-client WebSocket frame.

| Parameter | Description |
| --- | --- |
| `opcode` | Numeric RFC 6455 opcode (0=Continuation, 1=Text, 2=Binary, 8=Close, 9=Ping, 10=Pong). |
| `payload` | Payload bytes to frame. |
| `fin` | True if this is the final fragment of a message. |

**Returns:** Wire-formatted WebSocket frame bytes.

### `wsEncodeMaskedFrame`

```up
func wsEncodeMaskedFrame(opcode: int, payload: str, fin: bool, maskKey4: str) -> str
```

Encodes a client-to-server masked RFC 6455 WebSocket frame using a 4-byte XOR masking key.

| Parameter | Description |
| --- | --- |
| `opcode` | Numeric RFC 6455 opcode (0=Continuation, 1=Text, 2=Binary, 8=Close, 9=Ping, 10=Pong). |
| `payload` | Unmasked payload bytes to frame and mask. |
| `fin` | True if this is the final fragment of a message. |
| `maskKey4` | 4-byte masking key (defaults to deterministic non-zero key when shorter than 4 bytes). |

**Returns:** Wire-formatted masked RFC 6455 frame bytes.

### `wsEncodeClosePayload`

```up
func wsEncodeClosePayload(code: int, reason: str) -> str
```

Encodes a 2-byte big-endian RFC 6455 close code plus optional UTF-8 reason payload.

| Parameter | Description |
| --- | --- |
| `code` | Standard close status code (e.g. `1000`, `1002`, `1009`). |
| `reason` | Optional short UTF-8 close reason. |

**Returns:** Raw close frame payload bytes.

### `wsDecodeClosePayload`

```up
func wsDecodeClosePayload(payload: str) -> WsCloseInfo
```

Decodes an RFC 6455 Close control frame payload into status code and UTF-8 reason.

| Parameter | Description |
| --- | --- |
| `payload` | Raw Close frame payload bytes. |

**Returns:** Decoded `WsCloseInfo` (`valid == false` on 1-byte truncated close payload or forbidden close codes).

### `wsEncodeMapJsonImpl`

```up
func wsEncodeMapJsonImpl(fields: Map<str,str>) -> str
```

Serializes a `Map<str, str>` into a deterministic JSON object string for WebSocket payloads.

| Parameter | Description |
| --- | --- |
| `fields` | Map of string keys to string values. |

**Returns:** Compact JSON object string.

### `wsEncodeListJsonImpl`

```up
func wsEncodeListJsonImpl(items: List<str>) -> str
```

Serializes a `List<str>` into a JSON array string for WebSocket payloads.

| Parameter | Description |
| --- | --- |
| `items` | List of string elements. |

**Returns:** Compact JSON array string.

### `wsEncodeEventJsonImpl`

```up
func wsEncodeEventJsonImpl(eventName: str, dataPayload: str) -> str
```

Encodes a named real-time event envelope `{"event":"...","data":...}` where JSON objects/arrays embed directly and plain strings are JSON-escaped.

| Parameter | Description |
| --- | --- |
| `eventName` | Logical event name such as `chat.message`, `presence.join`, or `cursor.move`. |
| `dataPayload` | Pre-encoded JSON object/array string or plain text payload. |

**Returns:** Wire-ready JSON envelope string.

### `wsListContains`

```up
func wsListContains(items: List<str>, id: str) -> bool
```

Helper checking whether `id` appears in `items`.

| Parameter | Description |
| --- | --- |
| `items` | Target list of string identifiers. |
| `id` | Identifier to search for. |

**Returns:** True if `id` is present.

### `wsListWithout`

```up
func wsListWithout(items: List<str>, target: str) -> List<str>
```

Helper returning a new list with all occurrences of `target` removed.

| Parameter | Description |
| --- | --- |
| `items` | Source string list. |
| `target` | Element to remove. |

**Returns:** Filtered list without `target`.

