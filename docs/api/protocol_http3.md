# Module `protocol.http3`

Source: `src/protocol/http3.up`

RFC 9114 HTTP/3 framing, RFC 9204 QPACK static header codec, RFC 9000 QUIC v1 variable-length integer & packet header codecs, and RFC 7838 Alt-Svc discovery.

## Classes

### `QuicVarint`

```up
class QuicVarint
```

Decoded RFC 9000 variable-length integer result.

#### Fields

| Field | Declaration |
| --- | --- |
| `ok` | `ok: bool` |
| `value` | `value: int` |
| `nextOffset` | `nextOffset: int` |

#### `init`

```up
func init()
```

Initializes an empty QuicVarint result.

### `QuicPacketHeader`

```up
class QuicPacketHeader
```

Parsed RFC 9000 QUIC packet header (Long Header Initial/0-RTT/Handshake/Retry or Short Header 1-RTT).

#### Fields

| Field | Declaration |
| --- | --- |
| `valid` | `valid: bool` |
| `isLongHeader` | `isLongHeader: bool` |
| `packetType` | `packetType: int` |
| `version` | `version: int` |
| `dcid` | `dcid: str` |
| `scid` | `scid: str` |
| `headerBytes` | `headerBytes: int` |

#### `init`

```up
func init()
```

Initializes an empty QuicPacketHeader.

### `H3Frame`

```up
class H3Frame
```

Decoded RFC 9114 HTTP/3 binary frame (`DATA=0x00`, `HEADERS=0x01`, `SETTINGS=0x04`, `GOAWAY=0x07`, etc.).

#### Fields

| Field | Declaration |
| --- | --- |
| `complete` | `complete: bool` |
| `valid` | `valid: bool` |
| `frameType` | `frameType: int` |
| `payload` | `payload: str` |
| `consumedBytes` | `consumedBytes: int` |

#### `init`

```up
func init()
```

Initializes an incomplete H3Frame.

## Functions

### `h3AltSvcHeader`

```up
func h3AltSvcHeader(port: int, maxAgeSec: int) -> str
```

Formats an RFC 7838 `Alt-Svc` header advertising HTTP/3 (`h3`) on UDP `port` for `maxAgeSec` seconds.

| Parameter | Description |
| --- | --- |
| `port` | UDP port serving HTTP/3 / QUIC v1. |
| `maxAgeSec` | Cache duration in seconds (default 86400 when <= 0). |

**Returns:** Formatted `Alt-Svc` header value such as `h3=":443"; ma=86400`.

### `quicEncodeVarint`

```up
func quicEncodeVarint(val: int) -> str
```

Encodes a non-negative integer using RFC 9000 Section 16 QUIC variable-length integer encoding (1, 2, 4, or 8 bytes).

| Parameter | Description |
| --- | --- |
| `val` | Non-negative integer in range `0 .. 4611686018427387903`. |

**Returns:** Encoded varint byte string.

### `quicDecodeVarint`

```up
func quicDecodeVarint(buf: str, offset: int) -> QuicVarint
```

Decodes an RFC 9000 variable-length integer starting at `offset` in `buf`.

| Parameter | Description |
| --- | --- |
| `buf` | Binary input buffer. |
| `offset` | Starting byte index. |

**Returns:** Decoded QuicVarint (`ok=false` if buffer truncated).

### `quicParseHeader`

```up
func quicParseHeader(datagram: str) -> QuicPacketHeader
```

Parses an RFC 9000 QUIC packet header (Long Header or Short Header) from `datagram`.

| Parameter | Description |
| --- | --- |
| `datagram` | Raw UDP datagram bytes. |

**Returns:** Populated QuicPacketHeader.

### `quicEncodeLongHeader`

```up
func quicEncodeLongHeader(packetType: int, dcid: str, scid: str) -> str
```

Encodes an RFC 9000 QUIC v1 Long Header prefix (`version=0x00000001`).

| Parameter | Description |
| --- | --- |
| `packetType` | Long packet type (`0`=Initial, `1`=0-RTT, `2`=Handshake, `3`=Retry). |
| `dcid` | Destination Connection ID bytes (0..20 bytes). |
| `scid` | Source Connection ID bytes (0..20 bytes). |

**Returns:** Encoded QUIC v1 Long Header bytes.

### `quicBuildVersionNegotiation`

```up
func quicBuildVersionNegotiation(clientScid: str, clientDcid: str) -> str
```

Builds an RFC 9000 Section 17.2.1 Version Negotiation packet advertising QUIC v1 (`0x00000001`) and QUIC v2 (`0x6b3343cf`).

| Parameter | Description |
| --- | --- |
| `clientScid` | Client's Source Connection ID (echoed as server DCID). |
| `clientDcid` | Client's Destination Connection ID (echoed as server SCID). |

**Returns:** Wire-ready QUIC Version Negotiation UDP datagram.

### `h3EncodeFrame`

```up
func h3EncodeFrame(frameType: int, payload: str) -> str
```

Encodes a single RFC 9114 HTTP/3 binary frame (`Type (varint) || Length (varint) || Payload`).

| Parameter | Description |
| --- | --- |
| `frameType` | HTTP/3 frame type (`0`=DATA, `1`=HEADERS, `4`=SETTINGS, `7`=GOAWAY). |
| `payload` | Binary frame payload bytes. |

**Returns:** Wire-ready HTTP/3 frame bytes.

