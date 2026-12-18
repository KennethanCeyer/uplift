# Module `protocol.hpack`

Source: `src/protocol/hpack.up`

RFC 7541 HPACK header compression engine: Appendix A static table, Appendix B Huffman decoder, dynamic table byte-size tracking and FIFO eviction, and request/response block codecs.

## Functions

### `hpackEntryBytes`

```up
func hpackEntryBytes(name: str, value: str) -> int
```

Returns the RFC 7541 Section 4.1 dynamic table entry byte size (`len(name) + len(value) + 32`).

| Parameter | Description |
| --- | --- |
| `name` | Header field name. |
| `value` | Header field value. |

**Returns:** Entry byte cost including the 32-byte RFC 7541 overhead.

### `hpackDynamicByteSize`

```up
func hpackDynamicByteSize(dynNames: List<str>, dynVals: List<str>) -> int
```

Computes the total current RFC 7541 byte size of all entries in the dynamic table.

| Parameter | Description |
| --- | --- |
| `dynNames` | Dynamic table names (newest at index 0). |
| `dynVals` | Dynamic table values (newest at index 0). |

**Returns:** Total table size in bytes.

### `hpackDynamicEvictTo`

```up
func hpackDynamicEvictTo(dynNames: List<str>, dynVals: List<str>, maxBytes: int)
```

Evicts oldest entries from the tail of the dynamic table until total byte size is `<= maxBytes`.

| Parameter | Description |
| --- | --- |
| `dynNames` | Dynamic table names (newest at index 0). |
| `dynVals` | Dynamic table values (newest at index 0). |
| `maxBytes` | Target maximum table size in bytes. |

### `hpackDynamicInsertSized`

```up
func hpackDynamicInsertSized(dynNames: List<str>, dynVals: List<str>, name: str, value: str, maxBytes: int)
```

Prepends `(name, value)` into the HPACK dynamic table obeying RFC 7541 Section 4.4 byte-size eviction against `maxBytes`.

| Parameter | Description |
| --- | --- |
| `dynNames` | Dynamic table names list. |
| `dynVals` | Dynamic table values list. |
| `name` | Header field name. |
| `value` | Header field value. |
| `maxBytes` | Active dynamic table byte limit (e.g. `4096`). |

### `hpackHuffCodeImpl`

```up
func hpackHuffCodeImpl(sym: int) -> int
```

Returns the RFC 7541 Appendix B Huffman code bit-pattern for printable/common ASCII byte `sym` (`-1` if unmapped).

| Parameter | Description |
| --- | --- |
| `sym` | ASCII byte value 0..127. |

**Returns:** Right-aligned Huffman code bits or -1.

### `hpackHuffLenImpl`

```up
func hpackHuffLenImpl(sym: int) -> int
```

Returns the RFC 7541 Appendix B Huffman code bit-length for ASCII byte `sym` (`0` if unmapped).

| Parameter | Description |
| --- | --- |
| `sym` | ASCII byte value 0..127. |

**Returns:** Code bit-length (5..24) or 0.

### `hpackDecodeHuffmanImpl`

```up
func hpackDecodeHuffmanImpl(raw: str) -> str
```

Decodes an RFC 7541 Appendix B Huffman-encoded byte string (used by HTTP/2 HPACK and HTTP/3 QPACK).

| Parameter | Description |
| --- | --- |
| `raw` | Huffman-encoded bytes. |

**Returns:** Decoded ASCII/UTF-8 string.

### `hpackStaticName`

```up
func hpackStaticName(idx: int) -> str
```

Looks up the name of an RFC 7541 Appendix A static table entry (1..61).

| Parameter | Description |
| --- | --- |
| `idx` | 1-based HPACK static table index. |

**Returns:** Lowercase header name or `""` if out of range.

### `hpackStaticValue`

```up
func hpackStaticValue(idx: int) -> str
```

Looks up the default value of an RFC 7541 Appendix A static table entry (1..61).

| Parameter | Description |
| --- | --- |
| `idx` | 1-based HPACK static table index. |

**Returns:** Preset static value (empty for name-only entries).

### `hpackPutIntImpl`

```up
func hpackPutIntImpl(sb: StrBuf, prefixMask: int, prefixBits: int, value: int)
```

Encodes an RFC 7541 N-bit prefix integer into `sb`.

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `prefixMask` | High-bit tag pattern for the first byte. |
| `prefixBits` | Number of prefix bits (4..8). |
| `value` | Non-negative integer to encode. |

### `hpackPutStrImpl`

```up
func hpackPutStrImpl(sb: StrBuf, s: str)
```

Encodes a raw (non-Huffman) RFC 7541 length-prefixed string literal into `sb`.

| Parameter | Description |
| --- | --- |
| `sb` | Destination StrBuf. |
| `s` | String value to encode. |

### `hpackEncodeTableSizeUpdate`

```up
func hpackEncodeTableSizeUpdate(newMaxSize: int) -> str
```

Encodes an RFC 7541 Section 6.3 Dynamic Table Size Update instruction (`001xxxxx`).

| Parameter | Description |
| --- | --- |
| `newMaxSize` | New maximum dynamic table size in bytes. |

**Returns:** Wire-encoded HPACK size update bytes.

### `hpackReadIntImpl`

```up
func hpackReadIntImpl(buf: str, offset: int, prefixBits: int) -> List<int>
```

Decodes an RFC 7541 N-bit prefix integer starting at `offset`, returning `[value, nextOffset]`.

| Parameter | Description |
| --- | --- |
| `buf` | HPACK encoded block. |
| `offset` | Starting byte index. |
| `prefixBits` | Number of prefix bits (4..8). |

**Returns:** Two-element list `[decodedValue, nextOffset]`.

### `hpackReadStrImpl`

```up
func hpackReadStrImpl(buf: str, posBox: List<int>) -> str
```

Decodes an RFC 7541 string literal (raw or Huffman-coded) starting at `posBox[0]` and advances `posBox[0]`.

| Parameter | Description |
| --- | --- |
| `buf` | HPACK encoded block. |
| `posBox` | Single-element mutable list holding current byte cursor. |

**Returns:** Decoded string value.

