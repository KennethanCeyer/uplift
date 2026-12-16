# Module `main`

Source: `src/main.up`

Command-line entrypoint for running uplift HTTP/HTTPS, static file, SSE, WebSocket, MCP, and raw TCP echo servers.

## Functions

### `printCliUsage`

```up
func printCliUsage()
```

Prints command-line usage instructions for the uplift server binary.

### `printRuntimeInfo`

```up
func printRuntimeInfo()
```

Prints host runtime capabilities detected by uplift (CPU cores, platform, native TLS availability, RSS).

