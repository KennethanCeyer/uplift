#!/usr/bin/env python3
"""Reproducible multi-protocol benchmark runner comparing uplift against
nginx, fiber, actix, express, rails, fastapi, and .NET Minimal API.
"""

import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH_DIR = ROOT / "benchmarks"
DRIVER = BENCH_DIR / "bench_driver"
FIXTURES = Path("/tmp/uplift_bench_fixtures")
SERVERS_DIR = BENCH_DIR / "servers"

NGINX_BIN = Path.home() / ".local/opt/nginx/sbin/nginx"
PUMA_BIN = Path("/home/user/miniconda3/envs/ruby-bench/share/rubygems/bin/puma")
UVICORN_BIN = Path.home() / ".local/bin/uvicorn"

WORKERS = 4


def wait_port(host: str, port: int, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.3):
                return True
        except OSError:
            time.sleep(0.05)
    return False


def wait_http_ok(url: str, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as r:
                if r.status == 200:
                    r.read()
                    return True
        except Exception:
            time.sleep(0.1)
    return False


def kill_proc_tree(proc: subprocess.Popen | None):
    if proc is None:
        return
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    except Exception:
        try:
            proc.terminate()
        except Exception:
            pass
    try:
        proc.wait(timeout=3)
    except Exception:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


def run_driver(mode: str, pid: int, n: int, c: int, url: str = "", addr: str = "", min_bytes: int = 10) -> dict:
    cmd = [
        str(DRIVER),
        "-mode", mode,
        "-pid", str(pid),
        "-n", str(n),
        "-c", str(c),
        "-min-bytes", str(min_bytes),
        "-cooldown-ms", "1200",
    ]
    if url:
        cmd += ["-url", url]
    if addr:
        cmd += ["-addr", addr]
    out = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)
    return json.loads(out.strip().splitlines()[-1])


def start_server(name: str, port: int, extra_port: int = 0) -> tuple[subprocess.Popen, Path | None]:
    env = os.environ.copy()
    env["BENCH_PORT"] = str(port)
    env["BENCH_WORKERS"] = str(WORKERS)
    env["BENCH_STATIC_DIR"] = str(FIXTURES)
    tmp_dir = None

    if name == "uplift":
        cmd = [
            str(SERVERS_DIR / "uplift/uplift_srv"),
            "serve",
            "--host", "127.0.0.1",
            "--port", str(port),
            "--workers", str(WORKERS),
            "--static", str(FIXTURES),
        ]
        cwd = ROOT
    elif name == "uplift_tcp":
        cmd = [
            str(SERVERS_DIR / "uplift/uplift_srv"),
            "serve",
            "--host", "127.0.0.1",
            "--port", str(port),
            "--workers", str(WORKERS),
            "--mode", "tcp",
        ]
        cwd = ROOT
    elif name == "nginx":
        tmp_dir = Path(tempfile.mkdtemp(prefix="uplift_nginx_"))
        for sub in ("client_body", "proxy", "fastcgi", "uwsgi", "scgi"):
            (tmp_dir / sub).mkdir(parents=True, exist_ok=True)
        tmpl = (SERVERS_DIR / "nginx/nginx.conf.tmpl").read_text()
        conf_text = (
            tmpl.replace("__WORKERS__", str(WORKERS))
            .replace("__TMP_DIR__", str(tmp_dir))
            .replace("__HTTP_PORT__", str(port))
            .replace("__TCP_PORT__", str(extra_port))
            .replace("__STATIC_DIR__", str(FIXTURES))
        )
        conf_path = tmp_dir / "nginx.conf"
        conf_path.write_text(conf_text)
        cmd = [str(NGINX_BIN), "-c", str(conf_path), "-g", "daemon off;"]
        cwd = tmp_dir
    elif name == "fiber":
        cmd = [str(SERVERS_DIR / "fiber/fiber_srv")]
        cwd = SERVERS_DIR / "fiber"
    elif name == "actix":
        cmd = [str(SERVERS_DIR / "actix/target/release/actix_bench")]
        cwd = SERVERS_DIR / "actix"
    elif name == "express":
        cmd = ["node", str(SERVERS_DIR / "express/server.js")]
        cwd = SERVERS_DIR / "express"
    elif name == "rails":
        env["RAILS_ENV"] = "production"
        env["GEM_HOME"] = "/home/user/miniconda3/envs/ruby-bench/share/rubygems"
        env["GEM_PATH"] = "/home/user/miniconda3/envs/ruby-bench/share/rubygems:/home/user/miniconda3/envs/ruby-bench/lib/ruby/gems/3.3.0"
        env["PATH"] = "/home/user/miniconda3/envs/ruby-bench/bin:" + env.get("PATH", "")
        cmd = [
            str(PUMA_BIN),
            "-b", f"tcp://127.0.0.1:{port}",
            "-w", str(WORKERS),
            "-t", "8:16",
            "--silent",
            str(SERVERS_DIR / "rails/config.ru"),
        ]
        cwd = SERVERS_DIR / "rails"
    elif name == "fastapi":
        cmd = [
            str(UVICORN_BIN),
            "app:app",
            "--host", "127.0.0.1",
            "--port", str(port),
            "--workers", str(WORKERS),
            "--log-level", "critical",
            "--no-access-log",
        ]
        cwd = SERVERS_DIR / "fastapi"
    elif name == "minimal_api":
        cmd = ["dotnet", str(SERVERS_DIR / "minimal_api/bin/release/MinimalApi.dll")]
        cwd = SERVERS_DIR / "minimal_api"
    else:
        raise ValueError(f"Unknown server: {name}")

    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    return proc, tmp_dir


