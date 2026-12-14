# Module `routing.router`

Source: `src/routing/router.up`

High-speed HTTP router with O(1) static map fast path, dynamic `:param` and `*wildcard` segment matching, 405 Method Not Allowed detection, route groups, and upquery introspection.

## Classes

### `RouteMatch`

```up
class RouteMatch
```

Result of matching an incoming HTTP method and path against a Router.

#### Fields

| Field | Declaration |
| --- | --- |
| `matched` | `matched: bool` |
| `handlerId` | `handlerId: int` |
| `methodNotAllowed` | `methodNotAllowed: bool` |
| `allowedMethods` | `allowedMethods: str` |
| `params` | `params: Map<str,str>` |

#### `init`

```up
func init()
```

Initializes an unmatched RouteMatch result.

### `CompiledRoute`

```up
class CompiledRoute
```

Pre-compiled dynamic route entry storing parsed segment kinds and parameter names.

#### Fields

| Field | Declaration |
| --- | --- |
| `handlerId` | `handlerId: int` |
| `method` | `method: str` |
| `pattern` | `pattern: str` |
| `tag` | `tag: str` |
| `priority` | `priority: int` |
| `segKinds` | `segKinds: list<int>` |
| `segVals` | `segVals: list<str>` |

#### `init`

```up
func init(handlerId: int, method: str, pattern: str, tag: str, priority: int)
```

Initializes a compiled dynamic route.

| Parameter | Description |
| --- | --- |
| `handlerId` | Unique dispatch identifier for the route handler. |
| `method` | Uppercase HTTP method verb. |
| `pattern` | Route path pattern containing `:param` or `*wildcard`. |
| `tag` | Logical group tag for documentation and introspection. |
| `priority` | Route matching priority. |

### `Router`

```up
class Router
```

High-performance HTTP router combining an O(1) static route map with dynamic `:param` and `*wildcard` segment matching.

#### Fields

| Field | Declaration |
| --- | --- |
| `staticRoutes` | `staticRoutes: Map<str,int>` |
| `staticPathMethods` | `staticPathMethods: Map<str,list<str>>` |
| `dynamicRoutes` | `dynamicRoutes: list<CompiledRoute>` |
| `routes` | `routes: list<RouteMeta>` |

#### `init`

```up
func init()
```

Initializes an empty Router.

#### `addRoute`

```up
func addRoute(method: str, pattern: str, handlerId: int, tag: str, priority: int) -> Router
```

Registers a route handler ID for `method` and `pattern` under `tag` with `priority`.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP method verb (`GET`, `POST`, etc.). |
| `pattern` | Path pattern such as `/users/:id` or `/static/*filepath`. |
| `handlerId` | Handler dispatch ID. |
| `tag` | Logical group or documentation tag. |
| `priority` | Matching priority (higher ranks earlier for dynamic routes). |

**Returns:** This Router for fluent chaining.

#### `get`

```up
func get(pattern: str, handlerId: int) -> Router
```

Registers a `GET` route handler ID.

| Parameter | Description |
| --- | --- |
| `pattern` | Route path pattern. |
| `handlerId` | Handler dispatch ID. |

**Returns:** This Router for fluent chaining.

#### `post`

```up
func post(pattern: str, handlerId: int) -> Router
```

Registers a `POST` route handler ID.

| Parameter | Description |
| --- | --- |
| `pattern` | Route path pattern. |
| `handlerId` | Handler dispatch ID. |

**Returns:** This Router for fluent chaining.

#### `put`

```up
func put(pattern: str, handlerId: int) -> Router
```

Registers a `PUT` route handler ID.

| Parameter | Description |
| --- | --- |
| `pattern` | Route path pattern. |
| `handlerId` | Handler dispatch ID. |

**Returns:** This Router for fluent chaining.

#### `del`

```up
func del(pattern: str, handlerId: int) -> Router
```

Registers a `DELETE` route handler ID.

| Parameter | Description |
| --- | --- |
| `pattern` | Route path pattern. |
| `handlerId` | Handler dispatch ID. |

**Returns:** This Router for fluent chaining.

#### `matchRoute`

```up
func matchRoute(method: str, path: str) -> RouteMatch
```

Matches an incoming HTTP method and path against registered static and dynamic routes.

| Parameter | Description |
| --- | --- |
| `method` | Incoming uppercase HTTP method string. |
| `path` | Incoming URL path (without query string). |

**Returns:** RouteMatch containing matched handler ID, extracted path parameters, or 405 Method Not Allowed details.

#### `dynamicPatterns`

```up
func dynamicPatterns() -> list<str>
```

Queries all dynamic route patterns registered on this router using upquery.

**Returns:** Sorted list of dynamic route pattern strings.

#### `routesForMethod`

```up
func routesForMethod(method: str) -> list<RouteMeta>
```

Queries all registered routes matching a method via the `list<RouteMeta>` receiver extension.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP method verb. |

**Returns:** Filtered and priority-ordered list of RouteMeta records.

#### `routeCount`

```up
func routeCount() -> int
```

Returns the total number of registered routes.

**Returns:** Registered route count.

### `RouteGroup`

```up
class RouteGroup
```

Scoped route registration group sharing a common path prefix and documentation tag.

#### Fields

| Field | Declaration |
| --- | --- |
| `router` | `router: Router` |
| `prefix` | `prefix: str` |
| `tag` | `tag: str` |

#### `init`

```up
func init(router: Router, prefix: str, tag: str)
```

Creates a route group bound to `router` under `prefix` and `tag`.

| Parameter | Description |
| --- | --- |
| `router` | Target Router instance. |
| `prefix` | Shared URL path prefix such as `/api/v1`. |
| `tag` | Documentation and query tag for routes in this group. |

#### `route`

```up
func route(method: str, subPath: str, handlerId: int) -> RouteGroup
```

Registers a grouped route combining the group's prefix and `subPath`.

| Parameter | Description |
| --- | --- |
| `method` | Uppercase HTTP method verb. |
| `subPath` | Relative path appended to the group prefix. |
| `handlerId` | Handler dispatch ID. |

**Returns:** This RouteGroup for fluent chaining.

#### `get`

```up
func get(subPath: str, handlerId: int) -> RouteGroup
```

Registers a `GET` route within this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Relative path appended to the group prefix. |
| `handlerId` | Handler dispatch ID. |

**Returns:** This RouteGroup for fluent chaining.

#### `post`

```up
func post(subPath: str, handlerId: int) -> RouteGroup
```

Registers a `POST` route within this group.

| Parameter | Description |
| --- | --- |
| `subPath` | Relative path appended to the group prefix. |
| `handlerId` | Handler dispatch ID. |

**Returns:** This RouteGroup for fluent chaining.

## Functions

### `splitPathSegments`

```up
func splitPathSegments(path: str) -> list<str>
```

Splits a normalized URL path into non-empty path segments using zero-copy StrSpan views.

| Parameter | Description |
| --- | --- |
| `path` | URL path string such as `/api/users/42`. |

**Returns:** List of path segments (`["api", "users", "42"]`).

