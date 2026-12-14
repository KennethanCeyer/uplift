# Module `protocol.socket`

Source: `src/protocol/socket.up`

RFC 6455 WebSocket handshake and frame codec plus ergonomic TCP and UDP socket wrappers.

## Enums

### `WsOpcode`

```up
enum WsOpcode
```

RFC 6455 WebSocket frame opcode values.

| Variant | Value |
| --- | --- |
| `Continuation` | `Continuation = 0` |
| `Text` | `Text = 1` |
| `Binary` | `Binary = 2` |
| `Close` | `Close = 8` |
| `Ping` | `Ping = 9` |
| `Pong` | `Pong = 10` |

## Classes

### `WsFrame`

```up
class WsFrame
```

Decoded RFC 6455 WebSocket frame with completion status and unmasked payload.

#### Fields

| Field | Declaration |
| --- | --- |
| `valid` | `valid: bool` |
| `complete` | `complete: bool` |
| `fin` | `fin: bool` |
| `opcode` | `opcode: int` |
| `masked` | `masked: bool` |
| `payload` | `payload: str` |
| `consumedBytes` | `consumedBytes: int` |

#### `init`

```up
func init()
```

Initializes a decoded WebSocket frame record.

### `TcpSocket`

```up
class TcpSocket
```

High-level non-blocking or blocking TCP socket wrapper with clean lifecycle helpers.

#### Fields

| Field | Declaration |
| --- | --- |
| `fd` | `fd: int` |
| `closed` | `closed: bool` |

#### `init`

```up
func init(fd: int)
```

Wraps a native TCP socket file descriptor.

| Parameter | Description |
| --- | --- |
| `fd` | Valid socket descriptor from `net.accept`, `net.acceptNb`, or `net.connect`. |

#### `read`

```up
func read(maxBytes: int) -> str
```

Reads up to `maxBytes` from the TCP stream.

| Parameter | Description |
| --- | --- |
| `maxBytes` | Maximum number of bytes to read in a single recv call. |

**Returns:** Bytes read, or empty string on EOF/EAGAIN (inspect `net.lastStatus()`).

#### `writeAll`

```up
func writeAll(data: str) -> int
```

Writes all bytes of `data` reliably to the TCP stream.

| Parameter | Description |
| --- | --- |
| `data` | Payload bytes to send. |

**Returns:** Number of bytes written, or `-1` on error.

#### `sendWsText`

```up
func sendWsText(msg: str) -> int
```

Sends a WebSocket text frame over this socket.

| Parameter | Description |
| --- | --- |
| `msg` | UTF-8 text payload. |

**Returns:** Bytes written, or `-1` on error.

#### `sendWsPong`

```up
func sendWsPong(payload: str) -> int
```

Sends a WebSocket pong control frame in response to a ping.

| Parameter | Description |
| --- | --- |
| `payload` | Optional ping payload to echo back. |

**Returns:** Bytes written, or `-1` on error.

#### `close`

```up
func close()
```

Closes the underlying socket descriptor idempotently.

### `UdpSocket`

```up
class UdpSocket
```

High-level UDP datagram socket wrapper for connectionless message transport.

#### Fields

| Field | Declaration |
| --- | --- |
| `fd` | `fd: int` |
| `boundPort` | `boundPort: int` |
| `closed` | `closed: bool` |

#### `init`

```up
func init(host: str, port: int)
```

Binds a UDP socket to `host:port` (pass `port = 0` for an ephemeral port, or empty host for unbound client).

| Parameter | Description |
| --- | --- |
| `host` | Local IPv4 bind address, or empty string for an unbound client socket. |
| `port` | Local UDP port number. |

#### `sendTo`

```up
func sendTo(host: str, port: int, data: str) -> int
```

Sends a datagram packet to `host:port`.

| Parameter | Description |
| --- | --- |
| `host` | Destination IPv4 address. |
| `port` | Destination UDP port. |
| `data` | Packet payload bytes. |

**Returns:** Bytes transmitted, or negative on error.

#### `recv`

```up
func recv(maxBytes: int) -> str
```

Receives up to `maxBytes` from the next queued datagram.

| Parameter | Description |
| --- | --- |
| `maxBytes` | Maximum packet size in bytes. |

**Returns:** Received payload bytes.

#### `close`

```up
func close()
```

Closes the underlying UDP socket descriptor idempotently.

## Functions

### `wsComputeAcceptKey`

```up
func wsComputeAcceptKey(clientKey: str) -> str
```

Computes the RFC 6455 `Sec-WebSocket-Accept` header value from a client `Sec-WebSocket-Key`.

| Parameter | Description |
| --- | --- |
| `clientKey` | Base64 nonce supplied by the client handshake. |

**Returns:** Base64-encoded SHA-1 digest of `clientKey + RFC 6455 GUID`.

**Example:**

```up
acc = wsComputeAcceptKey("dGhlIHNhbXBsZSBub25jZQ==")
```

### `wsHandshakeResponse`

```up
func wsHandshakeResponse(clientKey: str) -> str
```

Builds a complete RFC 6455 HTTP/1.1 `101 Switching Protocols` WebSocket handshake response.

| Parameter | Description |
| --- | --- |
| `clientKey` | Client `Sec-WebSocket-Key` header value. |

**Returns:** Wire-formatted HTTP 101 handshake response string.

### `wsEncodeFrame`

```up
func wsEncodeFrame(opcode: int, payload: str, fin: bool) -> str
```

Encodes a payload into an unmasked RFC 6455 server-to-client WebSocket frame.

| Parameter | Description |
| --- | --- |
| `opcode` | Numeric RFC 6455 opcode (1=Text, 2=Binary, 8=Close, 9=Ping, 10=Pong). |
| `payload` | Payload bytes to frame. |
| `fin` | True if this is the final fragment of a message. |

**Returns:** Wire-formatted WebSocket frame bytes.

### `wsDecodeFrame`

```up
func wsDecodeFrame(raw: str) -> WsFrame
```

Decodes a single RFC 6455 WebSocket frame from a raw byte buffer, unmasking client payloads when masked.

| Parameter | Description |
| --- | --- |
| `raw` | Accumulated wire bytes from a WebSocket TCP stream. |

**Returns:** WsFrame describing completeness, validity, opcode, unmasked payload, and bytes consumed.

