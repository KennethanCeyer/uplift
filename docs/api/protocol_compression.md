# Module `protocol.compression`

Source: `src/protocol/compression.up`

Pure-up RFC 1951 (Deflate), RFC 1952 (Gzip), and RFC 1950 (Zlib) HTTP response compression with Accept-Encoding content negotiation.

## Classes

### `DeflateBitWriter`

```up
class DeflateBitWriter
```

Bit-level LSB-first writer for RFC 1951 Deflate bitstreams.

#### Fields

| Field | Declaration |
| --- | --- |
| `buf` | `buf: StrBuf` |
| `bitBuf` | `bitBuf: int` |
| `bitCount` | `bitCount: int` |

#### `init`

```up
func init()
```

Initializes an empty Deflate bitstream writer.

#### `writeBits`

```up
func writeBits(val: int, numBits: int)
```

Writes the lowest `numBits` bits of `val` in LSB-first order.

| Parameter | Description |
| --- | --- |
| `val` | Unsigned integer value whose low bits are emitted. |
| `numBits` | Number of bits to write (`0..24`). |

#### `writeHuffmanBits`

```up
func writeHuffmanBits(code: int, numBits: int)
```

Writes `numBits` bits of `code` in MSB-first order (used for Huffman codes).

| Parameter | Description |
| --- | --- |
| `code` | Huffman code integer. |
| `numBits` | Bit width of the Huffman code. |

#### `writeFixedLitLen`

```up
func writeFixedLitLen(sym: int)
```

Emits a fixed Huffman literal or length symbol (`0..285`) per RFC 1951 section 3.2.6.

| Parameter | Description |
| --- | --- |
| `sym` | Symbol code in `0..285`. |

#### `writeFixedMatch`

```up
func writeFixedMatch(matchLen: int, dist: int)
```

Emits an LZ77 match length (`3..258`) and backward distance (`1..32768`) using fixed Huffman codes.

| Parameter | Description |
| --- | --- |
| `matchLen` | Match length in bytes (`3..258`). |
| `dist` | Backward distance in bytes (`1..32768`). |

#### `finish`

```up
func finish() -> str
```

Flushes any partial byte padded with zero bits and returns the encoded byte string.

**Returns:** Encoded raw Deflate byte string.

### `DecompressResult`

```up
class DecompressResult
```

Result of bounded HTTP payload decompression with explicit compression-bomb signaling.

#### Fields

| Field | Declaration |
| --- | --- |
| `ok` | `ok: bool` |
| `tooLarge` | `tooLarge: bool` |
| `data` | `data: str` |
| `error` | `error: str` |

#### `init`

```up
func init(ok: bool, tooLarge: bool, data: str, error: str)
```

Initializes a bounded decompression result.

| Parameter | Description |
| --- | --- |
| `ok` | True when decompression succeeded within all safety limits. |
| `tooLarge` | True when aborted due to output byte limit or compression-bomb ratio limit. |
| `data` | Decompressed payload bytes when `ok == true`. |
| `error` | Diagnostic error message when `ok == false`. |

### `DeflateBitReader`

```up
class DeflateBitReader
```

Bit-level LSB-first reader for bounded RFC 1951 Deflate decompression.

#### Fields

| Field | Declaration |
| --- | --- |
| `data` | `data: str` |
| `bytePos` | `bytePos: int` |
| `bitBuf` | `bitBuf: int` |
| `bitCount` | `bitCount: int` |
| `eof` | `eof: bool` |

#### `init`

```up
func init(raw: str, startOffset: int)
```

Initializes a bit reader over `raw` starting at `startOffset`.

| Parameter | Description |
| --- | --- |
| `raw` | Compressed byte buffer. |
| `startOffset` | Byte index where raw Deflate stream begins. |

#### `readBits`

```up
func readBits(numBits: int) -> int
```

Reads `numBits` bits in LSB-first order.

| Parameter | Description |
| --- | --- |
| `numBits` | Number of bits to read (`0..24`). |

**Returns:** Unsigned integer value of the read bits.

#### `readFixedLitLen`

```up
func readFixedLitLen() -> int
```

Reads a single fixed-Huffman literal/length symbol (`0..287`) per RFC 1951 section 3.2.6.

**Returns:** Decoded symbol code or `-1` on EOF/invalid bitstream.

#### `readFixedDist`

```up
func readFixedDist() -> int
```

Reads a 5-bit MSB-first fixed-Huffman distance code (`0..29`).

**Returns:** Distance symbol index or `-1` on EOF.

## Functions

### `httpCrc32`

```up
func httpCrc32(data: str) -> int
```

Computes the standard IEEE 802.3 CRC-32 checksum used by RFC 1952 Gzip.

| Parameter | Description |
| --- | --- |
| `data` | Input payload bytes. |

**Returns:** Unsigned 32-bit CRC-32 checksum.

### `httpAdler32`

```up
func httpAdler32(data: str) -> int
```

Computes the RFC 1950 Adler-32 checksum used by Zlib / HTTP `deflate`.

| Parameter | Description |
| --- | --- |
| `data` | Input payload bytes. |

**Returns:** Unsigned 32-bit Adler-32 checksum.

### `deflateIntoWriter`

```up
func deflateIntoWriter(data: str, bw: DeflateBitWriter)
```

Encodes `data` into `bw` as a raw RFC 1951 Deflate block using LZ77 matching and Fixed Huffman coding.

| Parameter | Description |
| --- | --- |
| `data` | Uncompressed input string/bytes. |
| `bw` | Target `DeflateBitWriter` receiving the encoded bitstream. |