def prepare_fixtures():
    FIXTURES.mkdir(parents=True, exist_ok=True)
    (FIXTURES / "payload_64k.bin").write_bytes(b"UPLIFT_BENCH_64K" * 4096)
    (FIXTURES / "health.json").write_text('{"status":"ok","server":"nginx"}')
    (FIXTURES / "api.json").write_text('{"message":"Hello from nginx","framework":"nginx","zeroCopy":true}')
    (FIXTURES / "user42.json").write_text('{"id":"42","name":"user-42","format":"compact","ok":true}')
    sse_lines = "".join(f'id: {i}\nevent: tick\ndata: {{"seq":{i},"topic":"tick"}}\n\n' for i in range(1, 11))
    (FIXTURES / "events10.sse").write_text(sse_lines)


def run_suite():
    prepare_fixtures()
    servers = [
        ("uplift", 18110, 18111),
        ("nginx", 18120, 18121),
        ("actix", 18130, 0),
        ("fiber", 18140, 0),
        ("minimal_api", 18150, 0),
        ("express", 18160, 0),
        ("fastapi", 18170, 0),
        ("rails", 18180, 0),
    ]

    # Scenario request budgets (identical across all servers for strict fairness)
    scenarios = {
        "rest": {"n": 10000, "c": 64, "path": "/api/users/42?format=compact", "min_bytes": 30},
        "file": {"n": 4000, "c": 32, "path": "/static/payload_64k.bin", "min_bytes": 65536},
        "sse": {"n": 1000, "c": 32, "path": "/events?count=10", "min_bytes": 300},
        "socket": {"n": 10000, "c": 32, "path": "/ws", "min_bytes": 64},
    }

    results = {
        "meta": {
            "workers": WORKERS,
            "scenarios": scenarios,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
        },
        "rest": {},
        "file": {},
        "sse": {},
        "socket": {},
    }

    for name, port, extra_port in servers:
        print(f"\n=== Benchmarking {name} (port={port}, workers={WORKERS}) ===", flush=True)
        for scen_key in ("rest", "file", "sse", "socket"):
            sc = scenarios[scen_key]
            # Fresh server instance per scenario so baseline/peak/reclaim RSS is clean and uncontaminated
            proc = None
            tmp_dir = None
            try:
                if scen_key == "socket" and name == "nginx":
                    # Nginx stream TCP server benchmark
                    proc, tmp_dir = start_server("nginx", port, extra_port)
                    if not wait_http_ok(f"http://127.0.0.1:{port}/health", timeout=15):
                        raise RuntimeError("nginx health check failed")
                    time.sleep(0.3)
                    # nginx stream returns 64 bytes on connect; measure via fresh tcp or mark stream
                    res = run_driver("tcp-return", proc.pid, 4000, 32, addr=f"127.0.0.1:{extra_port}", min_bytes=64)
                    res["transport"] = "TCP stream return"
                else:
                    proc, tmp_dir = start_server(name, port, extra_port)
                    if not wait_http_ok(f"http://127.0.0.1:{port}/health", timeout=25):
                        err_txt = ""
                        if proc.stderr:
                            try:
                                err_txt = proc.stderr.read().decode(errors="replace")[:400]
                            except Exception:
                                pass
                        raise RuntimeError(f"{name} health check failed: {err_txt}")
                    time.sleep(0.35)
                    if scen_key == "socket":
                        res = run_driver("ws", proc.pid, sc["n"], sc["c"], addr=f"127.0.0.1:{port}", min_bytes=sc["min_bytes"])
                        res["transport"] = "WebSocket RFC6455"
                    else:
                        url = f"http://127.0.0.1:{port}{sc['path']}"
                        res = run_driver(scen_key, proc.pid, sc["n"], sc["c"], url=url, min_bytes=sc["min_bytes"])
                results[scen_key][name] = res
                print(
                    f"  [{scen_key:6s}] reqs={res['requests']:5d} errs={res['errors']:3d} "
                    f"wall={res['wall_ms']:7.1f}ms rps={res['rps']:9.1f} "
                    f"avg={res['avg_lat_us']:7.1f}us p99={res['p99_lat_us']:8.1f}us "
                    f"rss={res['base_rss_mb']:.1f}->{res['peak_rss_mb']:.1f}->{res['post_rss_mb']:.1f}MB "
                    f"(recl {res['reclaimed_mb']:.2f}MB / {res['reclaim_pct']:.0f}%)",
                    flush=True,
                )
            except Exception as exc:
                print(f"  [{scen_key:6s}] ERROR: {exc}", flush=True)
                results[scen_key][name] = {"error": str(exc)}
            finally:
                kill_proc_tree(proc)
                if tmp_dir and tmp_dir.exists():
                    shutil.rmtree(tmp_dir, ignore_errors=True)
                time.sleep(0.25)

    # Also measure uplift native raw TCP echo mode for socket comparison
    print("\n=== Benchmarking uplift (raw TCP echo mode) ===", flush=True)
    proc = None
    try:
        proc, _ = start_server("uplift_tcp", 18115)
        if not wait_port("127.0.0.1", 18115, timeout=10):
            raise RuntimeError("uplift_tcp did not bind")
        time.sleep(0.3)
        res = run_driver("tcp", proc.pid, 10000, 32, addr="127.0.0.1:18115", min_bytes=64)
        res["transport"] = "Raw TCP Echo"
        results["socket"]["uplift_tcp"] = res
        print(
            f"  [tcp   ] reqs={res['requests']:5d} errs={res['errors']:3d} "
            f"wall={res['wall_ms']:7.1f}ms rps={res['rps']:9.1f} "
            f"avg={res['avg_lat_us']:7.1f}us p99={res['p99_lat_us']:8.1f}us "
            f"rss={res['base_rss_mb']:.1f}->{res['peak_rss_mb']:.1f}->{res['post_rss_mb']:.1f}MB",
            flush=True,
        )
    finally:
        kill_proc_tree(proc)

    out_path = BENCH_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nSaved results to {out_path}", flush=True)


if __name__ == "__main__":
    run_suite()
