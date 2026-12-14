package main

import (
	"bufio"
	"crypto/rand"
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

type BenchResult struct {
	Scenario         string  `json:"scenario"`
	Requests         int64   `json:"requests"`
	Errors           int64   `json:"errors"`
	BytesTransferred int64   `json:"bytes_transferred"`
	WallMs           float64 `json:"wall_ms"`
	Rps              float64 `json:"rps"`
	AvgLatUs         float64 `json:"avg_lat_us"`
	P50LatUs         float64 `json:"p50_lat_us"`
	P95LatUs         float64 `json:"p95_lat_us"`
	P99LatUs         float64 `json:"p99_lat_us"`
	BaseRssMB        float64 `json:"base_rss_mb"`
	PeakRssMB        float64 `json:"peak_rss_mb"`
	PostRssMB        float64 `json:"post_rss_mb"`
	ReclaimedMB      float64 `json:"reclaimed_mb"`
	ReclaimPct       float64 `json:"reclaim_pct"`
}

func procTreeRssBytes(rootPid int) int64 {
	if rootPid <= 0 {
		return 0
	}
	entries, err := os.ReadDir("/proc")
	if err != nil {
		return 0
	}
	children := make(map[int][]int)
	rssByPid := make(map[int]int64)
	for _, e := range entries {
		pid, err := strconv.Atoi(e.Name())
		if err != nil {
			continue
		}
		data, err := os.ReadFile(filepath.Join("/proc", e.Name(), "status"))
		if err != nil {
			continue
		}
		var ppid int
		var rssKB int64
		for _, line := range strings.Split(string(data), "\n") {
			if strings.HasPrefix(line, "PPid:") {
				fields := strings.Fields(line)
				if len(fields) >= 2 {
					ppid, _ = strconv.Atoi(fields[1])
				}
			} else if strings.HasPrefix(line, "VmRSS:") {
				fields := strings.Fields(line)
				if len(fields) >= 2 {
					rssKB, _ = strconv.ParseInt(fields[1], 10, 64)
				}
			}
		}
		children[ppid] = append(children[ppid], pid)
		rssByPid[pid] = rssKB * 1024
	}
	var total int64
	visited := make(map[int]bool)
	queue := []int{rootPid}
	for len(queue) > 0 {
		cur := queue[0]
		queue = queue[1:]
		if visited[cur] {
			continue
		}
		visited[cur] = true
		total += rssByPid[cur]
		for _, ch := range children[cur] {
			if !visited[ch] {
				queue = append(queue, ch)
			}
		}
	}
	return total
}

func startRssMonitor(pid int, stopCh chan struct{}) *int64 {
	var peak int64
	go func() {
		ticker := time.NewTicker(15 * time.Millisecond)
		defer ticker.Stop()
		for {
			cur := procTreeRssBytes(pid)
			for {
				old := atomic.LoadInt64(&peak)
				if cur <= old || atomic.CompareAndSwapInt64(&peak, old, cur) {
					break
				}
			}
			select {
			case <-stopCh:
				return
			case <-ticker.C:
			}
		}
	}()
	return &peak
}

func percentile(sorted []int64, p float64) float64 {
	if len(sorted) == 0 {
		return 0
	}
	idx := int(float64(len(sorted)-1) * p)
	if idx < 0 {
		idx = 0
	}
	if idx >= len(sorted) {
		idx = len(sorted) - 1
	}
	return float64(sorted[idx]) / 1000.0
}

func runHttpLoad(url string, totalReqs int, concurrency int, expectedMinBytes int, isSSE bool) ([]int64, int64, int64, float64) {
	tr := &http.Transport{
		MaxIdleConns:        concurrency * 2,
		MaxIdleConnsPerHost: concurrency * 2,
		MaxConnsPerHost:     concurrency * 2,
		DisableCompression:  true,
		DisableKeepAlives:   isSSE,
	}
	client := &http.Client{Transport: tr, Timeout: 15 * time.Second}

	// Warmup
	warmN := 50
	if isSSE {
		warmN = 10
	}
	for i := 0; i < warmN; i++ {
		resp, err := client.Get(url)
		if err == nil {
			io.Copy(io.Discard, resp.Body)
			resp.Body.Close()
		}
	}

	var nextReq int64
	var errCnt int64
	var bytesTot int64
	latPerWorker := make([][]int64, concurrency)
	perW := (totalReqs / concurrency) + 64
	for i := 0; i < concurrency; i++ {
		latPerWorker[i] = make([]int64, 0, perW)
	}

	var wg sync.WaitGroup
	start := time.Now()
	for w := 0; w < concurrency; w++ {
		wg.Add(1)
		go func(wid int) {
			defer wg.Done()
			lats := latPerWorker[wid]
			buf := make([]byte, 32768)
			for {
				idx := atomic.AddInt64(&nextReq, 1)
				if idx > int64(totalReqs) {
					break
				}
				t0 := time.Now()
				resp, err := client.Get(url)
				if err != nil {
					atomic.AddInt64(&errCnt, 1)
					continue
				}
				var n int64
				for {
					rn, rerr := resp.Body.Read(buf)
					n += int64(rn)
					if rerr != nil {
						break
					}
				}
				resp.Body.Close()
				dt := time.Since(t0).Nanoseconds()
				if resp.StatusCode != 200 || int(n) < expectedMinBytes {
					atomic.AddInt64(&errCnt, 1)
				} else {
					atomic.AddInt64(&bytesTot, n)
					lats = append(lats, dt)
				}
			}
			latPerWorker[wid] = lats
		}(w)
	}
	wg.Wait()
	wallMs := float64(time.Since(start).Nanoseconds()) / 1e6
	tr.CloseIdleConnections()

	all := make([]int64, 0, totalReqs)
	for _, l := range latPerWorker {
		all = append(all, l...)
	}
	return all, errCnt, bytesTot, wallMs
}

func wsDial(addr, path string) (net.Conn, *bufio.Reader, error) {
	conn, err := net.DialTimeout("tcp", addr, 5*time.Second)
	if err != nil {
		return nil, nil, err
	}
	if tc, ok := conn.(*net.TCPConn); ok {
		tc.SetNoDelay(true)
	}
	nonce := make([]byte, 16)
	rand.Read(nonce)
	key := base64.StdEncoding.EncodeToString(nonce)
	req := fmt.Sprintf("GET %s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n", path, addr, key)
	if _, err := conn.Write([]byte(req)); err != nil {
		conn.Close()
		return nil, nil, err
	}
	br := bufio.NewReaderSize(conn, 8192)
	statusLine, err := br.ReadString('\n')
	if err != nil || !strings.Contains(statusLine, "101") {
		conn.Close()
		return nil, nil, fmt.Errorf("ws handshake failed: %q err=%v", statusLine, err)
	}
	for {
		line, err := br.ReadString('\n')
		if err != nil {
			conn.Close()
			return nil, nil, err
		}
		if line == "\r\n" || line == "\n" {
			break
		}
	}
	return conn, br, nil
}

func wsWriteMaskedText(conn net.Conn, payload []byte) error {
	mask := [4]byte{0x37, 0xfa, 0x21, 0x3d}
	frame := make([]byte, 2+4+len(payload))
	frame[0] = 0x81
	frame[1] = 0x80 | byte(len(payload))
	copy(frame[2:6], mask[:])
	for i := 0; i < len(payload); i++ {
		frame[6+i] = payload[i] ^ mask[i&3]
	}
	_, err := conn.Write(frame)
	return err
}

func wsReadFrame(br *bufio.Reader) ([]byte, error) {
	hdr := make([]byte, 2)
	if _, err := io.ReadFull(br, hdr); err != nil {
		return nil, err
	}
	plen := int(hdr[1] & 0x7f)
	if plen == 126 {
		ext := make([]byte, 2)
		if _, err := io.ReadFull(br, ext); err != nil {
			return nil, err
		}
		plen = int(binary.BigEndian.Uint16(ext))
	} else if plen == 127 {
		ext := make([]byte, 8)
		if _, err := io.ReadFull(br, ext); err != nil {
			return nil, err
		}
		plen = int(binary.BigEndian.Uint64(ext))
	}
	buf := make([]byte, plen)
	if _, err := io.ReadFull(br, buf); err != nil {
		return nil, err
	}
	return buf, nil
}

func runWsLoad(addr, path string, totalMsgs int, concurrency int) ([]int64, int64, int64, float64) {
	payload := []byte("uplift-socket-benchmark-payload-0123456789abcdef0123456789abcdef")
	msgsPerConn := totalMsgs / concurrency
	if msgsPerConn < 1 {
		msgsPerConn = 1
	}

	var errCnt int64
	var bytesTot int64
	latPerWorker := make([][]int64, concurrency)
	var wg sync.WaitGroup
	start := time.Now()
	for w := 0; w < concurrency; w++ {
		wg.Add(1)
		go func(wid int) {
			defer wg.Done()
			conn, br, err := wsDial(addr, path)
			if err != nil {
				atomic.AddInt64(&errCnt, int64(msgsPerConn))
				return
			}
			defer conn.Close()
			lats := make([]int64, 0, msgsPerConn)
			for i := 0; i < msgsPerConn; i++ {
				t0 := time.Now()
				if err := wsWriteMaskedText(conn, payload); err != nil {
					atomic.AddInt64(&errCnt, 1)
					break
				}
				got, err := wsReadFrame(br)
				dt := time.Since(t0).Nanoseconds()
				if err != nil || len(got) != len(payload) {
					atomic.AddInt64(&errCnt, 1)
					break
				}
				atomic.AddInt64(&bytesTot, int64(len(got)))
				lats = append(lats, dt)
			}
			latPerWorker[wid] = lats
		}(w)
	}
	wg.Wait()
	wallMs := float64(time.Since(start).Nanoseconds()) / 1e6

	all := make([]int64, 0, totalMsgs)
	for _, l := range latPerWorker {
		all = append(all, l...)
	}
	return all, errCnt, bytesTot, wallMs
}

func runTcpLoad(addr string, totalMsgs int, concurrency int) ([]int64, int64, int64, float64) {
	payload := []byte("uplift-socket-benchmark-payload-0123456789abcdef0123456789abcdef")
	msgsPerConn := totalMsgs / concurrency
	if msgsPerConn < 1 {
		msgsPerConn = 1
	}
	var errCnt int64
	var bytesTot int64
	latPerWorker := make([][]int64, concurrency)
	var wg sync.WaitGroup
	start := time.Now()
	for w := 0; w < concurrency; w++ {
		wg.Add(1)
		go func(wid int) {
			defer wg.Done()
			conn, err := net.DialTimeout("tcp", addr, 5*time.Second)
			if err != nil {
				atomic.AddInt64(&errCnt, int64(msgsPerConn))
				return
			}
			if tc, ok := conn.(*net.TCPConn); ok {
				tc.SetNoDelay(true)
			}
			defer conn.Close()
			lats := make([]int64, 0, msgsPerConn)
			rx := make([]byte, len(payload))
			for i := 0; i < msgsPerConn; i++ {
				t0 := time.Now()
				if _, err := conn.Write(payload); err != nil {
					atomic.AddInt64(&errCnt, 1)
					break
				}
				if _, err := io.ReadFull(conn, rx); err != nil {
					atomic.AddInt64(&errCnt, 1)
					break
				}
				dt := time.Since(t0).Nanoseconds()
				atomic.AddInt64(&bytesTot, int64(len(rx)))
				lats = append(lats, dt)
			}
			latPerWorker[wid] = lats
		}(w)
	}
	wg.Wait()
	wallMs := float64(time.Since(start).Nanoseconds()) / 1e6

	all := make([]int64, 0, totalMsgs)
	for _, l := range latPerWorker {
		all = append(all, l...)
	}
	return all, errCnt, bytesTot, wallMs
}

func runTcpReturnLoad(addr string, totalMsgs int, concurrency int) ([]int64, int64, int64, float64) {
	msgsPerConn := totalMsgs / concurrency
	if msgsPerConn < 1 {
		msgsPerConn = 1
	}
	var errCnt int64
	var bytesTot int64
	latPerWorker := make([][]int64, concurrency)
	var wg sync.WaitGroup
	start := time.Now()
	for w := 0; w < concurrency; w++ {
		wg.Add(1)
		go func(wid int) {
			defer wg.Done()
			lats := make([]int64, 0, msgsPerConn)
			rx := make([]byte, 64)
			for i := 0; i < msgsPerConn; i++ {
				t0 := time.Now()
				conn, err := net.DialTimeout("tcp", addr, 5*time.Second)
				if err != nil {
					atomic.AddInt64(&errCnt, 1)
					continue
				}
				n, err := io.ReadFull(conn, rx)
				conn.Close()
				dt := time.Since(t0).Nanoseconds()
				if err != nil || n != 64 {
					atomic.AddInt64(&errCnt, 1)
					continue
				}
				atomic.AddInt64(&bytesTot, int64(n))
				lats = append(lats, dt)
			}
			latPerWorker[wid] = lats
		}(w)
	}
	wg.Wait()
	wallMs := float64(time.Since(start).Nanoseconds()) / 1e6

	all := make([]int64, 0, totalMsgs)
	for _, l := range latPerWorker {
		all = append(all, l...)
	}
	return all, errCnt, bytesTot, wallMs
}

func main() {
	mode := flag.String("mode", "rest", "rest|file|sse|ws|tcp")
	url := flag.String("url", "", "Target URL for rest/file/sse")
	addr := flag.String("addr", "127.0.0.1:8080", "Target host:port for ws/tcp")
	wsPath := flag.String("path", "/ws", "WebSocket path")
	reqs := flag.Int("n", 10000, "Total requests/messages")
	conc := flag.Int("c", 32, "Concurrency")
	minBytes := flag.Int("min-bytes", 10, "Minimum expected response bytes")
	pid := flag.Int("pid", 0, "Root server PID for RSS tracking")
	cooldownMs := flag.Int("cooldown-ms", 1200, "Post-load cooldown in ms for memory reclamation measurement")
	flag.Parse()

	baseRss := procTreeRssBytes(*pid)
	stopCh := make(chan struct{})
	peakPtr := startRssMonitor(*pid, stopCh)

	var lats []int64
	var errs, bytesTot int64
	var wallMs float64

	switch *mode {
	case "rest":
		lats, errs, bytesTot, wallMs = runHttpLoad(*url, *reqs, *conc, *minBytes, false)
	case "file":
		lats, errs, bytesTot, wallMs = runHttpLoad(*url, *reqs, *conc, *minBytes, false)
	case "sse":
		lats, errs, bytesTot, wallMs = runHttpLoad(*url, *reqs, *conc, *minBytes, true)
	case "ws":
		lats, errs, bytesTot, wallMs = runWsLoad(*addr, *wsPath, *reqs, *conc)
	case "tcp":
		lats, errs, bytesTot, wallMs = runTcpLoad(*addr, *reqs, *conc)
	case "tcp-return":
		lats, errs, bytesTot, wallMs = runTcpReturnLoad(*addr, *reqs, *conc)
	default:
		fmt.Fprintf(os.Stderr, "unknown mode: %s\n", *mode)
		os.Exit(1)
	}

	close(stopCh)
	peakRss := atomic.LoadInt64(peakPtr)
	if peakRss < baseRss {
		peakRss = baseRss
	}

	time.Sleep(time.Duration(*cooldownMs) * time.Millisecond)
	postRss := procTreeRssBytes(*pid)

	sort.Slice(lats, func(i, j int) bool { return lats[i] < lats[j] })
	var sumNs int64
	for _, v := range lats {
		sumNs += v
	}
	avgUs := 0.0
	if len(lats) > 0 {
		avgUs = float64(sumNs) / float64(len(lats)) / 1000.0
	}

	rps := 0.0
	if wallMs > 0 {
		rps = float64(len(lats)) / (wallMs / 1000.0)
	}
	peakMB := float64(peakRss) / (1024.0 * 1024.0)
	baseMB := float64(baseRss) / (1024.0 * 1024.0)
	postMB := float64(postRss) / (1024.0 * 1024.0)
	reclaimedMB := peakMB - postMB
	if reclaimedMB < 0 {
		reclaimedMB = 0
	}
	growth := peakMB - baseMB
	reclaimPct := 0.0
	if growth > 0.05 {
		reclaimPct = (reclaimedMB / growth) * 100.0
		if reclaimPct > 100.0 {
			reclaimPct = 100.0
		}
	} else if peakMB > 0 {
		reclaimPct = 100.0
	}

	res := BenchResult{
		Scenario:         *mode,
		Requests:         int64(len(lats)),
		Errors:           errs,
		BytesTransferred: bytesTot,
		WallMs:           wallMs,
		Rps:              rps,
		AvgLatUs:         avgUs,
		P50LatUs:         percentile(lats, 0.50),
		P95LatUs:         percentile(lats, 0.95),
		P99LatUs:         percentile(lats, 0.99),
		BaseRssMB:        baseMB,
		PeakRssMB:        peakMB,
		PostRssMB:        postMB,
		ReclaimedMB:      reclaimedMB,
		ReclaimPct:       reclaimPct,
	}
	enc, _ := json.Marshal(res)
	fmt.Println(string(enc))
}
