import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import Response, StreamingResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

static_dir = os.environ.get("BENCH_STATIC_DIR", "")
if static_dir and os.path.isdir(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/health")
async def health():
    return Response(content='{"status":"ok","server":"fastapi"}', media_type="application/json")


@app.get("/api/json")
async def api_json():
    return Response(
        content='{"message":"Hello from fastapi","framework":"fastapi","zeroCopy":false}',
        media_type="application/json",
    )


@app.get("/api/users/{user_id}")
async def api_user(user_id: str, format: str = "full"):
    return Response(
        content=f'{{"id":"{user_id}","name":"user-{user_id}","format":"{format}","ok":true}}',
        media_type="application/json",
    )


@app.get("/events")
async def sse_events(count: int = 10):
    n = max(1, min(count, 10000))

    async def gen():
        for i in range(1, n + 1):
            yield f'id: {i}\nevent: tick\ndata: {{"seq":{i},"topic":"tick"}}\n\n'

    return StreamingResponse(gen(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})


@app.websocket("/ws")
async def ws_echo(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = await ws.receive_text()
            await ws.send_text(data)
    except WebSocketDisconnect:
        pass
