# Module `mcp.mcp`

Source: `src/mcp/mcp.up`

First-class Model Context Protocol (MCP 2025-03-26) JSON-RPC 2.0 server supporting Streamable HTTP (`POST /mcp`) and stdio transports with tools, resources, and prompts.

## Classes

### `McpToolSpec`

```up
class McpToolSpec
```

Descriptor for a single MCP tool exposed via `tools/list` and invoked via `tools/call`.

#### Fields

| Field | Declaration |
| --- | --- |
| `name` | `name: str` |
| `description` | `description: str` |
| `inputSchemaJson` | `inputSchemaJson: str` |
| `callableId` | `callableId: int` |

#### `init`

```up
func init(name: str, description: str, inputSchemaJson: str)
```

Initializes an MCP tool specification.

| Parameter | Description |
| --- | --- |
| `name` | Unique tool identifier. |
| `description` | Human-readable tool purpose shown to AI agents. |
| `inputSchemaJson` | JSON Schema object describing accepted `arguments`. |

### `McpResourceSpec`

```up
class McpResourceSpec
```

Descriptor for a single MCP resource exposed via `resources/list` and `resources/read`.

#### Fields

| Field | Declaration |
| --- | --- |
| `uri` | `uri: str` |
| `name` | `name: str` |
| `description` | `description: str` |
| `mimeType` | `mimeType: str` |
| `staticContent` | `staticContent: str` |

#### `init`

```up
func init(uri: str, name: str, description: str, mimeType: str, staticContent: str)
```

Initializes an MCP resource specification.

| Parameter | Description |
| --- | --- |
| `uri` | Canonical resource URI (for example `uplift://openapi.json`). |
| `name` | Short display name. |
| `description` | Resource summary. |
| `mimeType` | MIME type such as `application/json` or `text/plain`. |
| `staticContent` | Optional inline resource text (overridable via `resolveResource`). |

### `McpPromptArg`

```up
class McpPromptArg
```

Argument descriptor for an MCP prompt template.

#### Fields

| Field | Declaration |
| --- | --- |
| `name` | `name: str` |
| `description` | `description: str` |
| `required` | `required: bool` |

#### `init`

```up
func init(name: str, description: str, required: bool)
```

Initializes a prompt argument descriptor.

### `McpPromptSpec`

```up
class McpPromptSpec
```

Descriptor for an MCP prompt template exposed via `prompts/list` and `prompts/get`.

#### Fields

| Field | Declaration |
| --- | --- |
| `name` | `name: str` |
| `description` | `description: str` |
| `template` | `template: str` |
| `arguments` | `arguments: List<McpPromptArg>` |

#### `init`

```up
func init(name: str, description: str, template: str)
```

Initializes an MCP prompt template using `{{arg}}` placeholders.

| Parameter | Description |
| --- | --- |
| `name` | Prompt identifier. |
| `description` | Prompt summary. |
| `template` | Prompt body containing optional `{{argName}}` placeholders. |

### `McpToolResult`

```up
class McpToolResult
```

Outcome returned by an MCP tool invocation.

#### Fields

| Field | Declaration |
| --- | --- |
| `text` | `text: str` |
| `isError` | `isError: bool` |

#### `init`

```up
func init(text: str, isError: bool)
```

Initializes a tool call result.

| Parameter | Description |
| --- | --- |
| `text` | Text or JSON payload returned in `content[0].text`. |
| `isError` | True when tool execution failed. |

### `McpHttpResponse`

```up
class McpHttpResponse
```

HTTP response envelope produced by `McpServer.handleHttpPost`.

#### Fields

| Field | Declaration |
| --- | --- |
| `statusCode` | `statusCode: int` |
| `body` | `body: str` |
| `sessionId` | `sessionId: str` |

#### `init`

```up
func init(statusCode: int, body: str, sessionId: str)
```

Initializes an MCP HTTP transport response.

### `McpServer`

```up
class McpServer
```

Extensible Model Context Protocol (MCP) server supporting tools, resources, prompts, Streamable HTTP, and stdio.

#### Fields

| Field | Declaration |
| --- | --- |
| `serverName` | `serverName: str` |
| `serverVersion` | `serverVersion: str` |
| `protocolVersion` | `protocolVersion: str` |
| `tools` | `tools: List<McpToolSpec>` |
| `toolIndex` | `toolIndex: Map<str,int>` |
| `resources` | `resources: List<McpResourceSpec>` |
| `resourceIndex` | `resourceIndex: Map<str,int>` |
| `prompts` | `prompts: List<McpPromptSpec>` |
| `promptIndex` | `promptIndex: Map<str,int>` |
| `sessions` | `sessions: Map<str,int>` |
| `openApiJson` | `openApiJson: str` |
| `routesJson` | `routesJson: str` |

#### `init`

```up
func init(name: str, version: str)
```

Initializes an McpServer with `name` and `version`.

