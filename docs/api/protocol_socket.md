# Module `protocol.socket`

Source: `src/protocol/socket.up`

RFC 6455 WebSocket handshake, frame codec, fragmentation reassembly, presence hub, and ergonomic TCP/UDP socket wrappers.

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

### `WsMsgKind`

```up
enum WsMsgKind
```

High-level WebSocket message category returned by `WsConn.recv()` and `WsConn.pollMessages()`.

| Variant | Value |
| --- | --- |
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

Decoded RFC 6455 WebSocket frame with completion status, RSV bits, and unmasked payload.

#### Fields

| Field | Declaration |
| --- | --- |
| `valid` | `valid: bool` |
| `complete` | `complete: bool` |
| `fin` | `fin: bool` |
| `rsv` | `rsv: int` |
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

#### `readWithTimeout`

```up
func readWithTimeout(maxBytes: int, timeoutMs: int) -> str
```

Reads up to `maxBytes` from a non-blocking TCP socket, polling until data arrives, EOF occurs, or `timeoutMs` elapses.

| Parameter | Description |
| --- | --- |
| `maxBytes` | Maximum number of bytes to read. |
| `timeoutMs` | Maximum wait time in milliseconds (`<= 0` performs a single non-blocking read). |

**Returns:** Bytes read, or empty string on EOF or timeout.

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

Closes the underlying socket descriptor idempotently (enables `with TcpSocket(fd) as sock { ... }`).

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring TCP descriptors are never leaked.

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

Closes the underlying UDP socket descriptor idempotently (enables `with UdpSocket(...) as sock { ... }`).

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring UDP descriptors are never leaked.

### `WsMessage`

```up
class WsMessage
```

Decoded high-level WebSocket message carrying payload data, kind, sender metadata, and structured JSON accessors.

#### Fields

| Field | Declaration |
| --- | --- |
| `kind` | `kind: WsMsgKind` |
| `opcode` | `opcode: int` |
| `data` | `data: str` |
| `senderId` | `senderId: str` |

#### `init`

```up
func init(opcode: int, data: str, senderId: str)
```

Initializes a decoded WebSocket message.

| Parameter | Description |
| --- | --- |
| `opcode` | Raw RFC 6455 opcode. |
| `data` | Unmasked payload bytes or text. |
| `senderId` | Logical connection ID of the peer that sent this message. |

#### `isText`

```up
func isText() -> bool
```

Returns true if this message is a UTF-8 text frame.

**Returns:** True for text frames.

#### `isBinary`

```up
func isBinary() -> bool
```

Returns true if this message is a binary frame.

**Returns:** True for binary frames.

#### `isClose`

```up
func isClose() -> bool
```

Returns true if this message is a Close control frame.

**Returns:** True for close frames.

#### `asJson`

```up
func asJson() -> Json
```

Parses the message payload as structured JSON.

**Returns:** Parsed `Json` value (`isValid() == false` if payload is not valid JSON).

#### `jsonStr`

```up
func jsonStr(key: str) -> str
```

Reads a top-level string field from a JSON message payload (empty string if missing or invalid JSON).

| Parameter | Description |
| --- | --- |
| `key` | Top-level JSON property name. |

**Returns:** Extracted string value or empty string.

#### `jsonInt`

```up
func jsonInt(key: str) -> int
```

Reads a top-level integer field from a JSON message payload (`0` if missing or invalid JSON).

| Parameter | Description |
| --- | --- |
| `key` | Top-level JSON property name. |

**Returns:** Extracted integer value or `0`.

#### `jsonBool`

```up
func jsonBool(key: str) -> bool
```

Reads a top-level boolean field from a JSON message payload (`false` if missing or invalid JSON).

| Parameter | Description |
| --- | --- |
| `key` | Top-level JSON property name. |

**Returns:** Extracted boolean value or `false`.

### `WsConn`

```up
class WsConn
```

High-level RFC 6455 WebSocket connection with buffered framing, multi-frame fragmentation reassembly, automatic Ping/Pong, close code tracking, and RAII `with` lifecycle support.

#### Fields

