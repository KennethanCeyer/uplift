# Module `protocol.tls`

Source: `src/protocol/tls.up`

Native TLS 1.2 / 1.3 HTTPS transport powered by lazy-loaded OpenSSL via up C interop, supporting ALPN (h2 and http/1.1), SNI, optional mTLS client certificate verification, and deterministic scope cleanup.

## Classes

### `TlsConfig`

```up
class TlsConfig
```

TLS/HTTPS server configuration specifying PEM certificates, minimum TLS version, ALPN protocols, and optional mTLS verification.

#### Fields

| Field | Declaration |
| --- | --- |
| `enabled` | `enabled: bool` |
| `certFile` | `certFile: str` |
| `keyFile` | `keyFile: str` |
| `caFile` | `caFile: str` |
| `requireClientCert` | `requireClientCert: bool` |
| `minVersion` | `minVersion: str` |
| `alpnProtocols` | `alpnProtocols: List<str>` |
| `handshakeTimeoutMs` | `handshakeTimeoutMs: int` |

#### `init`

```up
func init(certFile: str, keyFile: str)
```

Initializes a TLS server configuration for `certFile` and `keyFile` with TLS 1.2+ and ALPN `["h2", "http/1.1"]`.

| Parameter | Description |
| --- | --- |
| `certFile` | Path to PEM certificate chain file. |
| `keyFile` | Path to PEM private key file. |

#### `withMinVersion`

```up
func withMinVersion(ver: str) -> TlsConfig
```

Sets the minimum accepted TLS protocol version (`"1.2"` or `"1.3"`).

| Parameter | Description |
| --- | --- |
| `ver` | Minimum TLS version string. |

**Returns:** This `TlsConfig` for fluent chaining.

#### `withMtls`

```up
func withMtls(caFile: str, required: bool) -> TlsConfig
```

Enables mutual TLS (mTLS) client certificate verification against `caFile`.

| Parameter | Description |
| --- | --- |
| `caFile` | Path to PEM CA bundle used to verify client certificates. |
| `required` | True to reject clients without a valid certificate (`SSL_VERIFY_FAIL_IF_NO_PEER_CERT`). |

**Returns:** This `TlsConfig` for fluent chaining.

#### `withAlpn`

```up
func withAlpn(protos: List<str>) -> TlsConfig
```

Configures the ordered ALPN protocol list offered during TLS handshakes (for example `["h2", "http/1.1"]` or `["http/1.1"]`).

| Parameter | Description |
| --- | --- |
| `protos` | Ordered list of ALPN protocol names. |

**Returns:** This `TlsConfig` for fluent chaining.

#### `withHandshakeTimeout`

```up
func withHandshakeTimeout(timeoutMs: int) -> TlsConfig
```

Sets the maximum time in milliseconds allowed for a client TLS handshake to complete.

| Parameter | Description |
| --- | --- |
| `timeoutMs` | Handshake timeout in milliseconds. |

**Returns:** This `TlsConfig` for fluent chaining.

#### `validate`

```up
func validate() -> str
```

Validates paths and TLS settings, returning an empty string when valid or an error diagnostic otherwise.

**Returns:** Empty string on success, or validation error description.

#### `toJson`

```up
func toJson() -> str
```

Serializes this TLS configuration to JSON for cross-worker `UpliftApp` transfer.

**Returns:** JSON string representation.

### `TlsConn`

```up
class TlsConn
```

Active OpenSSL TLS connection supporting binary-safe reads, writes, ALPN inspection, and deterministic cleanup via `with`.

#### Fields

| Field | Declaration |
| --- | --- |
| `fd` | `fd: int` |
| `sslPtr` | `sslPtr: Ptr` |
| `ownedCtxPtr` | `ownedCtxPtr: Ptr` |
| `ownsFd` | `ownsFd: bool` |
| `closed` | `closed: bool` |
| `lastReadStatus` | `lastReadStatus: int` |

#### `init`

