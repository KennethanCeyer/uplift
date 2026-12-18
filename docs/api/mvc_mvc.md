# Module `mvc.mvc`

Source: `src/mvc/mvc.up`

Declarative MVC controller discovery and routing built on up's compile-time `@` annotation specification and `reflect` module.

## Classes

### `AnnotationRecord`

```up
class AnnotationRecord
```

Structured compile-time annotation record loaded from `reflect.annotationsJson()`.

#### Fields

| Field | Declaration |
| --- | --- |
| `name` | `name: str` |
| `kind` | `kind: str` |
| `owner` | `owner: str` |
| `target` | `target: str` |
| `meta` | `meta: str` |
| `file` | `file: str` |
| `line` | `line: int` |
| `callableId` | `callableId: int` |
| `args` | `args: List<str>` |
| `named` | `named: Map<str,str>` |
| `namedTypes` | `namedTypes: Map<str,str>` |

#### `init`

```up
func init(name: str, kind: str, owner: str, target: str, meta: str, file: str, line: int)
```

Initializes an annotation metadata record.

| Parameter | Description |
| --- | --- |
| `name` | Decorator identifier (for example `routeGroup`, `controller`, `get`, `apiParam`). |
| `kind` | Declaration kind (`class`, `method`, `field`, `func`, `enum`). |
| `owner` | Enclosing class name for methods and fields, or empty string for top-level declarations. |
| `target` | Declaration identifier name. |
| `meta` | Additional declaration metadata such as return type, field type, or parent class. |
| `file` | Source file path where the annotation was declared. |
| `line` | 1-based source line number. |

#### `argAt`

```up
func argAt(idx: int, fallback: str) -> str
```

Returns the positional argument at `idx`, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `idx` | Zero-based positional argument index. |
| `fallback` | Default string when the argument is missing. |

**Returns:** Argument value as string.

#### `namedStr`

```up
func namedStr(key: str, fallback: str) -> str
```

Returns a named argument string value, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `key` | Named argument key. |
| `fallback` | Default value when key is not present. |

**Returns:** Named argument value.

#### `namedInt`

```up
func namedInt(key: str, fallback: int) -> int
```

Returns a named argument parsed as an integer, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `key` | Named argument key. |
| `fallback` | Default integer value. |

**Returns:** Parsed integer value.

#### `namedBool`

```up
func namedBool(key: str, fallback: bool) -> bool
```

Returns a named argument parsed as a boolean, or `fallback` when absent.

| Parameter | Description |
| --- | --- |
| `key` | Named argument key. |
| `fallback` | Default boolean value. |

**Returns:** Parsed boolean value.

### `InterceptorSpec`

```up
class InterceptorSpec
```

Compiled interceptor definition binding optional `before`, `after`, and `onError` callable IDs.

#### Fields

| Field | Declaration |
| --- | --- |
| `name` | `name: str` |
| `beforeId` | `beforeId: int` |
| `afterId` | `afterId: int` |
| `errorId` | `errorId: int` |

#### `init`

```up
func init(name: str)
```

Creates a named interceptor entry with optional lifecycle callable IDs.

| Parameter | Description |
| --- | --- |
| `name` | Logical interceptor name referenced by `@intercept("name")`. |

### `MvcRouteSpec`

```up
class MvcRouteSpec
```

Compiled MVC route entry discovered from `@route.group`, `@routeGroup`, `@controller`, and HTTP verb decorators.

#### Fields

| Field | Declaration |
| --- | --- |
| `controller` | `controller: str` |
| `action` | `action: str` |
| `method` | `method: str` |
| `path` | `path: str` |
| `handlerId` | `handlerId: int` |
| `callableId` | `callableId: int` |
| `tag` | `tag: str` |
| `summary` | `summary: str` |
| `description` | `description: str` |
| `middlewares` | `middlewares: List<str>` |
| `middlewareIds` | `middlewareIds: List<int>` |
| `interceptors` | `interceptors: List<str>` |
| `interceptBeforeIds` | `interceptBeforeIds: List<int>` |
| `interceptAfterIds` | `interceptAfterIds: List<int>` |
| `interceptErrorIds` | `interceptErrorIds: List<int>` |
| `rateLimitRpm` | `rateLimitRpm: int` |
| `returnType` | `returnType: str` |

#### `init`

```up
func init(controller: str, action: str, method: str, path: str, handlerId: int, tag: str, returnType: str)
```

Initializes a discovered MVC route entry.

