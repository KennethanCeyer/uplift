# Module `protocol.http2`

Source: `src/protocol/http2.up`

RFC 9113 HTTP/2 binary framing, RFC 7541 HPACK header compression (static table + Huffman decoding), flow-control session state, and h2c upgrade support.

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

Per-connection RFC 9113 HTTP/2 session tracking HPACK dynamic tables, multiplexed streams, and flow windows.

#### Fields

| Field | Declaration |
| --- | --- |
| `dynNames` | `dynNames: List<str>` |
| `dynVals` | `dynVals: List<str>` |
| `streamReqMethod` | `streamReqMethod: Map<int,str>` |
| `streamReqPath` | `streamReqPath: Map<int,str>` |
| `streamReqAuth` | `streamReqAuth: Map<int,str>` |
| `streamReqBody` | `streamReqBody: Map<int,str>` |
| `streamReqHeaders` | `streamReqHeaders: Map<int,List<H2HeaderField>>` |
| `lastStreamId` | `lastStreamId: int` |
| `maxFrameSize` | `maxFrameSize: int` |
| `peerWindow` | `peerWindow: int` |
| `awaitingPreface` | `awaitingPreface: bool` |
| `closed` | `closed: bool` |

#### `init`

```up
func init()
```

Initializes a clean HTTP/2 connection session.

#### `onHeaders`

```up
func onHeaders(streamId: int, flags: int, payload: str) -> HttpRequest
```

Records a decoded HEADERS frame for `streamId` and returns a completed HttpRequest if `END_STREAM` was set.

| Parameter | Description |
| --- | --- |
| `streamId` | Client stream ID. |
| `flags` | HEADERS frame flags. |
| `payload` | Raw HEADERS frame payload. |

**Returns:** Completed HttpRequest when `END_STREAM` is set, otherwise `complete=false`.

#### `onData`

```up
func onData(streamId: int, flags: int, payload: str) -> HttpRequest
```

Appends a DATA frame payload to `streamId` and returns a completed HttpRequest when `END_STREAM` is set.

| Parameter | Description |
| --- | --- |
| `streamId` | Client stream ID. |
| `flags` | DATA frame flags. |
| `payload` | Raw DATA frame payload. |

**Returns:** Completed HttpRequest when `END_STREAM` is set, otherwise `complete=false`.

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

Checks whether `buf` is a non-empty strict prefix of the 24-byte HTTP/2 preface (still waiting for remaining bytes).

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
| `frameType` | Frame type code (`0`=DATA, `1`=HEADERS, `4`=SETTINGS, `6`=PING, `7`=GOAWAY, `8`=WINDOW_UPDATE). |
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

Returns the RFC 7541 Appendix B Huffman code bit-pattern for printable/common ASCII byte `sym` (`-1` if unmapped).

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

Decodes an RFC 7541 Appendix B Huffman-encoded byte string (used by both HTTP/2 HPACK and HTTP/3 QPACK).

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

Decodes an RFC 7541 string literal (raw or Huffman-coded) starting at `offset`, returning decoded text and advancing `posBox[0]`.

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

Prepends a header entry into the connection HPACK dynamic table (bounded to 64 entries).

| Parameter | Description |
| --- | --- |
| `dynNames` | Dynamic table names list. |
| `dynVals` | Dynamic table values list. |
| `name` | Header field name. |
| `value` | Header field value. |

### `hpackDecodeBlock`

```up
func hpackDecodeBlock(block: str, dynNames: List<str>, dynVals: List<str>) -> List<H2HeaderField>
```

Decodes a complete RFC 7541 HPACK header block into a list of H2HeaderField entries.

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

