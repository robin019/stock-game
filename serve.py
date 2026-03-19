#!/usr/bin/env python3
"""啟動本機 HTTP server 供隨機選股轉盤網站使用。

用法:
  python serve.py                        # 預設使用當前目錄的 stock_data.json
  python serve.py /path/to/stock_data.json  # 指定 JSON 路徑
  python serve.py -p 8080 data.json      # 指定 port
"""

import argparse
import http.server
import json
import os
import shutil
import sys
import webbrowser
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="啟動隨機選股轉盤網站")
    parser.add_argument("json_path", nargs="?", default=None,
                        help="stock_data.json 的路徑（預設: 當前目錄的 stock_data.json）")
    parser.add_argument("-p", "--port", type=int, default=9876, help="HTTP port（預設: 9876）")
    parser.add_argument("--no-open", action="store_true", help="不自動開啟瀏覽器")
    args = parser.parse_args()

    json_src = Path(args.json_path) if args.json_path else SCRIPT_DIR / "stock_data.json"
    json_dest = SCRIPT_DIR / "stock_data.json"

    if not json_src.exists():
        print(f"錯誤: 找不到 {json_src}")
        sys.exit(1)

    if json_src.resolve() != json_dest.resolve():
        shutil.copy2(json_src, json_dest)
        print(f"已複製 {json_src} → {json_dest}")

    with open(json_dest, encoding="utf-8") as f:
        data = json.load(f)
    total = len(data.get("listed", [])) + len(data.get("otc", [])) + len(data.get("etf", []))
    print(f"資料日期: {data.get('date', '?')}  共 {total} 檔股票")

    os.chdir(SCRIPT_DIR)

    url = f"http://localhost:{args.port}"
    print(f"\n啟動 server: {url}")
    print("按 Ctrl+C 停止\n")

    if not args.no_open:
        webbrowser.open(url)

    handler = http.server.SimpleHTTPRequestHandler
    with http.server.HTTPServer(("", args.port), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止")


if __name__ == "__main__":
    main()
