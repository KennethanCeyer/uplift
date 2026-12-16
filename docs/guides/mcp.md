# Model Context Protocol (MCP) Server

`uplift` includes a native [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server implementation (`src/mcp/mcp.up`) conforming to protocol version `2025-03-26`. It exposes the same tool, resource, and prompt registry over two transports:

1. **Streamable HTTP (`POST /mcp`)** served directly inside the `uplift` HTTP event loop with `Mcp-Session-Id` negotiation and JSON-RPC 2.0 single and batch dispatch.
2. **Stdio CLI (`uplift mcp`)** for local AI coding agents and desktop MCP hosts over newline-delimited JSON-RPC on `stdin`/`stdout`.

## Supported JSON-RPC 2.0 Methods

| Method | Response | Description |
| --- | --- | --- |
| `initialize` | `200` + `Mcp-Session-Id` | Negotiates protocol version `2025-03-26`, server info, and capabilities (`tools`, `resources`, `prompts`) |
| `notifications/initialized` | `202` (HTTP) / silent (stdio) | Client readiness notification |
| `ping` | `{}` | Liveness check |
| `tools/list` | `{ "tools": [...] }` | Lists registered tools and their JSON Schema `inputSchema` definitions |
| `tools/call` | `{ "content": [...], "isError": bool }` | Executes a tool by name with structured JSON arguments |
| `resources/list` | `{ "resources": [...] }` | Lists readable server resources and MIME types |
| `resources/read` | `{ "contents": [...] }` | Reads a resource by URI |
| `prompts/list` | `{ "prompts": [...] }` | Lists reusable prompt templates and argument definitions |
| `prompts/get` | `{ "description": ..., "messages": [...] }` | Renders a prompt template with `{{arg}}` interpolation |

## Built-In Server Capabilities

Out of the box, `createBuiltInUpliftMcpServer` registers:

- **Tools:** `uplift_health`, `uplift_list_routes`, `uplift_openapi_spec`, and `uplift_echo`
- **Resources:** `uplift://openapi.json` (`application/json`) and `uplift://routes` (`application/json`)
- **Prompts:** `api_review` (accepts `focus` argument to generate a structured API design review prompt)

## Streamable HTTP Usage (`POST /mcp`)

Start the server and initialize an MCP session:

```bash
./uplift serve --host 127.0.0.1 --port 8080 --workers 1
```

```bash
# 1. Initialize and inspect the Mcp-Session-Id response header
curl -i -X POST http://127.0.0.1:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}'

# 2. List available tools
curl -s -X POST http://127.0.0.1:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'

# 3. Call a tool
curl -s -X POST http://127.0.0.1:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"uplift_echo","arguments":{"message":"hello mcp"}}}'

# 4. Read the live OpenAPI 3.1.0 resource
curl -s -X POST http://127.0.0.1:8080/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":4,"method":"resources/read","params":{"uri":"uplift://openapi.json"}}'
```

You can also test `POST /mcp` interactively from the browser inside `/docs` under the `mcp` tag using the pre-filled JSON-RPC request body editor.

## Stdio Transport (`uplift mcp`)

Run `uplift mcp` directly for local MCP hosts:

```bash
printf '%s\n%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"cli","version":"1.0"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  | ./uplift mcp
```

Example MCP host configuration (for Claude Desktop, Cursor, Antigravity, or any MCP-compatible client):

```json
{
  "mcpServers": {
    "uplift": {
      "command": "/usr/local/bin/uplift",
      "args": ["mcp"]
    }
  }
}
```

## Registering Custom Tools, Resources, and Prompts

Build a domain-specific MCP server in `up` using `McpServer`:

```up
import McpServer, McpToolSpec, McpResourceSpec, McpPromptSpec, McpPromptArg from mcp.mcp

srv = McpServer("orders-mcp", "1.0.0")

tool = McpToolSpec(
    "lookup_order",
    "Fetch order status by ID",
    "{\"type\":\"object\",\"properties\":{\"order_id\":{\"type\":\"string\"}},\"required\":[\"order_id\"]}"
)
srv.registerTool(tool)

srv.registerResource(McpResourceSpec(
    "orders://schema",
    "Order Schema",
    "JSON Schema for order documents",
    "application/json",
    "{\"type\":\"object\"}"
))

prompt = McpPromptSpec(
    "triage_order",
    "Generate an order triage checklist",
    "Inspect order {{order_id}} for payment and shipping anomalies."
)
prompt.arguments.push(McpPromptArg("order_id", "Order identifier", true))
srv.registerPrompt(prompt)

// Serve over stdio:
srv.serveStdio()
```

Override `invokeTool(name: str, args: Json) -> McpToolResult` or `resolveResource(uri: str) -> str` on a custom `McpServer` subclass (or wire `srv.handleHttpPost(body, sessionId)` into an HTTP route) to back tools and resources with live application state.

## API Reference

- Module Reference: [docs/api/mcp_mcp.md](../api/mcp_mcp.md)
- Complete Framework Reference: [docs/REFERENCE.md](../REFERENCE.md)