```up
func init(fd: int, sslPtr: Ptr, ownedCtxPtr: Ptr, ownsFd: bool)
```

Wraps an already-handshaked OpenSSL `SSL*` session and underlying socket descriptor.

| Parameter | Description |
| --- | --- |
| `fd` | Underlying TCP socket descriptor. |
| `sslPtr` | Established OpenSSL `SSL*` pointer. |
| `ownedCtxPtr` | Client-owned `SSL_CTX*` to free on close, or `c.null()` for server-accepted connections. |
| `ownsFd` | True if `close()` should also close the underlying TCP socket fd. |

#### `isValid`

```up
func isValid() -> bool
```

Reports whether this TLS connection is open and backed by a valid OpenSSL session.

**Returns:** True if open and usable.

#### `read`

```up
func read(maxBytes: int) -> str
```

Reads up to `maxBytes` of decrypted plaintext from the TLS connection without blocking indefinitely.
Updates `lastStatus()` (`>0` bytes read, `0` clean EOF, `-2` would-block, `-1` error).

| Parameter | Description |
| --- | --- |
| `maxBytes` | Maximum byte count to read (`1..262144`). |

**Returns:** Decrypted byte string (empty on EOF, would-block, or error).

#### `lastStatus`

```up
func lastStatus() -> int
```

Returns the status code from the most recent `read()` call (`>0` bytes, `0` EOF, `-2` EAGAIN, `-1` error).

**Returns:** Status integer matching `net.lastStatus()` semantics.

#### `hasPending`

```up
func hasPending() -> bool
```

Reports whether OpenSSL currently holds additional decrypted bytes buffered inside this TLS session.

**Returns:** True if `SSL_pending > 0`.

#### `writeAll`

```up
func writeAll(data: str) -> int
```

Encrypts and writes all bytes of `data` to the TLS connection, retrying non-blocking `WANT_WRITE` / `WANT_READ`.

| Parameter | Description |
| --- | --- |
| `data` | Plaintext payload bytes (binary-safe). |

**Returns:** Total bytes written, or `-1` on TLS/socket error.

#### `writeHttpResponse`

```up
func writeHttpResponse(res: HttpResponse) -> int
```

Serializes and writes an `HttpResponse` (including static file streaming) over this TLS connection.

| Parameter | Description |
| --- | --- |
| `res` | Populated `HttpResponse` instance. |

**Returns:** Total plaintext bytes transmitted, or `-1` on error.

#### `alpnProtocol`

```up
func alpnProtocol() -> str
```

Returns the negotiated ALPN protocol string (such as `"h2"` or `"http/1.1"`), or `""` when none was negotiated.

**Returns:** Negotiated ALPN protocol identifier.

#### `tlsVersion`

```up
func tlsVersion() -> str
```

Returns the negotiated TLS protocol version string (for example `"TLSv1.3"` or `"TLSv1.2"`).

**Returns:** Negotiated TLS version string.

#### `cipherName`

```up
func cipherName() -> str
```

Returns the active TLS cipher suite name (for example `"TLS_AES_256_GCM_SHA384"`).

**Returns:** Cipher suite name string.

#### `peerVerified`

```up
func peerVerified() -> bool
```

Reports whether the peer certificate passed OpenSSL X.509 verification (`X509_V_OK`).

**Returns:** True if peer verification result is `0`.

#### `shutdown`

```up
func shutdown()
```

Sends a TLS `close_notify` alert to cleanly terminate the encrypted channel.

#### `close`

```up
func close()
```

Shuts down and frees the OpenSSL session (and owned context/socket if applicable) idempotently.

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor ensuring native OpenSSL handles never leak.

### `TlsServerContext`

```up
class TlsServerContext
```

Worker-local OpenSSL server TLS context holding loaded certificate chain, private key, ALPN list, and optional mTLS CA.

#### Fields