| Field | Declaration |
| --- | --- |
| `id` | `id: str` |
| `fd` | `fd: int` |
| `closed` | `closed: bool` |
| `meta` | `meta: Map<str,str>` |
| `readBuf` | `readBuf: str` |
| `maxFrameBytes` | `maxFrameBytes: int` |
| `maxMessageBytes` | `maxMessageBytes: int` |
| `fragActive` | `fragActive: bool` |
| `fragOpcode` | `fragOpcode: int` |
| `fragBuf` | `fragBuf: str` |
| `lastCloseCode` | `lastCloseCode: int` |
| `lastCloseReason` | `lastCloseReason: str` |

#### `init`

```up
func init(id: str, fd: int)
```

Wraps an upgraded WebSocket TCP file descriptor with a logical connection ID.

| Parameter | Description |
| --- | --- |
| `id` | Unique connection identifier (e.g. user ID or socket ID). |
| `fd` | Connected socket descriptor after HTTP 101 WebSocket upgrade. |

#### `setMaxFrameBytes`

```up
func setMaxFrameBytes(maxBytes: int) -> WsConn
```

Configures the maximum permitted single WebSocket frame payload/buffer size in bytes (`1009 Message Too Big` when exceeded).

| Parameter | Description |
| --- | --- |
| `maxBytes` | Maximum frame size in bytes (`> 0`). |

**Returns:** This `WsConn` for fluent chaining.

#### `setMaxMessageBytes`

```up
func setMaxMessageBytes(maxBytes: int) -> WsConn
```

Configures the maximum permitted total reassembled fragmented message size in bytes (`1009 Message Too Big` when exceeded).

| Parameter | Description |
| --- | --- |
| `maxBytes` | Maximum total message bytes (`> 0`). |

**Returns:** This `WsConn` for fluent chaining.

#### `isOpen`

```up
func isOpen() -> bool
```

Returns true while the connection descriptor is open and not marked closed.

**Returns:** True if open.

#### `setMeta`

```up
func setMeta(key: str, val: str)
```

Stores per-connection metadata such as authenticated user name, role, or tenant ID.

| Parameter | Description |
| --- | --- |
| `key` | Metadata attribute key. |
| `val` | Metadata attribute value. |

#### `getMeta`

```up
func getMeta(key: str) -> str
```

Reads a per-connection metadata value, or empty string when unset.

| Parameter | Description |
| --- | --- |
| `key` | Metadata attribute key. |

**Returns:** Stored value or empty string.

#### `sendText`

```up
func sendText(msg: str) -> int
```

Sends a UTF-8 text WebSocket frame.

| Parameter | Description |
| --- | --- |
| `msg` | Text payload string. |

**Returns:** Bytes written, or `-1` on error.

#### `sendBinary`

```up
func sendBinary(data: str) -> int
```

Sends a binary WebSocket frame.

| Parameter | Description |
| --- | --- |
| `data` | Raw binary payload bytes. |

**Returns:** Bytes written, or `-1` on error.

#### `sendJson`

```up
func sendJson(val: Json) -> int
```

Serializes a `Json` value and sends it as a UTF-8 text WebSocket frame.

| Parameter | Description |
| --- | --- |
| `val` | Structured `Json` object or array. |

**Returns:** Bytes written, or `-1` on error.

#### `sendMap`

```up
func sendMap(fields: Map<str,str>) -> int
```

Encodes a `Map<str, str>` as a JSON object and sends it over WebSocket.

| Parameter | Description |
| --- | --- |
| `fields` | String key-value map payload. |

**Returns:** Bytes written, or `-1` on error.

#### `sendList`

```up
func sendList(items: List<str>) -> int
```

Encodes a `List<str>` as a JSON array and sends it over WebSocket.

| Parameter | Description |
| --- | --- |
| `items` | List of strings to send. |

**Returns:** Bytes written, or `-1` on error.

#### `sendEvent`

```up
func sendEvent(eventName: str, dataPayload: str) -> int
```

Sends a structured `{"event":...,"data":...}` JSON envelope frame.

