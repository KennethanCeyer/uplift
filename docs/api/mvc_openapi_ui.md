# Module `mvc.openapi_ui`

Source: `src/mvc/openapi_ui.up`

Built-in interactive monochrome OpenAPI 3.1.0 / Swagger documentation UI HTML, CSS, and client script assets.

## Functions

### `openApiDocsHeadCss`

```up
func openApiDocsHeadCss() -> str
```

Returns the HTML document head and base monochrome CSS styles for the OpenAPI explorer.

**Returns:** HTML/CSS/JS asset fragment string.

### `openApiDocsLayoutBody`

```up
func openApiDocsLayoutBody() -> str
```

Returns the body markup, skip-to-content link, authorization bar, and operation containers.

**Returns:** HTML/CSS/JS asset fragment string.

### `openApiDocsScriptHelpers`

```up
func openApiDocsScriptHelpers() -> str
```

Returns client-side helper scripts for clipboard copy, ARIA announcements, JWT decoding, and JSON syntax highlighting.

**Returns:** HTML/CSS/JS asset fragment string.

### `openApiDocsScriptRenderA`

```up
func openApiDocsScriptRenderA() -> str
```

Returns the OpenAPI operation card rendering script (part 1).

**Returns:** HTML/CSS/JS asset fragment string.

### `openApiDocsScriptRenderB`

```up
func openApiDocsScriptRenderB() -> str
```

Returns the OpenAPI operation card rendering script (part 2).

**Returns:** HTML/CSS/JS asset fragment string.

### `openApiDocsScriptTryOutA`

```up
func openApiDocsScriptTryOutA() -> str
```

Returns the Try-It-Out live request execution and JSON formatting script (part 1).

**Returns:** HTML/CSS/JS asset fragment string.

### `openApiDocsScriptTryOutB`

```up
func openApiDocsScriptTryOutB() -> str
```

Returns the Try-It-Out keyboard shortcuts, filter, and bootstrap script (part 2).

**Returns:** HTML/CSS/JS asset fragment string.

### `renderOpenApiDocsHtml`

```up
func renderOpenApiDocsHtml(specPath: str) -> str
```

Renders the complete self-contained interactive OpenAPI 3.1.0 explorer HTML page pointing at `specPath`.

| Parameter | Description |
| --- | --- |
| `specPath` | URL path serving the OpenAPI JSON document (defaults to `/openapi.json`). |

**Returns:** Complete HTML document string.

