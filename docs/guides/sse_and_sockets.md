# WebSockets, SSE, and Sockets

Building real-time features takes more than a bare echo server. You need room membership, targeted message delivery, structured JSON payloads, clean disconnect cleanup, and receive loops that stay fast under load. This guide walks through practical recipes for WebSockets, Server-Sent Events (SSE), and raw TCP/UDP sockets in `uplift`, using `with` and `out {}` so sockets and room entries are always cleaned up safely.

## WebSocket Cast Patterns

`WsHub` manages active connections and rooms, pre-encoding each RFC 6455 wire frame once before fanning it out to recipients and pruning disconnected peers automatically.

| Cast Mode | Method | Typical Use Case |
| --- | --- | --- |
| **Unicast** | `hub.unicast(id, payload)` / `unicastEvent` / `unicastJson` / `unicastBinary` | Direct messages, validation errors, private acknowledgements |
| **Broadcast** | `hub.broadcast(payload)` / `broadcastEvent` / `broadcastJson` | System-wide announcements, global status updates |
| **Broadcast Except** | `hub.broadcastExcept(senderId, payload)` / `sess.broadcastOthers` | Global presence updates without echoing back to the sender |
| **Roomcast** | `hub.roomcast(room, payload)` / `roomcastEvent` / `roomcastBinary` | Chat messages, shared board updates delivered to every member |
| **Roomcast Except** | `hub.roomcastExcept(room, senderId, payload)` / `sess.roomcastOthers` | Typing indicators, cursor positions, echo-free room chat |
| **Multicast (IDs)** | `hub.multicast(idList, payload)` / `multicastEvent` | Group notifications for an explicit list of user IDs (deduplicated) |
| **Multicast (Rooms)** | `hub.multicastRooms(roomList, excludeId, payload)` | Cross-channel alerts delivered once even to users in multiple rooms |

```up
import json
import WsHub from uplift.protocol.socket

with WsHub() as hub {
    # Deliver to one specific client
    hub.unicastEvent("user-1", "dm.received", "{\"from\":\"user-2\",\"text\":\"ping\"}")

    # Deliver to every member in a room except the sender
    hub.roomcastExceptEvent("room:general", "user-1", "chat.typing", "{\"user\":\"user-1\"}")

    # Deliver a structured Json object to everyone connected
    notice = json.object()
    notice.setStr("kind", "deploy")
    notice.setInt("version", 42)
    hub.broadcastJson(notice)

    # Deliver once across multiple overlapping rooms (deduplicated automatically)
    hub.multicastRooms(["room:general", "room:ops"], "user-1", "{\"event\":\"alert\",\"level\":\"warn\"}")
}
```

## Rooms, Presence (`join` / `leave`), and Safe Teardown (`with` + `out {}`)

Every connection in `uplift` supports deterministic `with` cleanup. Pairing `with hub.openSession(ws, initialRoom) as sess` with an `out {}` block guarantees that a client leaves every room, notifies peers, and closes its socket on normal exit, early `return`, or thrown error without manual `release()` calls.

```up
import WsConn, WsHub, wsAccept from uplift.protocol.socket

func handleChatClient(hub: WsHub, clientFd: int, clientKey: str, userId: str) -> nil {
    wsOpt = wsAccept(userId, clientFd, clientKey)
    if wsOpt == nil { return }

    # `with` connects ws to hub, joins "lobby", and guarantees disconnect + socket close on exit
    with hub.openSession(wsOpt.expect("upgraded ws"), "lobby") as sess {
        sess.replyEvent("welcome", "{\"id\":\"" + userId + "\",\"room\":\"lobby\"}")
        sess.roomcastOthers("lobby", "{\"event\":\"presence.join\",\"user\":\"" + userId + "\"}")

        # `out {}` runs deterministically when leaving this handler (normal close or early return)
        out {
            leftRooms = sess.rooms()
            for i in range(len(leftRooms)) {
                hub.roomcastExceptEvent(leftRooms[i], userId, "presence.leave", "{\"user\":\"" + userId + "\"}")
            }
        }

        while sess.isOpen() {
            msg = sess.recv()
            if msg == nil { break }
            m = msg.expect("ws message")

            action = m.jsonStr("action")
            if action == "join" {
                target = m.jsonStr("room")
                if sess.join(target) {
                    hub.roomcastEvent(target, "presence.join", "{\"user\":\"" + userId + "\"}")
                }
            } else if action == "leave" {
                target = m.jsonStr("room")
                if sess.leave(target) {
                    hub.roomcastEvent(target, "presence.leave", "{\"user\":\"" + userId + "\"}")
                }
            } else if action == "say" {
                room = m.jsonStr("room")
                if room == "" { room = "lobby" }
                sess.roomcastOthers(room, "{\"event\":\"chat.msg\",\"from\":\"" + userId + "\",\"text\":\"" + m.jsonStr("text") + "\"}")
            }
        }
    }
}
```