| Parameter | Description |
| --- | --- |
| `eventName` | Logical event identifier. |
| `dataPayload` | Pre-encoded JSON object/array or plain string payload. |

**Returns:** Bytes written, or `-1` on error.

#### `sendRawFrame`

```up
func sendRawFrame(preEncodedFrame: str) -> int
```

Writes a pre-encoded RFC 6455 wire frame directly without re-framing.

| Parameter | Description |
| --- | --- |
| `preEncodedFrame` | Wire-formatted frame produced by `wsEncodeFrame`. |

**Returns:** Bytes written, or `-1` on error.

#### `sendPing`

```up
func sendPing(payload: str) -> int
```

Sends a Ping control frame to probe peer liveness.

| Parameter | Description |
| --- | --- |
| `payload` | Optional ping probe payload. |

**Returns:** Bytes written, or `-1` on error.

#### `sendPong`

```up
func sendPong(payload: str) -> int
```

Sends a Pong control frame in response to a peer Ping.

| Parameter | Description |
| --- | --- |
| `payload` | Ping payload echoed back to peer. |

**Returns:** Bytes written, or `-1` on error.

#### `sendClose`

```up
func sendClose(code: int, reason: str) -> int
```

Sends an RFC 6455 Close control frame with numeric status code (e.g. `1000`) and optional reason text.

| Parameter | Description |
| --- | --- |
| `code` | Standard RFC 6455 close status code (e.g. `1000` normal, `1001` going away). |
| `reason` | Optional short UTF-8 close reason. |

**Returns:** Bytes written, or `-1` on error.

#### `popBufferedFrame`

```up
func popBufferedFrame() -> WsFrame
```

Pops a complete frame from `this.readBuf` if already buffered.

**Returns:** Decoded `WsFrame` (`complete == false` when more bytes are needed).

#### `recvFrame`

```up
func recvFrame() -> WsFrame
```

Decodes the next buffered RFC 6455 frame or reads up to 16 KiB from the socket into the internal coalescing buffer.
Returns an incomplete `WsFrame` on non-blocking `EAGAIN`, and marks the connection closed on EOF or error.

**Returns:** Decoded `WsFrame`.

#### `recv`

```up
func recv() -> WsMessage?
```

Receives the next complete application `WsMessage` (`Text` or `Binary`), reassembling RFC 6455 fragmented sequences, auto-answering interleaved `Ping` frames with `Pong`, and validating close/protocol rules.

**Returns:** Next complete `WsMessage`, or `nil` on close/EAGAIN.

#### `pollMessages`

```up
func pollMessages(maxBatch: int) -> List<WsMessage>
```

Drains up to `maxBatch` coalesced WebSocket messages from the socket in a single non-blocking reactor turn, auto-handling Ping/Pong, fragmentation, and Close frames.

| Parameter | Description |
| --- | --- |
| `maxBatch` | Maximum messages to return in one poll turn (`<= 0` defaults to `64`). |

**Returns:** List of decoded `WsMessage` items ready for processing.

#### `close`

```up
func close()
```

Closes the underlying socket descriptor idempotently (enables `with WsConn(...) as ws { ... }`).

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring WebSocket descriptors are never leaked.

### `WsHub`

```up
class WsHub
```

Multi-room WebSocket presence and fan-out hub supporting join/leave lifecycle, unicast, broadcast, roomcast, multicast, and RAII `with` support.

#### Fields

| Field | Declaration |
| --- | --- |
| `connFds` | `connFds: Map<str,int>` |
| `rooms` | `rooms: Map<str,List<str>>` |
| `connRooms` | `connRooms: Map<str,List<str>>` |

#### `init`

```up
func init()
```

Initializes an empty WebSocket room and cast hub.

#### `connect`

```up
func connect(conn: WsConn) -> str
```

Registers a `WsConn` in the hub by its ID without transferring sole object ownership.

| Parameter | Description |
| --- | --- |
| `conn` | Active `WsConn` handle. |

**Returns:** Registered connection ID.

#### `connectFd`

```up
func connectFd(connId: str, fd: int) -> str
```

Registers a raw WebSocket file descriptor directly under `connId`.

