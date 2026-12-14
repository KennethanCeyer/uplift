package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"

	"github.com/gofiber/contrib/websocket"
	"github.com/gofiber/fiber/v2"
)

func main() {
	port := os.Getenv("BENCH_PORT")
	if port == "" {
		port = "18082"
	}
	staticDir := os.Getenv("BENCH_STATIC_DIR")

	app := fiber.New(fiber.Config{
		DisableStartupMessage: true,
	})

	app.Get("/health", func(c *fiber.Ctx) error {
		c.Set("Content-Type", "application/json; charset=utf-8")
		return c.SendString(`{"status":"ok","server":"fiber"}`)
	})

	app.Get("/api/json", func(c *fiber.Ctx) error {
		c.Set("Content-Type", "application/json; charset=utf-8")
		return c.SendString(`{"message":"Hello from fiber","framework":"fiber","zeroCopy":true}`)
	})

	app.Get("/api/users/:id", func(c *fiber.Ctx) error {
		id := c.Params("id")
		format := c.Query("format", "full")
		c.Set("Content-Type", "application/json; charset=utf-8")
		return c.SendString(fmt.Sprintf(`{"id":"%s","name":"user-%s","format":"%s","ok":true}`, id, id, format))
	})

	if staticDir != "" {
		app.Static("/static", staticDir, fiber.Static{
			Compress:  false,
			ByteRange: true,
		})
	}

	app.Get("/events", func(c *fiber.Ctx) error {
		cnt, err := strconv.Atoi(c.Query("count", "10"))
		if err != nil || cnt <= 0 || cnt > 10000 {
			cnt = 10
		}
		c.Set("Content-Type", "text/event-stream")
		c.Set("Cache-Control", "no-cache")
		c.Set("Connection", "close")
		c.Context().SetBodyStreamWriter(func(w *bufio.Writer) {
			for i := 1; i <= cnt; i++ {
				fmt.Fprintf(w, "id: %d\nevent: tick\ndata: {\"seq\":%d,\"topic\":\"tick\"}\n\n", i, i)
				w.Flush()
			}
		})
		return nil
	})

	app.Get("/ws", websocket.New(func(c *websocket.Conn) {
		for {
			mt, msg, err := c.ReadMessage()
			if err != nil {
				break
			}
			if err := c.WriteMessage(mt, msg); err != nil {
				break
			}
		}
	}))

	if err := app.Listen("127.0.0.1:" + port); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
