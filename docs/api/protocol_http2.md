# Module `protocol.http2`

Source: `src/protocol/http2.up`

RFC 9113 HTTP/2 binary framing, RFC 7541 HPACK header compression with dynamic table sizing, per-stream & connection flow control (`WINDOW_UPDATE`), `SETTINGS`/`CONTINUATION`/`RST_STREAM`/`GOAWAY`, and h2c upgrade support.

## Classes

### `H2Frame`

```up
class H2Frame
```

Decoded RFC 9113 HTTP/2 binary frame with 9-byte header metadata and payload slice.

#### Fields

| Field | Declaration |
| --- | --- |
| `complete` | `complete: bool` |
| `valid` | `valid: bool` |
| `frameType` | `frameType: int` |
| `flags` | `flags: int` |
| `streamId` | `streamId: int` |
| `payload` | `payload: str` |
| `consumedBytes` | `consumedBytes: int` |

#### `init`

```up
func init()
```

Initializes an incomplete H2Frame record.

### `H2HeaderField`

```up
class H2HeaderField
```

Decoded HTTP/2 header field name-value pair.

#### Fields

| Field | Declaration |
| --- | --- |
| `name` | `name: str` |
| `value` | `value: str` |

#### `init`

```up
func init(name: str, value: str)
```

Initializes a header field pair.

| Parameter | Description |
| --- | --- |
| `name` | Lowercase HTTP/2 header or pseudo-header name. |
| `value` | Header field value string. |

### `H2Session`

```up
class H2Session
```

Per-connection RFC 9113 HTTP/2 session tracking HPACK dynamic table sizing, multiplexed streams, flow-control windows, SETTINGS, CONTINUATION, RST_STREAM, and GOAWAY.

#### Fields

| Field | Declaration |
| --- | --- |
| `dynNames` | `dynNames: List<str>` |
| `dynVals` | `dynVals: List<str>` |
| `dynMaxBytes` | `dynMaxBytes: int` |
| `streamReqBody` | `streamReqBody: Map<int,str>` |
| `streamReqHeaders` | `streamReqHeaders: Map<int,List<H2HeaderField>>` |
| `streamHeaderFrags` | `streamHeaderFrags: Map<int,str>` |
| `streamHeaderEndStream` | `streamHeaderEndStream: Map<int,bool>` |
| `streamSendWindow` | `streamSendWindow: Map<int,int>` |
| `streamRecvWindow` | `streamRecvWindow: Map<int,int>` |
| `pendingSendData` | `pendingSendData: Map<int,str>` |
| `resetStreams` | `resetStreams: Map<int,int>` |
| `lastStreamId` | `lastStreamId: int` |
| `maxFrameSize` | `maxFrameSize: int` |
| `maxConcurrentStreams` | `maxConcurrentStreams: int` |
| `initialStreamWindow` | `initialStreamWindow: int` |
| `peerWindow` | `peerWindow: int` |
| `connRecvWindow` | `connRecvWindow: int` |
| `goawayReceived` | `goawayReceived: bool` |
| `goawayLastStreamId` | `goawayLastStreamId: int` |
| `goawayErrorCode` | `goawayErrorCode: int` |
| `awaitingPreface` | `awaitingPreface: bool` |
| `closed` | `closed: bool` |

#### `init`

```up
func init()
```

Initializes a clean HTTP/2 connection session with RFC 9113 default flow windows (65,535 bytes) and 4,096-byte HPACK dynamic table.

#### `dynamicTableBytes`

```up
func dynamicTableBytes() -> int
```

Returns the current HPACK dynamic table usage in bytes.

**Returns:** Sum of `len(name) + len(value) + 32` across dynamic entries.

#### `onSettings`

```up
func onSettings(flags: int, payload: str) -> int
```

Applies a peer RFC 9113 `SETTINGS` frame, updating HPACK table cap, stream limits, initial window size (adjusting active streams), and max frame size.

| Parameter | Description |
| --- | --- |
| `flags` | SETTINGS frame flags (`1` = ACK). |
| `payload` | Raw SETTINGS frame payload (multiples of 6 bytes). |