| Field | Declaration |
| --- | --- |
| `ctxPtr` | `ctxPtr: Ptr` |
| `alpnBufPtr` | `alpnBufPtr: Ptr` |
| `handshakeTimeoutMs` | `handshakeTimeoutMs: int` |
| `errMsg` | `errMsg: str` |
| `closed` | `closed: bool` |

#### `init`

```up
func init(cfg: TlsConfig)
```

Builds an OpenSSL server context from `cfg`, loading certificates, private key, minimum TLS version, mTLS CA, and ALPN callback.

| Parameter | Description |
| --- | --- |
| `cfg` | Validated `TlsConfig` instance. |

#### `isValid`

```up
func isValid() -> bool
```

Reports whether this TLS server context initialized cleanly and is ready to accept connections.

**Returns:** True if valid.

#### `lastError`

```up
func lastError() -> str
```

Returns the diagnostic initialization error message, or empty string on success.

**Returns:** Error message string.

#### `accept`

```up
func accept(clientFd: int) -> TlsConn?
```

Wraps an accepted TCP socket descriptor and performs the server-side TLS handshake (handling non-blocking retries).

| Parameter | Description |
| --- | --- |
| `clientFd` | Accepted client TCP socket descriptor. |

**Returns:** Established `TlsConn`, or `nil` on handshake failure/timeout.

#### `close`

```up
func close()
```

Frees the native OpenSSL `SSL_CTX*` and ALPN protocol buffer idempotently.

#### `deinit`

```up
func deinit()
```

Deterministic scope-exit destructor reclaiming OpenSSL context resources.

## Functions

### `sslTlsServerMethod`

```up
func sslTlsServerMethod() -> Ptr
```

OpenSSL `TLS_server_method()` FFI binding returning the flexible server TLS method descriptor.

### `sslTlsClientMethod`

```up
func sslTlsClientMethod() -> Ptr
```

OpenSSL `TLS_client_method()` FFI binding returning the flexible client TLS method descriptor.

### `sslCtxNew`

```up
func sslCtxNew(method: Ptr) -> Ptr
```

OpenSSL `SSL_CTX_new()` FFI binding allocating a TLS context.

### `sslCtxFree`

```up
func sslCtxFree(ctx: Ptr)
```

OpenSSL `SSL_CTX_free()` FFI binding freeing a TLS context.

### `sslCtxUseCertChainFile`

```up
func sslCtxUseCertChainFile(ctx: Ptr, certFile: str) -> int32
```

OpenSSL `SSL_CTX_use_certificate_chain_file()` FFI binding loading a PEM certificate chain.

### `sslCtxUsePrivateKeyFile`

```up
func sslCtxUsePrivateKeyFile(ctx: Ptr, keyFile: str, fileType: int32) -> int32
```

OpenSSL `SSL_CTX_use_PrivateKey_file()` FFI binding loading a PEM private key.

### `sslCtxCheckPrivateKey`

```up
func sslCtxCheckPrivateKey(ctx: Ptr) -> int32
```

OpenSSL `SSL_CTX_check_private_key()` FFI binding verifying that key and certificate match.

### `sslCtxCtrl`

```up
func sslCtxCtrl(ctx: Ptr, cmd: int32, larg: int64, parg: Ptr) -> int64
```

OpenSSL `SSL_CTX_ctrl()` FFI binding configuring protocol versions and context modes.

### `sslCtxLoadVerifyLocations`

```up
func sslCtxLoadVerifyLocations(ctx: Ptr, caFile: str, caPath: Ptr) -> int32
```

OpenSSL `SSL_CTX_load_verify_locations()` FFI binding loading trusted CA certificates for verification.

### `sslCtxSetDefaultVerifyPaths`

```up
func sslCtxSetDefaultVerifyPaths(ctx: Ptr) -> int32
```

OpenSSL `SSL_CTX_set_default_verify_paths()` FFI binding loading OS default CA roots.

### `sslCtxSetVerify`

```up
func sslCtxSetVerify(ctx: Ptr, mode: int32, cb: Ptr)
```