| Parameter | Description |
| --- | --- |
| `name` | MCP server display name returned in `serverInfo.name`. |
| `version` | Semantic server version returned in `serverInfo.version`. |

#### `registerTool`

```up
func registerTool(spec: McpToolSpec)
```

Registers an MCP tool specification.

| Parameter | Description |
| --- | --- |
| `spec` | McpToolSpec instance. |

#### `registerResource`

```up
func registerResource(spec: McpResourceSpec)
```

Registers an MCP resource specification.

| Parameter | Description |
| --- | --- |
| `spec` | McpResourceSpec instance. |

#### `registerPrompt`

```up
func registerPrompt(spec: McpPromptSpec)
```

Registers an MCP prompt template specification.

| Parameter | Description |
| --- | --- |
| `spec` | McpPromptSpec instance. |

#### `invokeTool`

```up
func invokeTool(name: str, args: Json) -> McpToolResult
```

Executes a registered MCP tool by `name` and JSON `args`.

| Parameter | Description |
| --- | --- |
| `name` | Tool identifier. |
| `args` | JSON object of arguments passed by the client. |

**Returns:** McpToolResult containing text output or error state.

#### `resolveResource`

```up
func resolveResource(uri: str) -> str
```

Resolves resource text for `uri`.

| Parameter | Description |
| --- | --- |
| `uri` | Requested resource URI. |

**Returns:** Resource content string, or empty string if unknown.

#### `handleParsedRequest`

```up
func handleParsedRequest(req: Json) -> str
```

Handles a single parsed JSON-RPC 2.0 request object and returns the serialized JSON response (or `""` for notifications).

| Parameter | Description |
| --- | --- |
| `req` | Parsed JSON-RPC request object. |

**Returns:** Serialized JSON response string or empty string for notifications.

#### `handlePromptsRequest`

```up
func handlePromptsRequest(req: Json, method: str) -> str
```

Handles MCP `prompts/list` and `prompts/get` JSON-RPC 2.0 requests.

| Parameter | Description |
| --- | --- |
| `req` | Parsed JSON-RPC request object. |
| `method` | Method string (`prompts/list` or `prompts/get`). |

**Returns:** Serialized JSON-RPC response string.

#### `handleRawMessage`

```up
func handleRawMessage(raw: str) -> str
```

Handles a raw JSON-RPC 2.0 message string (single request or JSON-RPC batch array).

| Parameter | Description |
| --- | --- |
| `raw` | Raw JSON string. |

**Returns:** Serialized JSON response string, or `""` for notification-only payloads.

#### `handleHttpPost`

```up
func handleHttpPost(body: str, incomingSessionId: str) -> McpHttpResponse
```

Handles an MCP Streamable HTTP `POST /mcp` request, managing `Mcp-Session-Id` negotiation.

| Parameter | Description |
| --- | --- |
| `body` | Raw HTTP JSON body. |
| `incomingSessionId` | Optional `Mcp-Session-Id` header supplied by the client. |

**Returns:** McpHttpResponse with HTTP status code, JSON body, and active session ID.

#### `serveStdio`

```up
func serveStdio()
```

Runs a newline-delimited JSON-RPC 2.0 MCP server loop over standard input/output (`uplift mcp`).

## Functions

### `mcpCopyId`

```up
func mcpCopyId(resp: Json, req: Json)
```

Attaches the JSON-RPC 2.0 `id` field from `req` onto `resp`, preserving integer or string ID types.

| Parameter | Description |
| --- | --- |
| `resp` | Outgoing JSON-RPC response object. |
| `req` | Incoming JSON-RPC request object. |

### `mcpErrorJson`

```up
func mcpErrorJson(req: Json, code: int, message: str) -> str
```

Builds a JSON-RPC 2.0 error response string.

| Parameter | Description |
| --- | --- |
| `req` | Parsed request object (may be empty for parse errors). |
| `code` | JSON-RPC error code (for example `-32700`, `-32601`, `-32602`). |
| `message` | Error description. |

**Returns:** Serialized JSON-RPC error object.

### `mcpResultJson`

```up
func mcpResultJson(req: Json, resultObj: Json) -> str
```

Builds a JSON-RPC 2.0 success response string wrapping `resultObj`.

| Parameter | Description |
| --- | --- |
| `req` | Parsed request object. |
| `resultObj` | Result JSON node. |

**Returns:** Serialized JSON-RPC response object.

### `createBuiltInUpliftMcpServer`

```up
func createBuiltInUpliftMcpServer(openApiJson: str, routesJson: str) -> McpServer
```

Creates the built-in uplift framework MCP server exposing live health, route introspection, OpenAPI 3.1.0 spec, echo tool, resources, and API review prompt.

| Parameter | Description |
| --- | --- |
| `openApiJson` | Serialized OpenAPI 3.1.0 JSON string. |
| `routesJson` | Serialized route table JSON string. |

**Returns:** Configured McpServer instance ready for HTTP `POST /mcp` or stdio serving.