**Returns:** RFC 9113 error code (`0` = OK, `1` = PROTOCOL_ERROR, `3` = FLOW_CONTROL_ERROR, `6` = FRAME_SIZE_ERROR).

#### `onWindowUpdate`

```up
func onWindowUpdate(streamId: int, payload: str) -> int
```

Applies a peer RFC 9113 `WINDOW_UPDATE` frame to either the connection window (`streamId == 0`) or a specific stream window.

| Parameter | Description |
| --- | --- |
| `streamId` | Target stream ID (`0` for connection-level flow control). |
| `payload` | 4-byte big-endian window increment payload. |

**Returns:** RFC 9113 error code (`0` = OK, `1` = PROTOCOL_ERROR, `3` = FLOW_CONTROL_ERROR, `6` = FRAME_SIZE_ERROR).

#### `finishHeaderBlock`

```up
func finishHeaderBlock(streamId: int, frag: str, endStream: bool) -> HttpRequest
```

Finalizes a decoded header block for `streamId`, registering flow windows and returning a completed HttpRequest if `endStream` was set.

| Parameter | Description |
| --- | --- |
| `streamId` | Client stream ID. |
| `frag` | Reassembled HPACK header block bytes. |
| `endStream` | True if `END_STREAM` was set on the opening `HEADERS` frame. |

**Returns:** Completed HttpRequest when `endStream` is true, otherwise `complete=false`.

#### `onHeaders`

```up
func onHeaders(streamId: int, flags: int, payload: str) -> HttpRequest
```

Records a decoded HEADERS frame for `streamId` (buffering when `END_HEADERS` is clear until `CONTINUATION`).

| Parameter | Description |
| --- | --- |
| `streamId` | Client stream ID. |
| `flags` | HEADERS frame flags. |
| `payload` | Raw HEADERS frame payload. |

**Returns:** Completed HttpRequest when `END_HEADERS` and `END_STREAM` are both set, otherwise `complete=false`.

#### `onContinuation`

```up
func onContinuation(streamId: int, flags: int, payload: str) -> HttpRequest
```

Appends a `CONTINUATION` frame header block fragment for `streamId`, decoding once `END_HEADERS` (0x4) is set.

| Parameter | Description |
| --- | --- |
| `streamId` | Target stream ID. |
| `flags` | CONTINUATION frame flags. |
| `payload` | Raw header block fragment bytes. |

**Returns:** Completed HttpRequest if `END_HEADERS` completes an `END_STREAM` request, otherwise `complete=false`.

#### `onData`

```up
func onData(streamId: int, flags: int, payload: str) -> HttpRequest
```

Appends a DATA frame payload to `streamId`, updating receive flow windows and returning a completed HttpRequest when `END_STREAM` is set.

| Parameter | Description |
| --- | --- |
| `streamId` | Client stream ID. |
| `flags` | DATA frame flags. |
| `payload` | Raw DATA frame payload. |

**Returns:** Completed HttpRequest when `END_STREAM` is set, otherwise `complete=false`.

#### `replenishRecvWindows`

```up
func replenishRecvWindows(streamId: int, consumedBytes: int) -> str
```

Builds connection-level and stream-level `WINDOW_UPDATE` frames replenishing `consumedBytes` of received DATA.

| Parameter | Description |
| --- | --- |
| `streamId` | Target stream ID. |
| `consumedBytes` | Received payload byte length. |

**Returns:** Concatenated `WINDOW_UPDATE` frames (empty if `consumedBytes <= 0`).

#### `encodeFlowControlledResponse`

```up
func encodeFlowControlledResponse(streamId: int, res: HttpResponse) -> str
```

Encodes a response respecting both connection and stream send flow-control windows, buffering unsent bytes until `WINDOW_UPDATE` arrives.

| Parameter | Description |
| --- | --- |
| `streamId` | Target client stream ID. |
| `res` | Completed `HttpResponse`. |