You can inspect live room state at any time with `hub.members(room)`, `hub.roomsOf(userId)`, `hub.hasMember(room, userId)`, `hub.memberCount(room)`, and `hub.roomCount()`. Calling `hub.leaveAll(userId)` removes a user from all rooms while keeping the connection open, and `hub.disconnect(userId)` removes both the connection and all room memberships in one call.

## Sending and Receiving Structured Data

Real applications rarely send raw unstructured strings. `WsConn`, `WsSession`, and `WsMessage` work directly with `Json`, `Map<str, str>`, `List<str>`, named event envelopes, and binary frames:

```up
import json
import WsConn from uplift.protocol.socket

func sendPayloads(ws: WsConn) -> nil {
    # 1. Key-value Map encoded deterministically as JSON
    status = Map<str, str>()
    status["state"] = "ready"
    status["region"] = "us-east"
    ws.sendMap(status)

    # 2. List of strings encoded as a JSON array
    ws.sendList(["lobby", "design", "ops"])

    # 3. Arbitrary nested Json tree
    doc = json.object()
    doc.setStr("type", "snapshot")
    doc.setInt("seq", 104)
    doc.setBool("compressed", false)
    ws.sendJson(doc)

    # 4. Named event envelope: {"event":"cursor.move","data":{"x":12,"y":44}}
    ws.sendEvent("cursor.move", "{\"x\":12,\"y\":44}")

    # 5. Binary frame for protobuf, msgpack, or audio chunks
    ws.sendBinary("\x01\x02\x03\x04")
}
```

On the receiving side, `WsMessage` provides safe typed accessors that return zero defaults on missing keys instead of crashing:

```up
msgOpt = ws.recv()
if msgOpt != nil {
    m = msgOpt.expect("ws message")
    if m.isBinary() {
        handleBinaryChunk(m.data)
    } else if m.isText() {
        action = m.jsonStr("action")
        seq = m.jsonInt("seq")
        ack = m.jsonBool("ack")
        fullTree = m.asJson()
    }
}
```

## Efficient Receive Loops

Choose the receive loop pattern that fits your concurrency model.

### Pattern 1: Per-Connection Blocking Loop (`recv()`)

Best for dedicated worker tasks where one connection runs in its own loop. `recv()` automatically responds to RFC 6455 `Ping` frames with `Pong`, ignores unsolicited `Pong`, acknowledges `Close` frames, and buffers coalesced frames so zero extra syscalls happen when multiple messages arrive in one TCP packet:

```up
with WsConn(userId, fd) as ws {
    while ws.isOpen() {
        msg = ws.recv()
        if msg == nil { break }
        m = msg.expect("ws message")
        ws.sendEvent("echo", m.data)
    }
}
```

### Pattern 2: Non-Blocking `epoll` Reactor Loop (`pollMessages()`)

Best for multiplexing thousands of persistent sockets per thread without blocking. Register non-blocking sockets with `asyncio`, use `out { asyncio.loopClose(loopId) }` for safe loop teardown, and call `pollMessages(64)` on each readable event to drain every coalesced frame in one batch:

```up
import asyncio
import net
import WsConn, WsHub from uplift.protocol.socket

func runWsReactor(hub: WsHub, conns: Map<int, WsConn>, loopId: int) -> nil {
    out { asyncio.loopClose(loopId) }

    while true {
        nEv = asyncio.loopWait(loopId, 25)
        for i in range(nEv) {
            fd = asyncio.loopEventTag(loopId, i)
            if !conns.has(fd) { continue }
            ws = conns[fd]

            # Drain up to 64 coalesced frames from one recv() turn
            msgs = ws.pollMessages(64)
            for mi in range(len(msgs)) {
                hub.roomcastExcept("lobby", ws.id, msgs[mi].data)
            }

            if !ws.isOpen() {
                asyncio.loopDel(loopId, fd)
                hub.disconnect(ws.id)
                conns.delete(fd)
            }
        }
    }
}
```