| Parameter | Description |
| --- | --- |
| `connId` | Unique connection identifier. |
| `fd` | Upgraded WebSocket socket descriptor. |

**Returns:** Registered connection ID.

#### `disconnect`

```up
func disconnect(connId: str) -> List<str>
```

Removes `connId` from all joined rooms and unregisters it from the hub.

| Parameter | Description |
| --- | --- |
| `connId` | Connection identifier to remove. |

**Returns:** List of room names the connection left.

#### `join`

```up
func join(connId: str, room: str) -> bool
```

Adds a registered connection to `room` idempotently.

| Parameter | Description |
| --- | --- |
| `connId` | Registered connection identifier. |
| `room` | Logical room or channel name. |

**Returns:** True if newly joined, false if not connected or already a member.

#### `leave`

```up
func leave(connId: str, room: str) -> bool
```

Removes a connection from `room` and prunes the room entry if it becomes empty.

| Parameter | Description |
| --- | --- |
| `connId` | Connection identifier. |
| `room` | Target room name. |

**Returns:** True if the connection was removed from `room`.

#### `leaveAll`

```up
func leaveAll(connId: str) -> List<str>
```

Removes `connId` from every room it currently belongs to while keeping the connection registered.

| Parameter | Description |
| --- | --- |
| `connId` | Connection identifier. |

**Returns:** List of room names left.

#### `hasConn`

```up
func hasConn(connId: str) -> bool
```

Returns true if `connId` is currently registered in this hub.

| Parameter | Description |
| --- | --- |
| `connId` | Connection identifier. |

**Returns:** True when connected.

#### `hasMember`

```up
func hasMember(room: str, connId: str) -> bool
```

Returns true if `connId` is currently a member of `room`.

| Parameter | Description |
| --- | --- |
| `room` | Room name. |
| `connId` | Connection identifier. |

**Returns:** True if present in `room`.

#### `members`

```up
func members(room: str) -> List<str>
```

Returns a snapshot list of connection IDs currently joined to `room`.

| Parameter | Description |
| --- | --- |
| `room` | Room name. |

**Returns:** Copy of member connection IDs.

#### `roomsOf`

```up
func roomsOf(connId: str) -> List<str>
```

Returns a snapshot list of rooms currently joined by `connId`.

| Parameter | Description |
| --- | --- |
| `connId` | Connection identifier. |

**Returns:** Copy of joined room names.

#### `connectionCount`

```up
func connectionCount() -> int
```

Returns the total number of registered connections in this hub.

**Returns:** Active connection count.

#### `roomCount`

```up
func roomCount() -> int
```

Returns the total number of non-empty rooms in this hub.

**Returns:** Active room count.

#### `memberCount`

```up
func memberCount(room: str) -> int
```

Returns the number of members currently joined to `room`.

| Parameter | Description |
| --- | --- |
| `room` | Room name. |

**Returns:** Member count in `room`.

#### `deliverWireFrame`

```up
func deliverWireFrame(targetIds: List<str>, excludeId: str, wireFrame: str) -> int
```

Transmits a pre-encoded wire frame to `targetIds`, skipping `excludeId`, deduplicating recipients, and pruning dead peers.

| Parameter | Description |
| --- | --- |
| `targetIds` | Candidate recipient connection IDs. |
| `excludeId` | Optional connection ID to skip (empty string for none). |
| `wireFrame` | Pre-encoded RFC 6455 wire frame bytes. |

**Returns:** Number of recipients that received the frame.

#### `unicast`

```up
func unicast(targetId: str, payload: str) -> bool
```

Unicast text payload to one connection ID.

#### `unicastBinary`

```up
func unicastBinary(targetId: str, payload: str) -> bool
```

Unicast binary payload to one connection ID.

#### `unicastJson`

```up
func unicastJson(targetId: str, val: Json) -> bool
```

Unicast JSON value to one connection ID.

#### `unicastEvent`

```up
func unicastEvent(targetId: str, eventName: str, dataPayload: str) -> bool
```

Unicast structured event envelope to one connection ID.

#### `broadcast`