OpenSSL `SSL_CTX_set_verify()` FFI binding configuring peer certificate verification mode.

### `sslCtxSetAlpnSelectCb`

```up
func sslCtxSetAlpnSelectCb(ctx: Ptr, cb: Ptr, arg: Ptr)
```

OpenSSL `SSL_CTX_set_alpn_select_cb()` FFI binding registering server-side ALPN negotiation callback.

### `sslSelectNextProto`

```up
func sslSelectNextProto(outP: Ptr, outLenP: Ptr, serverP: Ptr, serverLen: uint32, clientP: Ptr, clientLen: uint32) -> int32
```

OpenSSL `SSL_select_next_proto()` FFI binding selecting the mutually supported ALPN protocol.

### `sslNew`

```up
func sslNew(ctx: Ptr) -> Ptr
```

OpenSSL `SSL_new()` FFI binding allocating a per-connection TLS session.

### `sslFree`

```up
func sslFree(ssl: Ptr)
```

OpenSSL `SSL_free()` FFI binding freeing a per-connection TLS session.

### `sslSetFd`

```up
func sslSetFd(ssl: Ptr, fd: int32) -> int32
```

OpenSSL `SSL_set_fd()` FFI binding attaching a socket descriptor to a TLS session.

### `sslAccept`

```up
func sslAccept(ssl: Ptr) -> int32
```

OpenSSL `SSL_accept()` FFI binding performing the server-side TLS handshake.

### `sslConnect`

```up
func sslConnect(ssl: Ptr) -> int32
```

OpenSSL `SSL_connect()` FFI binding performing the client-side TLS handshake.

### `sslRead`

```up
func sslRead(ssl: Ptr, buf: Ptr, num: int32) -> int32
```

OpenSSL `SSL_read()` FFI binding reading decrypted plaintext bytes from a TLS session.

### `sslWrite`

```up
func sslWrite(ssl: Ptr, buf: Ptr, num: int32) -> int32
```

OpenSSL `SSL_write()` FFI binding encrypting and writing plaintext bytes to a TLS session.

### `sslShutdown`

```up
func sslShutdown(ssl: Ptr) -> int32
```

OpenSSL `SSL_shutdown()` FFI binding sending a TLS `close_notify` alert.

### `sslGetError`

```up
func sslGetError(ssl: Ptr, retCode: int32) -> int32
```

OpenSSL `SSL_get_error()` FFI binding classifying non-blocking I/O retry conditions.

### `sslPending`

```up
func sslPending(ssl: Ptr) -> int32
```

OpenSSL `SSL_pending()` FFI binding returning buffered decrypted byte count.

### `sslCtrl`

```up
func sslCtrl(ssl: Ptr, cmd: int32, larg: int64, parg: Ptr) -> int64
```

OpenSSL `SSL_ctrl()` FFI binding configuring SNI hostname and per-session options.

### `sslGetVersion`

```up
func sslGetVersion(ssl: Ptr) -> str
```

OpenSSL `SSL_get_version()` FFI binding returning the negotiated TLS protocol string (e.g. `TLSv1.3`).

### `sslGetCurrentCipher`

```up
func sslGetCurrentCipher(ssl: Ptr) -> Ptr
```

OpenSSL `SSL_get_current_cipher()` FFI binding returning the active cipher descriptor pointer.

### `sslCipherGetName`

```up
func sslCipherGetName(cipher: Ptr) -> str
```

OpenSSL `SSL_CIPHER_get_name()` FFI binding returning the cipher suite name string.

### `sslGet0AlpnSelected`

```up
func sslGet0AlpnSelected(ssl: Ptr, dataOut: Ptr, lenOut: Ptr)
```

OpenSSL `SSL_get0_alpn_selected()` FFI binding inspecting the negotiated ALPN protocol.

### `sslSetAlpnProtos`

```up
func sslSetAlpnProtos(ssl: Ptr, protos: Ptr, protosLen: uint32) -> int32
```

OpenSSL `SSL_set_alpn_protos()` FFI binding advertising client ALPN protocol preferences.

