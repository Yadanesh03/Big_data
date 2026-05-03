# serve.py — Simple HTTP server to view the dashboard locally
# Run: python serve.py  →  auto-opens http://localhost:<PORT>/dashboard/index.html
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import http.server
import socketserver
import os
import webbrowser
import threading

os.chdir(os.path.dirname(os.path.abspath(__file__)))

handler = http.server.SimpleHTTPRequestHandler
handler.log_message = lambda *a: None   # silence per-request logs

def try_serve(start_port: int = 8080, attempts: int = 5):
    for port in range(start_port, start_port + attempts):
        try:
            with socketserver.TCPServer(("", port), handler) as httpd:
                url = f"http://localhost:{port}/dashboard/index.html"
                print(f"[OK] Serving at {url}")
                print("     Press Ctrl+C to stop.\n")
                threading.Timer(1.0, webbrowser.open, args=[url]).start()
                httpd.serve_forever()
                return
        except OSError:
            print(f"[..] Port {port} in use, trying {port + 1}...")
    print("[ERR] No free port found in range. Kill existing servers and retry.")

try_serve()