```up
func broadcast(payload: str) -> int
```

Broadcast text payload to all registered connections.

#### `broadcastBinary`

```up
func broadcastBinary(payload: str) -> int
```

Broadcast binary payload to all registered connections.

#### `broadcastJson`

```up
func broadcastJson(val: Json) -> int
```

Broadcast JSON value to all registered connections.

#### `broadcastEvent`

```up
func broadcastEvent(eventName: str, dataPayload: str) -> int
```

Broadcast structured event envelope to all registered connections.

#### `broadcastExcept`

```up
func broadcastExcept(excludeId: str, payload: str) -> int
```

Broadcast text payload excluding `excludeId`.

#### `broadcastExceptEvent`

```up
func broadcastExceptEvent(excludeId: str, eventName: str, dataPayload: str) -> int
```

Broadcast event envelope excluding `excludeId`.

#### `roomcast`

```up
func roomcast(room: str, payload: str) -> int
```

Roomcast text payload to all members of `room`.

#### `roomcastBinary`

```up
func roomcastBinary(room: str, payload: str) -> int
```

Roomcast binary payload to all members of `room`.

#### `roomcastJson`

```up
func roomcastJson(room: str, val: Json) -> int
```

Roomcast JSON value to all members of `room`.

#### `roomcastEvent`

```up
func roomcastEvent(room: str, eventName: str, dataPayload: str) -> int
```

Roomcast event envelope to all members of `room`.

#### `roomcastExcept`

```up
func roomcastExcept(room: str, excludeId: str, payload: str) -> int
```

Roomcast text payload to `room` excluding `excludeId`.

#### `roomcastExceptEvent`

```up
func roomcastExceptEvent(room: str, excludeId: str, eventName: str, dataPayload: str) -> int
```

Roomcast event envelope to `room` excluding `excludeId`.

#### `multicast`

```up
func multicast(targetIds: List<str>, payload: str) -> int
```

Multicast text payload to deduplicated `targetIds`.

#### `multicastEvent`

```up
func multicastEvent(targetIds: List<str>, eventName: str, dataPayload: str) -> int
```

Multicast event envelope to deduplicated `targetIds`.

#### `multicastRooms`

```up
func multicastRooms(roomList: List<str>, excludeId: str, payload: str) -> int
```

Multicast text payload across multiple rooms with deduplication and optional `excludeId`.

#### `openSession`

```up
func openSession(conn: WsConn, initialRoom: str) -> WsSession
```

Opens a RAII `WsSession` binding `conn` to this hub and optionally joining `initialRoom`.

#### `close`

```up
func close()
```

Clears all room memberships and connection registrations idempotently.

### `WsSession`

```up
class WsSession
```

RAII session guard connecting a `WsConn` to a `WsHub` and guaranteeing automatic `disconnect` + `close` on exit.

#### Fields

| Field | Declaration |
| --- | --- |
| `hub` | `hub: WsHub` |
| `conn` | `conn: WsConn` |
| `closed` | `closed: bool` |

#### `init`

```up
func init(hub: WsHub, conn: WsConn, initialRoom: str)
```

Registers `conn` in `hub` and joins `initialRoom` when non-empty.

#### `id`

```up
func id() -> str
```

Returns this session's logical connection identifier.

#### `isOpen`

```up
func isOpen() -> bool
```

Returns true while the session and underlying connection remain open.

#### `join`

```up
func join(room: str) -> bool
```

Joins `room` in the hub for this session.

#### `leave`

```up
func leave(room: str) -> bool
```

Leaves `room` in the hub for this session.

#### `rooms`

```up
func rooms() -> List<str>
```

Returns the list of rooms this session currently belongs to.

#### `reply`

```up
func reply(payload: str) -> int
```

Sends a direct text reply back to this session's client.

#### `replyJson`

```up
func replyJson(val: Json) -> int
```

Sends a structured `Json` reply back to this session's client.

#### `replyMap`

```up
func replyMap(fields: Map<str,str>) -> int
```

Sends a `Map<str, str>` encoded as JSON back to this session's client.

#### `replyEvent`