**Returns:** Wire-ready HTTP/2 frames permitted by current send windows.

#### `flushPendingStream`

```up
func flushPendingStream(streamId: int) -> str
```

Emits as many flow-controlled `DATA` frames as allowed by `peerWindow` and `streamSendWindow[streamId]`, sending `END_STREAM` once drained.

| Parameter | Description |
| --- | --- |
| `streamId` | Stream ID with pending response body bytes. |

**Returns:** Wire-ready `DATA` frames (empty if flow window is currently 0).

#### `flushAllPendingStreams`

```up
func flushAllPendingStreams() -> str
```

Flushes all streams that have buffered pending DATA after a connection-level `WINDOW_UPDATE`.

**Returns:** Wire-ready `DATA` frames across all unblocked streams.

#### `onGoaway`

```up
func onGoaway(payload: str)
```

Records a peer `GOAWAY` frame and marks the session closed for new streams.

| Parameter | Description |
| --- | --- |
| `payload` | Raw GOAWAY payload (`>= 8` bytes). |

#### `onResetWithError`

```up
func onResetWithError(streamId: int, errorCode: int)
```

Clears per-stream state on `RST_STREAM` and records the reset error code.

| Parameter | Description |
| --- | --- |
| `streamId` | Stream ID being reset. |
| `errorCode` | Numeric RFC 9113 error code (`8` = CANCEL). |

#### `onReset`

```up
func onReset(streamId: int)
```

Clears per-stream state on `RST_STREAM`.

| Parameter | Description |
| --- | --- |
| `streamId` | Stream ID being reset. |

## Functions

### `h2ClientPreface`

```up
func h2ClientPreface() -> str
```

Returns the 24-byte RFC 9113 HTTP/2 client connection preface (`PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n`).

**Returns:** Exact 24-byte connection preface string.

### `h2IsPreface`

```up
func h2IsPreface(buf: str) -> bool
```

Checks whether `buf` begins with the 24-byte RFC 9113 HTTP/2 client connection preface.

| Parameter | Description |
| --- | --- |
| `buf` | Raw incoming TCP byte buffer. |

**Returns:** True if `buf` starts with the complete HTTP/2 preface.

### `h2IsPartialPreface`

```up
func h2IsPartialPreface(buf: str) -> bool
```

Checks whether `buf` is a non-empty strict prefix of the 24-byte HTTP/2 preface.

| Parameter | Description |
| --- | --- |
| `buf` | Raw incoming TCP byte buffer. |

**Returns:** True if more bytes may complete the HTTP/2 preface.

### `h2EncodeFrame`

```up
func h2EncodeFrame(frameType: int, flags: int, streamId: int, payload: str) -> str
```

Encodes a single RFC 9113 HTTP/2 binary frame (9-byte header + payload).

| Parameter | Description |
| --- | --- |
| `frameType` | Frame type code (`0`=DATA, `1`=HEADERS, `3`=RST_STREAM, `4`=SETTINGS, `6`=PING, `7`=GOAWAY, `8`=WINDOW_UPDATE, `9`=CONTINUATION). |
| `flags` | 8-bit frame flags (`1`=END_STREAM/ACK, `4`=END_HEADERS). |
| `streamId` | 31-bit stream identifier (0 for connection-level frames). |
| `payload` | Binary frame payload bytes. |

**Returns:** Wire-ready HTTP/2 frame string.

### `h2DecodeFrame`

```up
func h2DecodeFrame(buf: str, maxFrameSize: int) -> H2Frame
```

Decodes the next complete RFC 9113 HTTP/2 frame from `buf`.

| Parameter | Description |
| --- | --- |
| `buf` | Raw incoming TCP byte buffer. |
| `maxFrameSize` | Maximum permitted frame payload length (RFC default 16384). |

**Returns:** Decoded H2Frame (`complete=false` when awaiting more bytes, `valid=false` on protocol error).

### `h2PutU16`

```up
func h2PutU16(sb: StrBuf, val: int)
```

