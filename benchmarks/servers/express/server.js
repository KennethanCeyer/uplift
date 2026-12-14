const cluster = require("cluster");
const http = require("http");
const path = require("path");
const express = require("express");
const { WebSocketServer } = require("ws");

const port = parseInt(process.env.BENCH_PORT || "18084", 10);
const workers = parseInt(process.env.BENCH_WORKERS || "4", 10);
const staticDir = process.env.BENCH_STATIC_DIR || "";

if (cluster.isPrimary && workers > 1) {
  for (let i = 0; i < workers; i++) {
    cluster.fork();
  }
  process.on("SIGTERM", () => {
    for (const id in cluster.workers) {
      cluster.workers[id].kill("SIGTERM");
    }
    process.exit(0);
  });
} else {
  const app = express();
  app.disable("x-powered-by");
  app.disable("etag");

  app.get("/health", (_req, res) => {
    res.type("application/json").send('{"status":"ok","server":"express"}');
  });

  app.get("/api/json", (_req, res) => {
    res.type("application/json").send('{"message":"Hello from express","framework":"express","zeroCopy":false}');
  });

  app.get("/api/users/:id", (req, res) => {
    const id = req.params.id;
    const fmt = req.query.format || "full";
    res.type("application/json").send(`{"id":"${id}","name":"user-${id}","format":"${fmt}","ok":true}`);
  });

  if (staticDir) {
    app.use("/static", express.static(staticDir, { etag: false, lastModified: false }));
  }

  app.get("/events", (req, res) => {
    let cnt = parseInt(req.query.count || "10", 10);
    if (!Number.isFinite(cnt) || cnt <= 0 || cnt > 10000) cnt = 10;
    res.writeHead(200, {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      Connection: "close",
    });
    for (let i = 1; i <= cnt; i++) {
      res.write(`id: ${i}\nevent: tick\ndata: {"seq":${i},"topic":"tick"}\n\n`);
    }
    res.end();
  });

  const server = http.createServer(app);
  const wss = new WebSocketServer({ server, path: "/ws" });
  wss.on("connection", (ws) => {
    ws.on("message", (msg, isBinary) => {
      ws.send(msg, { binary: isBinary });
    });
  });

  server.listen(port, "127.0.0.1");
}