```up
func replyEvent(eventName: str, dataPayload: str) -> int
```

Sends a structured `{"event":...,"data":...}` reply back to this session's client.

#### `roomcast`

```up
func roomcast(room: str, payload: str) -> int
```

Roomcasts `payload` to every member in `room` including this session.

#### `roomcastOthers`

```up
func roomcastOthers(room: str, payload: str) -> int
```

Roomcasts `payload` to every member in `room` excluding this session.

#### `broadcast`

```up
func broadcast(payload: str) -> int
```

Broadcasts `payload` to every connection in the hub including this session.

#### `broadcastOthers`

```up
func broadcastOthers(payload: str) -> int
```

Broadcasts `payload` to every connection in the hub excluding this session.

#### `recv`

```up
func recv() -> WsMessage?
```

Receives the next application `WsMessage` from this session's connection.

#### `pollMessages`

```up
func pollMessages(maxBatch: int) -> List<WsMessage>
```

Drains up to `maxBatch` coalesced WebSocket messages from this session in a single turn.

#### `close`

```up
func close()
```

Disconnects this session from all hub rooms and closes the underlying connection idempotently.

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
| `opcode` | Numeric RFC 6455 opcode (0=Continuation, 1=Text, 2=Binary, 8=Close, 9=Ping, 10=Pong). |
| `payload` | Payload bytes to frame. |
| `fin` | True if this is the final fragment of a message. |

**Returns:** Wire-formatted WebSocket frame bytes.

### `wsEncodeClientFrame`

```up
func wsEncodeClientFrame(opcode: int, payload: str, fin: bool, maskKey4: str) -> str
```

Encodes a client-to-server masked RFC 6455 WebSocket frame using a 4-byte XOR masking key.

| Parameter | Description |
| --- | --- |
| `opcode` | Numeric RFC 6455 opcode. |
| `payload` | Unmasked payload bytes. |
| `fin` | True if this is the final fragment of a message. |
| `maskKey4` | 4-byte XOR masking key. |

**Returns:** Wire-formatted masked frame bytes.

### `wsDecodeFrame`

```up
func wsDecodeFrame(raw: str) -> WsFrame
```

Decodes a single RFC 6455 WebSocket frame from a raw byte buffer, unmasking client payloads when masked.

| Parameter | Description |
| --- | --- |
| `raw` | Accumulated wire bytes from a WebSocket TCP stream. |

**Returns:** WsFrame describing completeness, validity, opcode, unmasked payload, and bytes consumed.

### `wsEncodeMapJson`

```up
func wsEncodeMapJson(fields: Map<str,str>) -> str
```

Encodes a string key-value Map into a deterministic JSON object string for WebSocket payloads.

| Parameter | Description |
| --- | --- |
| `fields` | Map of string keys to string values. |

**Returns:** Compact JSON object string.

### `wsEncodeListJson`

```up
func wsEncodeListJson(items: List<str>) -> str
```

Encodes a list of strings into a JSON array string for WebSocket payloads.

| Parameter | Description |
| --- | --- |
| `items` | List of string elements. |

**Returns:** Compact JSON array string.

### `wsEncodeEventJson`

```up
func wsEncodeEventJson(eventName: str, dataPayload: str) -> str
```

Encodes a named real-time event envelope `{"event":"...","data":...}`.

| Parameter | Description |
| --- | --- |
| `eventName` | Logical event name such as `chat.message`, `presence.join`, or `cursor.move`. |
| `dataPayload` | Pre-encoded JSON object/array string or plain text payload. |

**Returns:** Wire-ready JSON envelope string.

### `wsAccept`

```up
func wsAccept(id: str, fd: int, clientKey: str) -> WsConn?
```

Performs the RFC 6455 HTTP 101 WebSocket handshake on `fd` and returns an open `WsConn` ready for `with` management.

| Parameter | Description |
| --- | --- |
| `id` | Logical connection identifier. |
| `fd` | Accepted client TCP socket descriptor. |
| `clientKey` | Client `Sec-WebSocket-Key` header value. |

**Returns:** Connected `WsConn`, or `nil` if the handshake write failed.