### `httpDeflateRaw`

```up
func httpDeflateRaw(data: str) -> str
```

Compresses `data` into a raw RFC 1951 Deflate stream using LZ77 matching and Fixed Huffman coding.

| Parameter | Description |
| --- | --- |
| `data` | Uncompressed input string/bytes. |

**Returns:** Raw RFC 1951 Deflate byte string.

### `httpGzipCompress`

```up
func httpGzipCompress(data: str) -> str
```

Compresses `data` into an RFC 1952 Gzip payload (`Content-Encoding: gzip`).

| Parameter | Description |
| --- | --- |
| `data` | Uncompressed input payload. |

**Returns:** Gzip-compressed byte string with header, Deflate stream, CRC-32, and ISIZE trailer.

### `httpZlibCompress`

```up
func httpZlibCompress(data: str) -> str
```

Compresses `data` into an RFC 1950 Zlib payload (`Content-Encoding: deflate`).

| Parameter | Description |
| --- | --- |
| `data` | Uncompressed input payload. |

**Returns:** Zlib-compressed byte string with 2-byte header, Deflate stream, and big-endian Adler-32 trailer.

### `parseEncodingQValue`

```up
func parseEncodingQValue(token: str) -> int
```

Parses an HTTP `Accept-Encoding` quality value (scaled 0..1000) for one directive token.

| Parameter | Description |
| --- | --- |
| `token` | Single comma-separated directive such as `gzip;q=0.8`. |

**Returns:** Quality weight `0..1000` (defaults to `1000` when `;q=` is absent).

### `selectContentEncoding`

```up
func selectContentEncoding(acceptEncoding: str) -> str
```

Selects the preferred supported HTTP compression algorithm (`gzip` or `deflate`) from `Accept-Encoding`.

| Parameter | Description |
| --- | --- |
| `acceptEncoding` | Value of the request `Accept-Encoding` header. |

**Returns:** `"gzip"`, `"deflate"`, or `""` when compression is unsupported or rejected.

### `isCompressibleContentType`

```up
func isCompressibleContentType(contentType: str) -> bool
```

Reports whether a response `Content-Type` benefits from HTTP compression (skips already-compressed binary formats).

| Parameter | Description |
| --- | --- |
| `contentType` | Response `Content-Type` header string. |

**Returns:** True if compressible text/JSON/SVG/JS/XML/WASM media type.

### `compressHttpResponse`

```up
func compressHttpResponse(req: HttpRequest, res: HttpResponse, minBytes: int) -> bool
```

Conditionally compresses `res.body` using `gzip` or `deflate` when permitted by `req` and smaller than the raw body.

| Parameter | Description |
| --- | --- |
| `req` | Parsed HTTP request carrying `Accept-Encoding`. |
| `res` | Outbound `HttpResponse` to compress in place. |
| `minBytes` | Minimum payload size threshold in bytes (e.g. `256` or `1024`). |

**Returns:** True if the response body was compressed and headers were updated.

### `computeDecompressCap`

```up
func computeDecompressCap(compressedLen: int, maxOutBytes: int, maxRatio: int) -> int
```

Computes the effective byte cap for bounded decompression combining `maxOutBytes` and `maxExpansionRatio`.

| Parameter | Description |
| --- | --- |
| `compressedLen` | Input compressed byte count. |
| `maxOutBytes` | Absolute maximum output size in bytes. |
| `maxRatio` | Maximum allowed expansion ratio (e.g. `50` blocks >50x zip bombs; `0` disables ratio check). |

**Returns:** Effective upper byte limit for decompressed output.

### `httpDeflateDecompressBounded`

```up
func httpDeflateDecompressBounded(raw: str, startOffset: int, maxOutBytes: int, maxRatio: int) -> DecompressResult
```

Safely decompresses an RFC 1951 raw Deflate stream (stored + fixed Huffman) with strict output size and expansion-ratio bomb guards.

| Parameter | Description |
| --- | --- |
| `raw` | Raw Deflate byte stream. |
| `startOffset` | Byte index within `raw` where the Deflate stream starts. |
| `maxOutBytes` | Maximum allowed decompressed output length in bytes. |
| `maxRatio` | Maximum allowed expansion ratio (`0` disables ratio limit). |

**Returns:** `DecompressResult` indicating success or bomb/corruption rejection.

### `httpGzipDecompressBounded`

```up
func httpGzipDecompressBounded(raw: str, maxOutBytes: int, maxRatio: int) -> DecompressResult
```

Safely decompresses an RFC 1952 Gzip payload with header validation, CRC-32 check, and compression-bomb limits.

| Parameter | Description |
| --- | --- |
| `raw` | Gzip-encoded payload bytes. |
| `maxOutBytes` | Maximum permitted decompressed byte size. |
| `maxRatio` | Maximum permitted expansion ratio (`0` disables ratio limit). |

**Returns:** `DecompressResult` with `tooLarge == true` if a compression bomb is detected.

### `httpZlibDecompressBounded`

```up
func httpZlibDecompressBounded(raw: str, maxOutBytes: int, maxRatio: int) -> DecompressResult
```

Safely decompresses an RFC 1950 Zlib (`deflate`) payload with header validation, Adler-32 check, and compression-bomb limits.

| Parameter | Description |
| --- | --- |
| `raw` | Zlib-encoded payload bytes. |
| `maxOutBytes` | Maximum permitted decompressed byte size. |
| `maxRatio` | Maximum permitted expansion ratio (`0` disables ratio limit). |

**Returns:** `DecompressResult` with `tooLarge == true` if a compression bomb is detected.

