#!/usr/bin/env python3
"""Generates flat monochrome Light and Dark SVG benchmark charts from benchmarks/results.json."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "benchmarks/results.json"
ASSETS = ROOT / "docs/assets"

LABELS = {
    "uplift": "uplift (up)",
    "uplift_tcp": "uplift (TCP)",
    "nginx": "nginx 1.26",
    "actix": "actix-web (Rust)",
    "fiber": "fiber (Go)",
    "minimal_api": "Minimal API (.NET)",
    "express": "express (Node 24)",
    "fastapi": "FastAPI (Python)",
    "rails": "Rails 8 (Puma)",
}

THEMES = {
    "dark": {
        "bg": "#000000",
        "surface": "#111111",
        "border": "#262626",
        "ink": "#ffffff",
        "sub": "#a1a1aa",
        "muted": "#52525b",
        "bar_hi": "#ffffff",
        "bar_lo": "#52525b",
    },
    "light": {
        "bg": "#ffffff",
        "surface": "#fafafa",
        "border": "#eaeaea",
        "ink": "#101216",
        "sub": "#52525b",
        "muted": "#a1a1aa",
        "bar_hi": "#101216",
        "bar_lo": "#a1a1aa",
    },
}


def render_4panel_chart(data: dict, metric: str, title: str, unit: str, higher_better: bool, theme_name: str, out_path: Path):
    th = THEMES[theme_name]
    panels = [
        ("rest", "REST API (10K reqs, C=64)"),
        ("file", "File Serving (4K x 64 KiB, C=32)"),
        ("sse", "SSE (1K streams x 10 ev, C=32)"),
        ("socket", "Socket (10K x 64B echo, C=32)"),
    ]
    order_base = ["uplift", "nginx", "actix", "fiber", "minimal_api", "express", "fastapi", "rails"]

    width = 960
    pad_x = 24
    col_w = 444
    row_h = 248
    header_h = 56
    height = header_h + row_h * 2 + 24

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{title}">',
        "  <style>",
        "    @import url('https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@400;500;700&amp;display=swap');",
        f"    .t {{ font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 16px; font-weight: 700; fill: {th['ink']}; }}",
        f"    .st {{ font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 11px; font-weight: 500; fill: {th['sub']}; }}",
        f"    .pt {{ font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; font-weight: 700; fill: {th['ink']}; }}",
        f"    .lb {{ font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 11px; font-weight: 500; fill: {th['sub']}; }}",
        f"    .lbhi {{ font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 11px; font-weight: 700; fill: {th['ink']}; }}",
        f"    .val {{ font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 10.5px; font-weight: 500; fill: {th['ink']}; font-variant-numeric: tabular-nums; }}",
        "  </style>",
        f'  <rect width="{width}" height="{height}" fill="{th["bg"]}"/>',
        f'  <text x="{pad_x}" y="28" class="t">{title}</text>',
        f'  <text x="{pad_x}" y="44" class="st">4 workers per server | localhost Linux 5.15 | {"higher is better" if higher_better else "lower is better"} ({unit})</text>',
        f'  <line x1="{pad_x}" y1="52" x2="{width - pad_x}" y2="52" stroke="{th["border"]}" stroke-width="1"/>',
    ]

    for idx, (pkey, ptitle) in enumerate(panels):
        col = idx % 2
        row = idx // 2
        ox = pad_x + col * (col_w + 24)
        oy = header_h + 12 + row * row_h

        lines.append(f'  <rect x="{ox}" y="{oy}" width="{col_w}" height="{row_h - 14}" fill="{th["surface"]}" stroke="{th["border"]}" stroke-width="1"/>')
        lines.append(f'  <text x="{ox + 14}" y="{oy + 22}" class="pt">{ptitle}</text>')

        entries = []
        for k in order_base:
            item = data[pkey].get(k)
            if not item or "error" in item:
                continue
            v = float(item.get(metric, 0.0))
            entries.append((k, v))

        if higher_better:
            entries.sort(key=lambda kv: kv[1], reverse=True)
        else:
            entries.sort(key=lambda kv: kv[1])

        max_v = max((v for _, v in entries), default=1.0)
        if max_v <= 0:
            max_v = 1.0

        label_w = 136
        bar_max_w = col_w - label_w - 92
        y_base = oy + 40
        step_y = 23

        for bi, (k, v) in enumerate(entries):
            y = y_base + bi * step_y
            is_up = k.startswith("uplift")
            bw = max(2.0, (v / max_v) * bar_max_w)
            fill = th["bar_hi"] if is_up else th["bar_lo"]
            lcls = "lbhi" if is_up else "lb"
            if unit == "req/s":
                v_str = f"{v:,.0f}"
            else:
                v_str = f"{v:.1f} MB"
            lines.append(f'  <text x="{ox + 14}" y="{y + 11}" class="{lcls}">{LABELS[k]}</text>')
            lines.append(f'  <rect x="{ox + label_w}" y="{y + 1}" width="{bw:.1f}" height="12" fill="{fill}"/>')
            lines.append(f'  <text x="{ox + label_w + bw + 6:.1f}" y="{y + 11}" class="val">{v_str}</text>')

    lines.append("</svg>\n")
    out_path.write_text("\n".join(lines))


def main():
    data = json.loads(RESULTS.read_text())
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        render_4panel_chart(
            data,
            metric="rps",
            title="uplift Benchmark — Throughput (req/s or msg/s)",
            unit="req/s",
            higher_better=True,
            theme_name=theme,
            out_path=ASSETS / f"bench_throughput_{theme}.svg",
        )
        render_4panel_chart(
            data,
            metric="peak_rss_mb",
            title="uplift Benchmark — Peak Resident Memory (RSS)",
            unit="MB",
            higher_better=False,
            theme_name=theme,
            out_path=ASSETS / f"bench_memory_{theme}.svg",
        )
    print("Generated 4 monochrome benchmark SVG charts in", ASSETS)


if __name__ == "__main__":
    main()
