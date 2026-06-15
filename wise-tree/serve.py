#!/usr/bin/env python3
"""智慧树本地服务器 - 在 8080 端口跑 wise-tree/

最朴素实现：纯Python http.server, 但加上自动更新 manifest 的逻辑
启动: python3 serve.py [port]
"""

import http.server
import socketserver
import json
import os
import sys
from pathlib import Path
from datetime import datetime

WISE_TREE_ROOT = Path(__file__).parent
TREE_DATA_SRC = Path.home() / "AutoGPT/.my_brain/tree"
PUBLIC_DATA_DIR = WISE_TREE_ROOT / "data"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080


def sync_data_files():
    """把 .my_brain/tree/ 下的所有 JSON 同步到 wise-tree/data/"""
    PUBLIC_DATA_DIR.mkdir(exist_ok=True)
    days = []
    if TREE_DATA_SRC.exists():
        for src in sorted(TREE_DATA_SRC.glob("*.json")):
            dst = PUBLIC_DATA_DIR / src.name
            if not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime:
                dst.write_text(src.read_text())
            days.append(src.stem)
    # 更新 manifest
    manifest = {
        "days": days,
        "updated": datetime.now().strftime("%Y-%m-%d"),
        "note": "auto-synced from ~/AutoGPT/.my_brain/tree/"
    }
    (WISE_TREE_ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False)
    )
    return days


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WISE_TREE_ROOT), **kwargs)

    def end_headers(self):
        # 禁掉缓存，方便看更新
        self.send_header("Cache-Control", "no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write(f"[{datetime.now().strftime('%H:%M:%S')}] {fmt % args}\n")


def main():
    days = sync_data_files()
    print(f"🌳 智慧树就绪 — 共 {len(days)} 天数据：")
    for d in days:
        print(f"   - {d}")
    print(f"\n>>> 浏览器打开: http://localhost:{PORT}")
    print(">>> 按 Ctrl+C 停止")
    print(">>> 每日跑：python3 serve.py  # 会自动同步最新数据\n")

    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🌱 智慧树下线。明天见。")


if __name__ == "__main__":
    main()