Appends a 16-bit big-endian unsigned integer into `sb`.

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `val` | Unsigned 16-bit integer. |

### `h2PutU32`

```up
func h2PutU32(sb: StrBuf, val: int)
```

Appends a 32-bit big-endian unsigned integer into `sb`.

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `val` | Unsigned 32-bit integer. |

### `h2ReadU32`

```up
func h2ReadU32(buf: str, offset: int) -> int
```

Reads a 32-bit big-endian unsigned integer from `buf` at `offset`.

| Parameter | Description |
| --- | --- |
| `buf` | Source binary string. |
| `offset` | Starting byte index. |

**Returns:** Decoded 32-bit integer value (`0` if out of bounds).

### `h2EncodeSettings`

```up
func h2EncodeSettings(maxStreams: int, initWindow: int, maxFrameSize: int) -> str
```

Encodes a server initial RFC 9113 `SETTINGS` frame advertising stream concurrency, flow window, and max frame size.

| Parameter | Description |
| --- | --- |
| `maxStreams` | Maximum concurrent streams (e.g. 128). |
| `initWindow` | Initial per-stream flow control window in bytes (e.g. 65535). |
| `maxFrameSize` | Maximum frame payload size in bytes (e.g. 16384). |

**Returns:** Encoded `SETTINGS` frame bytes.

### `h2EncodeSettingsAck`

```up
func h2EncodeSettingsAck() -> str
```

Encodes an empty RFC 9113 `SETTINGS` ACK frame (`flags=0x1`, `streamId=0`).

**Returns:** Encoded 9-byte `SETTINGS ACK` frame.

### `h2EncodePingAck`

```up
func h2EncodePingAck(opaque8: str) -> str
```

Encodes an RFC 9113 `PING` ACK frame echoing the client's 8-byte opaque payload.

| Parameter | Description |
| --- | --- |
| `opaque8` | 8-byte opaque ping payload. |

**Returns:** Encoded `PING ACK` frame.

### `h2EncodeWindowUpdate`

```up
func h2EncodeWindowUpdate(streamId: int, increment: int) -> str
```

Encodes an RFC 9113 `WINDOW_UPDATE` frame increasing connection or stream flow-control credit.

| Parameter | Description |
| --- | --- |
| `streamId` | Target stream ID (`0` for connection-level window). |
| `increment` | Positive window size increment (1..2^31-1). |

**Returns:** Encoded `WINDOW_UPDATE` frame.

### `h2EncodeGoaway`

```up
func h2EncodeGoaway(lastStreamId: int, errorCode: int) -> str
```

Encodes an RFC 9113 `GOAWAY` frame for graceful connection shutdown.

| Parameter | Description |
| --- | --- |
| `lastStreamId` | Highest peer stream ID accepted. |
| `errorCode` | RFC 9113 error code (`0` = NO_ERROR). |

**Returns:** Encoded `GOAWAY` frame.

### `h2EncodeRstStream`

```up
func h2EncodeRstStream(streamId: int, errorCode: int) -> str
```

Encodes an RFC 9113 `RST_STREAM` frame terminating a single stream.

| Parameter | Description |
| --- | --- |
| `streamId` | Target stream identifier. |
| `errorCode` | RFC 9113 error code (`0` = NO_ERROR, `8` = CANCEL). |

**Returns:** Encoded `RST_STREAM` frame.

### `hpackHuffCode`

```up
func hpackHuffCode(sym: int) -> int
```

Returns the RFC 7541 Appendix B Huffman code bit-pattern for ASCII byte `sym` (`-1` if unmapped).

| Parameter | Description |
| --- | --- |
| `sym` | ASCII byte value 0..127. |

**Returns:** Right-aligned Huffman code bits or -1.

### `hpackHuffLen`

```up
func hpackHuffLen(sym: int) -> int
```

Returns the RFC 7541 Appendix B Huffman code bit-length for ASCII byte `sym` (`0` if unmapped).

| Parameter | Description |
| --- | --- |
| `sym` | ASCII byte value 0..127. |

**Returns:** Code bit-length (5..24) or 0.