### `h3DecodeFrame`

```up
func h3DecodeFrame(buf: str) -> H3Frame
```

Decodes the next complete RFC 9114 HTTP/3 frame from `buf` starting at byte 0.

| Parameter | Description |
| --- | --- |
| `buf` | Binary HTTP/3 stream buffer. |

**Returns:** Decoded H3Frame (`complete=false` when awaiting more bytes).

### `h3EncodeSettings`

```up
func h3EncodeSettings(maxFieldSectionSize: int, qpackMaxTableCapacity: int) -> str
```

Encodes an RFC 9114 HTTP/3 `SETTINGS` frame advertising QPACK capacity and max field section size.

| Parameter | Description |
| --- | --- |
| `maxFieldSectionSize` | Maximum uncompressed header section size in bytes (e.g. 65536). |
| `qpackMaxTableCapacity` | QPACK dynamic table capacity (0 for static-only zero-HOL-blocking mode). |

**Returns:** Encoded HTTP/3 `SETTINGS` frame bytes.

### `h3EncodeGoaway`

```up
func h3EncodeGoaway(lastId: int) -> str
```

Encodes an RFC 9114 HTTP/3 `GOAWAY` frame carrying the final accepted stream/push ID.

| Parameter | Description |
| --- | --- |
| `lastId` | Highest stream or push ID processed. |

**Returns:** Encoded HTTP/3 `GOAWAY` frame bytes.

### `qpackStaticEntry`

```up
func qpackStaticEntry(idx: int) -> H2HeaderField
```

Looks up an RFC 9204 Appendix A QPACK static table entry (common indices 0..98).

| Parameter | Description |
| --- | --- |
| `idx` | 0-based QPACK static table index. |

**Returns:** Matching H2HeaderField (empty name if unmapped).

### `qpackPutLiteral`

```up
func qpackPutLiteral(sb: StrBuf, name: str, val: str)
```

Encodes an RFC 9204 QPACK literal field line with literal name (`001 N H NameLen(3+) || Name || H ValLen(7+) || Val`).

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `name` | Lowercase header field name. |
| `val` | Header field value. |

### `qpackPutNameRef`

```up
func qpackPutNameRef(sb: StrBuf, staticIdx: int, val: str)
```

Encodes an RFC 9204 QPACK static-name literal field line (`01 N T=1 NameIdx(4+) || H ValLen(7+) || Val`).

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `staticIdx` | QPACK static table index for the header name. |
| `val` | Header field value. |

### `qpackEncodeRequestHeaders`

```up
func qpackEncodeRequestHeaders(method: str, reqPath: str, authority: str, scheme: str, extraKeys: List<str>, extraVals: List<str>) -> str
```

Encodes HTTP/3 request headers into an RFC 9204 QPACK static-table field section (Required Insert Count = 0).

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP method. |
| `reqPath` | Target path including query string. |
| `authority` | Host authority string. |
| `scheme` | URL scheme (`https` or `http`). |
| `extraKeys` | Additional lowercase header names. |
| `extraVals` | Additional header values. |

**Returns:** QPACK-encoded field section bytes.

### `qpackEncodeResponseHeaders`

```up
func qpackEncodeResponseHeaders(res: HttpResponse, bodyLen: int) -> str
```

Encodes an HttpResponse into an RFC 9204 QPACK static-table response field section (Required Insert Count = 0).

| Parameter | Description |
| --- | --- |
| `res` | HttpResponse to serialize. |
| `bodyLen` | Exact response body length in bytes. |

**Returns:** QPACK-encoded response field section bytes.

### `qpackDecodeFieldSection`

```up
func qpackDecodeFieldSection(section: str) -> List<H2HeaderField>
```

Decodes an RFC 9204 QPACK static-table field section into a list of H2HeaderField entries.

| Parameter | Description |
| --- | --- |
| `section` | Raw QPACK field section bytes (starting with 2-byte prefix). |

**Returns:** Decoded list of H2HeaderField entries.

### `h3DecodeRequestStream`

```up
func h3DecodeRequestStream(streamBytes: str) -> HttpRequest
```

Decodes a complete RFC 9114 HTTP/3 request stream (`HEADERS` + optional `DATA` frames) into a standard HttpRequest.

| Parameter | Description |
| --- | --- |
| `streamBytes` | Concatenated HTTP/3 request stream bytes. |

**Returns:** Populated HttpRequest with `version="HTTP/3.0"` (`valid=false` if no HEADERS frame present).

### `h3EncodeResponseStream`

```up
func h3EncodeResponseStream(res: HttpResponse) -> str
```

Encodes an HttpResponse into RFC 9114 HTTP/3 `HEADERS` + optional `DATA` stream frames.

| Parameter | Description |
| --- | --- |
| `res` | HttpResponse containing status, headers, and body. |

**Returns:** Wire-ready HTTP/3 response stream bytes.

### `h3InspectQuicDatagram`

```up
func h3InspectQuicDatagram(datagram: str) -> str
```

Handles an incoming QUIC/HTTP3 UDP datagram: answers unsupported QUIC versions with RFC 9000 Version Negotiation or extracts HTTP/3 frames for direct H3 datagram exchanges.

| Parameter | Description |
| --- | --- |
| `datagram` | Raw UDP datagram bytes. |

**Returns:** Reply datagram bytes (Version Negotiation or empty when no immediate datagram reply applies).