| Parameter | Description |
| --- | --- |
| `controller` | Controller or route group class name (empty string for top-level route functions). |
| `action` | Method or function name. |
| `method` | Uppercase HTTP verb (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`). |
| `path` | Normalized uplift route path. |
| `handlerId` | Assigned integer handler ID for radix router dispatch. |
| `tag` | Logical route group/OpenAPI tag. |
| `returnType` | Declared method return type metadata. |

### `MvcRegistry`

```up
class MvcRegistry
```

Registry that scans `@route.group`, `@routeGroup`, `@controller`, `@middleware`, `@use`, `@interceptor`, `@intercept`, `@before`, `@after`, and HTTP verb decorators to mount routes into an uplift `Router`.

#### Fields

| Field | Declaration |
| --- | --- |
| `controllers` | `controllers: Map<str,str>` |
| `controllerParents` | `controllerParents: Map<str,str>` |
| `controllerTags` | `controllerTags: Map<str,str>` |
| `controllerMiddlewares` | `controllerMiddlewares: Map<str,List<str>>` |
| `controllerInterceptors` | `controllerInterceptors: Map<str,List<str>>` |
| `controllerRateLimits` | `controllerRateLimits: Map<str,int>` |
| `namedMiddlewares` | `namedMiddlewares: Map<str,int>` |
| `namedInterceptors` | `namedInterceptors: Map<str,InterceptorSpec>` |
| `beforeIds` | `beforeIds: List<int>` |
| `afterIds` | `afterIds: List<int>` |
| `routes` | `routes: List<MvcRouteSpec>` |
| `nextHandlerId` | `nextHandlerId: int` |

#### `init`

```up
func init()
```

Creates an empty MVC registry.

#### `ensureInterceptor`

```up
func ensureInterceptor(name: str) -> InterceptorSpec
```

Looks up or creates a named `InterceptorSpec` entry in `namedInterceptors`.

| Parameter | Description |
| --- | --- |
| `name` | Logical interceptor identifier. |

**Returns:** Existing or newly created `InterceptorSpec`.

#### `resolveGroupPrefix`

```up
func resolveGroupPrefix(clsName: str) -> str
```

Resolves the full joined path prefix for a `@routeGroup` or `@controller` class across any `parent = ...` hierarchy.

| Parameter | Description |
| --- | --- |
| `clsName` | Route group or controller class name. |

**Returns:** Canonical inherited prefix string.

#### `resolveGroupMiddlewares`

```up
func resolveGroupMiddlewares(clsName: str) -> List<str>
```

Collects inherited middleware names in outer-to-inner parent group order for `clsName`.

| Parameter | Description |
| --- | --- |
| `clsName` | Route group or controller class name. |

**Returns:** Ordered list of middleware names.

#### `resolveGroupInterceptors`

```up
func resolveGroupInterceptors(clsName: str) -> List<str>
```

Collects inherited interceptor names in outer-to-inner parent group order for `clsName`.

| Parameter | Description |
| --- | --- |
| `clsName` | Route group or controller class name. |

**Returns:** Ordered list of interceptor names.

#### `resolveSpecInterceptors`

```up
func resolveSpecInterceptors(spec: MvcRouteSpec)
```

Hydrates compiled interceptor hook callable IDs onto `spec` from `spec.interceptors`.

| Parameter | Description |
| --- | --- |
| `spec` | Target route specification. |

#### `resolveGroupRateLimit`

```up
func resolveGroupRateLimit(clsName: str) -> int
```

Resolves the effective rate limit (RPM) for `clsName`, falling back to parent groups when unset.

| Parameter | Description |
| --- | --- |
| `clsName` | Route group or controller class name. |

**Returns:** Requests-per-minute limit, or `0` if unlimited.

#### `registerLifecycleAndControllers`

```up
func registerLifecycleAndControllers(records: List<AnnotationRecord>, routeFuncs: Map<str,int>, interceptorClasses: Map<str,str>)
```

Discovers `@route.group`, `@routeGroup`, `@controller`, `@middleware`, `@use`, `@interceptor`, `@intercept`, `@before`, `@after`, `@apiTag`, `@rateLimit`, `@apiSummary`, and HTTP verb decorators from `records`.
Pass 1 helper: registers `@controller`/`@routeGroup`, `@interceptor`, `@middleware`, and global `@before`/`@after` annotations.

| Parameter | Description |
| --- | --- |
| `records` | Parsed `AnnotationRecord` list. |
| `records` | Parsed `AnnotationRecord` list. |
| `routeFuncs` | Map of top-level function names annotated with HTTP verbs. |
| `interceptorClasses` | Map of interceptor class names to registered interceptor identifiers. |

#### `registerFromRecords`

```up
func registerFromRecords(records: List<AnnotationRecord>, baseHandlerId: int) -> int
```

Discovers all controllers, route groups, middlewares, interceptors, lifecycle hooks, and routes from `records`.

| Parameter | Description |
| --- | --- |
| `records` | Parsed `AnnotationRecord` list. |
| `baseHandlerId` | Starting handler ID assigned to discovered routes. |

**Returns:** Number of MVC routes discovered and registered.

#### `registerFromReflect`

```up
func registerFromReflect(baseHandlerId: int) -> int
```

Discovers all MVC routes compiled into the current binary via `reflect.annotationsJson()`.

| Parameter | Description |
| --- | --- |
| `baseHandlerId` | Starting handler ID assigned to discovered routes. |

**Returns:** Number of MVC routes discovered.

#### `mountIntoRouter`

```up
func mountIntoRouter(router: Router) -> int
```

Mounts every discovered MVC route into the given uplift radix `Router`.

| Parameter | Description |
| --- | --- |
| `router` | Target `Router` instance. |

**Returns:** Total number of routes mounted.

#### `findByHandlerId`

```up
func findByHandlerId(handlerId: int) -> MvcRouteSpec?
```

Looks up a discovered route specification by its assigned router `handlerId`.

| Parameter | Description |
| --- | --- |
| `handlerId` | Integer handler identifier returned by `Router.matchRoute`. |

**Returns:** Matching `MvcRouteSpec`, or `nil` when not found.

#### `findByAction`

```up
func findByAction(controller: str, action: str) -> MvcRouteSpec?
```

Looks up a discovered route specification by controller class and method name.

| Parameter | Description |
| --- | --- |
| `controller` | Controller class name. |
| `action` | Method name. |

**Returns:** Matching `MvcRouteSpec`, or `nil` when not found.

#### `routesForController`

```up
func routesForController(controller: str) -> List<MvcRouteSpec>
```

Returns all routes belonging to a specific controller class using upquery.

| Parameter | Description |
| --- | --- |
| `controller` | Controller class name. |

**Returns:** Filtered list of `MvcRouteSpec` entries.

#### `summaryJson`

```up
func summaryJson() -> str
```

Serializes all registered MVC routes into a compact JSON manifest string.

**Returns:** JSON array string describing every discovered MVC route.

## Functions

### `mvcJsonValToStr`

```up
func mvcJsonValToStr(val: Json) -> str
```

Converts a parsed `Json` value into its string representation for annotation argument storage.

| Parameter | Description |
| --- | --- |
| `val` | Parsed JSON value node. |

**Returns:** Stringified scalar representation.

### `parseAnnotationsJson`

```up
func parseAnnotationsJson(rawJson: str) -> List<AnnotationRecord>
```

Parses a JSON array produced by `reflect.annotationsJson()` into typed `AnnotationRecord` instances.

| Parameter | Description |
| --- | --- |
| `rawJson` | Raw JSON string emitted by `reflect.annotationsJson()`. |

**Returns:** List of structured `AnnotationRecord` items.

### `loadReflectAnnotations`

```up
func loadReflectAnnotations() -> List<AnnotationRecord>
```

Loads every compile-time `@` annotation compiled into the current binary via `reflect`.

**Returns:** List of all compiled `AnnotationRecord` objects.

### `normalizeMvcPath`

```up
func normalizeMvcPath(prefix: str, subPath: str) -> str
```

Normalizes and joins a controller base path prefix and an action sub-path into a canonical route path.

| Parameter | Description |
| --- | --- |
| `prefix` | Controller prefix such as `/api/v1/users`. |
| `subPath` | Action path such as `/:id` or `/`. |

**Returns:** Canonical path without duplicate slashes.

### `toOpenApiPath`

```up
func toOpenApiPath(routePath: str) -> str
```

Converts uplift router path syntax (`/users/:id`, `/files/*filepath`) into OpenAPI 3.1 path templates (`/users/{id}`, `/files/{filepath}`).

| Parameter | Description |
| --- | --- |
| `routePath` | Uplift route pattern. |

**Returns:** OpenAPI path template string.

### `mvcHttpVerbForAnnotation`

```up
func mvcHttpVerbForAnnotation(annName: str) -> str
```

Maps HTTP method decorator names (`get`, `post`, `put`, `delete`, `patch`, `head`, `options`) to uppercase HTTP verbs.

| Parameter | Description |
| --- | --- |
| `annName` | Decorator identifier name. |

**Returns:** Uppercase HTTP method verb, or empty string if `annName` is not a route decorator.