### `hpackDecodeHuffman`

```up
func hpackDecodeHuffman(raw: str) -> str
```

Decodes an RFC 7541 Appendix B Huffman-encoded byte string.

| Parameter | Description |
| --- | --- |
| `raw` | Huffman-encoded bytes. |

**Returns:** Decoded ASCII/UTF-8 string.

### `hpackStaticEntry`

```up
func hpackStaticEntry(idx: int) -> H2HeaderField
```

Looks up an RFC 7541 Appendix A static table entry (1..61) and returns an H2HeaderField.

| Parameter | Description |
| --- | --- |
| `idx` | 1-based HPACK static table index. |

**Returns:** Matching H2HeaderField (empty name if out of range).

### `hpackPutInt`

```up
func hpackPutInt(sb: StrBuf, prefixMask: int, prefixBits: int, value: int)
```

Encodes an RFC 7541 N-bit prefix integer into `sb`.

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `prefixMask` | High-bit tag pattern for the first byte. |
| `prefixBits` | Number of prefix bits (4..8). |
| `value` | Non-negative integer to encode. |

### `hpackPutStr`

```up
func hpackPutStr(sb: StrBuf, s: str)
```

Encodes a raw (non-Huffman) RFC 7541 length-prefixed string literal into `sb`.

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `s` | String value to encode. |

### `hpackReadInt`

```up
func hpackReadInt(buf: str, offset: int, prefixBits: int) -> List<int>
```

Decodes an RFC 7541 N-bit prefix integer starting at `offset`, returning `[value, nextOffset]`.

| Parameter | Description |
| --- | --- |
| `buf` | HPACK encoded block. |
| `offset` | Starting byte index. |
| `prefixBits` | Number of prefix bits (4..8). |

**Returns:** Two-element list `[decodedValue, nextOffset]`.

### `hpackReadStr`

```up
func hpackReadStr(buf: str, posBox: List<int>) -> str
```

Decodes an RFC 7541 string literal starting at `posBox[0]` and advances `posBox[0]`.

| Parameter | Description |
| --- | --- |
| `buf` | HPACK encoded block. |
| `posBox` | Single-element mutable list holding current byte cursor. |

**Returns:** Decoded string value.

### `hpackLookup`

```up
func hpackLookup(idx: int, dynNames: List<str>, dynVals: List<str>) -> H2HeaderField
```

Looks up an HPACK entry by 1-based index across static table (1..61) and connection dynamic table (62+).

| Parameter | Description |
| --- | --- |
| `idx` | 1-based HPACK index. |
| `dynNames` | Dynamic table names (newest at index 0). |
| `dynVals` | Dynamic table values (newest at index 0). |

**Returns:** Matching H2HeaderField.

### `hpackDynamicInsert`

```up
func hpackDynamicInsert(dynNames: List<str>, dynVals: List<str>, name: str, value: str)
```

Prepends a header entry into the connection HPACK dynamic table (bounded to 64 entries and 4096-byte RFC 7541 sizing).

| Parameter | Description |
| --- | --- |
| `dynNames` | Dynamic table names list. |
| `dynVals` | Dynamic table values list. |
| `name` | Header field name. |
| `value` | Header field value. |

### `hpackDecodeBlockWithLimit`

```up
func hpackDecodeBlockWithLimit(block: str, dynNames: List<str>, dynVals: List<str>, maxBytesBox: List<int>) -> List<H2HeaderField>
```

Decodes a complete RFC 7541 HPACK header block honoring dynamic table size updates (`001xxxxx`) and byte-budget eviction.

| Parameter | Description |
| --- | --- |
| `block` | Raw HPACK header block fragment. |
| `dynNames` | Per-connection HPACK dynamic table names. |
| `dynVals` | Per-connection HPACK dynamic table values. |
| `maxBytesBox` | Single-element list holding `[activeMaxTableBytes]` updated on `001xxxxx` instructions. |

**Returns:** Decoded list of H2HeaderField entries.

### `hpackDecodeBlock`