### `sslGetVerifyResult`

```up
func sslGetVerifyResult(ssl: Ptr) -> int64
```

OpenSSL `SSL_get_verify_result()` FFI binding returning X.509 peer verification status (`0` = `X509_V_OK`).

### `tlsAlpnSelectCallback`

```up
func tlsAlpnSelectCallback(ssl: Ptr, outP: Ptr, outLenP: Ptr, inP: Ptr, inLen: uint32, arg: Ptr) -> int32
```

Thread-safe C callback invoked by OpenSSL during server TLS handshake to select a mutually supported ALPN protocol.

| Parameter | Description |
| --- | --- |
| `ssl` | Active OpenSSL `SSL*` pointer. |
| `outP` | Output pointer receiving selected protocol bytes. |
| `outLenP` | Output byte receiving selected protocol length. |
| `inP` | Client-offered ALPN wire list pointer. |
| `inLen` | Client-offered ALPN wire list byte length. |
| `arg` | Raw `c.malloc` buffer containing `[u32 len | wire bytes]`. |

**Returns:** `0` (`SSL_TLSEXT_ERR_OK`) when negotiated, or `3` (`SSL_TLSEXT_ERR_NOACK`) otherwise.

### `tlsLibraryChain`

```up
func tlsLibraryChain() -> str
```

Returns the cross-platform shared library fallback chain used to locate OpenSSL `libssl`.

**Returns:** Pipe-delimited shared library search chain.

### `tlsAvailable`

```up
func tlsAvailable() -> bool
```

Reports whether OpenSSL `libssl` is dynamically loadable on the current host for native TLS/HTTPS.
Pre-loads sibling `libcrypto` on Windows when present so `libssl` resolves its dependency reliably.

**Returns:** True if native OpenSSL TLS termination is available.

### `tlsMinVersionCode`

```up
func tlsMinVersionCode(versionStr: str) -> int
```

Maps a minimum TLS version label (`"1.2"` or `"1.3"`) to its RFC wire version integer.

| Parameter | Description |
| --- | --- |
| `versionStr` | Version string (`"1.2"` or `"1.3"`). |

**Returns:** `0x0303` (`771`) for TLS 1.2 or `0x0304` (`772`) for TLS 1.3.

### `encodeAlpnWire`

```up
func encodeAlpnWire(protocols: List<str>) -> str
```

Encodes a list of ALPN protocol identifiers (such as `["h2", "http/1.1"]`) into RFC 7301 length-prefixed wire format.

| Parameter | Description |
| --- | --- |
| `protocols` | Ordered list of protocol names (most preferred first). |

**Returns:** Wire-encoded ALPN byte string.

### `parseTlsConfigJson`

```up
func parseTlsConfigJson(cfgJson: str) -> TlsConfig
```

Deserializes a `TlsConfig` from JSON produced by `TlsConfig.toJson()`.

| Parameter | Description |
| --- | --- |
| `cfgJson` | Serialized TLS JSON string. |

**Returns:** Reconstructed `TlsConfig`.

### `tlsConnect`

```up
func tlsConnect(host: str, port: int, alpn: List<str>, insecureSkipVerify: bool, caFile: str) -> TlsConn?
```

Opens an outbound TLS 1.2/1.3 client connection to `host:port` with SNI, ALPN, and optional CA verification.

| Parameter | Description |
| --- | --- |
| `host` | Target server hostname or IPv4 address (also sent as TLS SNI when non-empty). |
| `port` | Target server TCP port. |
| `alpn` | Ordered list of client ALPN protocol preferences (for example `["h2", "http/1.1"]`). |
| `insecureSkipVerify` | True to skip server certificate chain validation (useful for localhost self-signed dev/test certs). |
| `caFile` | Optional PEM CA file path for verifying the server certificate (empty uses OS default roots when verifying). |

**Returns:** Established `TlsConn` owning the socket, or `nil` on connection or handshake failure.