## Server-Sent Events (SSE)

When traffic flows from server to browser (live dashboards, AI token streams, notifications, order status feeds), SSE runs over plain HTTP/1.1 with automatic browser reconnection via `EventSource`.

### Single-Client Live Stream (`openSseStream` + `with`)

Use `with openSseStream(fd, "") as stream` to send HTTP `text/event-stream` headers immediately, emit structured events or heartbeats, and close the stream cleanly when the block exits:

```up
import json
import time
import openSseStream from uplift.protocol.sse

func streamJobProgress(clientFd: int) -> nil {
    with openSseStream(clientFd, "") as stream {
        stream.sendRetry(3000)

        for step in range(1, 6) {
            if !stream.isOpen() { break }
            payload = json.object()
            payload.setInt("step", step)
            payload.setInt("total", 5)
            stream.sendJson("progress", payload)
            time.sleepMs(200)
        }

        stream.send("done", "{\"ok\":true}")
    }
}
```

### Topic Pub/Sub and `Last-Event-ID` Reconnection Replay (`SseBroker`)

`SseBroker` fans out events to global or topic-scoped subscribers, retains a bounded replay buffer per topic for browsers reconnecting with `Last-Event-ID`, sends `: heartbeat` keep-alives, and prunes dead sockets automatically:

```up
import SseBroker, parseLastEventId from uplift.protocol.sse

with SseBroker(128) as broker {
    # Subscribe a client to the "orders" topic and replay missed events automatically
    lastId = parseLastEventId(req.headerOr("last-event-id", ""))
    replayed = broker.joinTopic("orders", clientFd, lastId)
    out { broker.unsubscribe(clientFd) }

    # Publish structured Map or Json payloads to every subscriber on "orders"
    ev = Map<str, str>()
    ev["orderId"] = "ord_42"
    ev["status"] = "shipped"
    broker.publishTopicMap("orders", "order.updated", ev)

    # Keep proxy connections alive on idle intervals
    broker.broadcastHeartbeat()
}
```

### Lazy Streaming with Stackful `side` Coroutines

For unbounded or computed streams that should not buffer events in memory, yield one frame at a time from a `side` coroutine and pump it with cooperative cancellation:

```up
import sseEventGenerator, pumpSseSideStream from uplift.protocol.sse
import newCancelContext from uplift.core.cancel

with newCancelContext() as ctx {
    stream = side sseEventGenerator("metrics", 20, 1)
    sent = pumpSseSideStream(clientFd, stream, ctx.handle)
}
```

Try the live built-in SSE endpoint anytime:

```bash
curl -N "http://127.0.0.1:8080/events?count=5"
```

## Raw TCP and UDP Sockets

For custom binary protocols, proxies, or internal RPC without HTTP framing, wrap sockets with `with` so descriptors close automatically on exit:

```up
import newTcpEchoServer from uplift.runtime.server
import TcpSocket, UdpSocket from uplift.protocol.socket

# Multi-worker non-blocking raw TCP server
with newTcpEchoServer("127.0.0.1", 9000, 4) as srv {
    srv.bind()
    srv.serveBlocking(true)
}

# UDP datagram endpoint
with UdpSocket("127.0.0.1", 9100) as udp {
    pkt = udp.recv(1024)
    udp.sendTo("127.0.0.1", 9101, pkt)
}
```

Or launch the built-in TCP echo server directly from the CLI:

```bash
uplift serve --mode tcp --port 9000 --workers 4
echo "hello uplift" | nc -q 1 127.0.0.1 9000
```

## Runnable Examples and Reference

- Complete SSE example: [examples/04_sse_stream.up](../../examples/04_sse_stream.up)
- Complete WebSocket hub and TCP example: [examples/05_websocket_tcp.up](../../examples/05_websocket_tcp.up)
- Module Reference: [docs/api/protocol_socket.md](../api/protocol_socket.md) and [docs/api/protocol_sse.md](../api/protocol_sse.md)
- Complete API Reference: [docs/REFERENCE.md](../REFERENCE.md)