```up
func hpackDecodeBlock(block: str, dynNames: List<str>, dynVals: List<str>) -> List<H2HeaderField>
```

Decodes a complete RFC 7541 HPACK header block into a list of H2HeaderField entries (4096-byte table budget).

| Parameter | Description |
| --- | --- |
| `block` | Raw HPACK header block fragment. |
| `dynNames` | Per-connection HPACK dynamic table names. |
| `dynVals` | Per-connection HPACK dynamic table values. |

**Returns:** Decoded list of H2HeaderField entries.

### `hpackEncodeRequestHeaders`

```up
func hpackEncodeRequestHeaders(method: str, reqPath: str, authority: str, scheme: str, extraKeys: List<str>, extraVals: List<str>) -> str
```

Encodes a list of HTTP/2 request headers using RFC 7541 HPACK static indices and literal fields.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP method (`GET`, `POST`, etc.). |
| `reqPath` | Target request path including query string. |
| `authority` | Host/authority header value. |
| `scheme` | URL scheme (`http` or `https`). |
| `extraKeys` | Additional lowercase header names. |
| `extraVals` | Additional header values. |

**Returns:** HPACK-encoded header block bytes.

### `hpackEncodeResponseHeaders`

```up
func hpackEncodeResponseHeaders(res: HttpResponse, bodyLen: int) -> str
```

Encodes an HttpResponse header block using RFC 7541 HPACK static indices and literal fields.

| Parameter | Description |
| --- | --- |
| `res` | HttpResponse to serialize. |
| `bodyLen` | Exact response body length in bytes. |

**Returns:** HPACK-encoded response header block bytes.

### `h2EncodeResponseFramesChunked`

```up
func h2EncodeResponseFramesChunked(streamId: int, res: HttpResponse, maxFrameSize: int) -> str
```

Encodes a complete HTTP/2 response (`HEADERS` + chunked `DATA` frames obeying `maxFrameSize`) for `streamId`.

| Parameter | Description |
| --- | --- |
| `streamId` | Target client HTTP/2 stream identifier. |
| `res` | HttpResponse containing status, headers, and body. |
| `maxFrameSize` | Maximum DATA frame payload size (RFC default `16384`). |

**Returns:** Wire-ready concatenated HTTP/2 response frames.

### `h2EncodeResponseFrames`

```up
func h2EncodeResponseFrames(streamId: int, res: HttpResponse) -> str
```

Encodes a complete HTTP/2 response (`HEADERS` + optional `DATA` frames with `END_STREAM`) for `streamId`.

| Parameter | Description |
| --- | --- |
| `streamId` | Target client HTTP/2 stream identifier. |
| `res` | HttpResponse containing status, headers, and body. |

**Returns:** Wire-ready concatenated HTTP/2 response frames.

### `h2ExtractHeaderFragment`

```up
func h2ExtractHeaderFragment(flags: int, payload: str) -> str
```

Strips optional `PADDED` (0x8) and `PRIORITY` (0x20) fields from an RFC 9113 `HEADERS` frame payload.

| Parameter | Description |
| --- | --- |
| `flags` | HEADERS frame flags byte. |
| `payload` | Raw HEADERS frame payload. |

**Returns:** Header block fragment ready for HPACK decoding.

### `h2FieldsToRequest`

```up
func h2FieldsToRequest(fields: List<H2HeaderField>, body: str) -> HttpRequest
```

Converts decoded RFC 7541 HTTP/2 header fields and body into a standard uplift HttpRequest.

| Parameter | Description |
| --- | --- |
| `fields` | Decoded H2HeaderField list. |
| `body` | Accumulated stream DATA payload. |

**Returns:** Populated HttpRequest with `version="HTTP/2.0"`.

### `h2cUpgradeResponse`

```up
func h2cUpgradeResponse() -> str
```

Builds the HTTP/1.1 `101 Switching Protocols` response for RFC 9113 `Upgrade: h2c` cleartext upgrade.

**Returns:** Wire-ready 101 Switching Protocols header block.

