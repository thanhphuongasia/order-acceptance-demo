"""Mirai-do store: a small Japanese web shop on the standard library only.

    SHOP_PASSWORD=... SHOP_ACCOUNTS=a@example.com,b@example.com python app.py <port>

Listens on 127.0.0.1 only. Optional: SHOP_LATENCY_MS delays every page by that many milliseconds.
"""
from __future__ import annotations

import hmac
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import views
from catalog import PRODUCTS

HERE = Path(__file__).resolve().parent
VERSION = '1.0.0'
MAX_BODY = 64 * 1024
PAGE_PATHS = ('/home', '/cart', '/order/new', '/orders/1')


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(1)


def git_commit() -> str:
    try:
        out = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=HERE, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        fail('cannot run git rev-parse HEAD')
    commit = out.stdout.strip()
    if out.returncode != 0 or not commit:
        fail('the app directory is not inside a git repository')
    return commit


def read_config() -> tuple[int, str, set[str], float]:
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        fail('usage: python app.py <port>')
    password = os.environ.get('SHOP_PASSWORD') or ''
    accounts = {a.strip() for a in (os.environ.get('SHOP_ACCOUNTS') or '').split(',') if a.strip()}
    if not password or not accounts:
        fail('SHOP_PASSWORD and SHOP_ACCOUNTS must be set')
    try:
        latency = max(float(os.environ.get('SHOP_LATENCY_MS') or 0), 0) / 1000
    except ValueError:
        fail('SHOP_LATENCY_MS must be a number')
    return int(sys.argv[1]), password, accounts, latency


def cookie(header: str | None, key: str) -> str | None:
    for part in (header or '').split(';'):
        k, _, v = part.strip().partition('=')
        if k == key:
            return v
    return None


def main() -> None:
    port, password, accounts, latency = read_config()
    commit = git_commit()
    names = {a.split('@')[0] for a in accounts}
    lock = threading.Lock()
    sessions: dict[str, str] = {}              # session id -> account name
    carts: dict[str, dict[int, int]] = {}      # one cart per login (cookie `cart`): product id -> quantity

    def who(header: str | None) -> str | None:
        with lock:
            name = sessions.get(cookie(header, 'session') or '')
        return name if name in names else None

    def lines_of(header: str | None) -> views.Lines:
        with lock:
            cart = dict(carts.get(cookie(header, 'cart') or '', {}))
        return [(pid, *PRODUCTS[pid], q) for pid, q in cart.items()]

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):          # never print a request: the login form carries the password
            pass

        def send(self, status: int, body: bytes = b'', ctype='text/html; charset=utf-8', extra=None):
            self.send_response(status)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            for k, v in (extra or {}).items():
                for x in (v if isinstance(v, list) else [v]):
                    self.send_header(k, x)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split('?')[0]
            if path == '/version':
                return self.send(200, json.dumps({'version': VERSION, 'commit': commit}).encode(), 'application/json')
            if latency:
                time.sleep(latency)
            if path in ('/', '/login'):
                return self.send(200, views.login())
            is_product = path.startswith('/products/')
            if path not in PAGE_PATHS and not is_product:
                return self.send(404, views.not_found())
            name = who(self.headers.get('Cookie'))
            if name is None:
                return self.send(303, extra={'Location': '/login'})
            lines = lines_of(self.headers.get('Cookie'))
            count = sum(q for _, _, _, q in lines)
            if path == '/home':
                return self.send(200, views.home(name, count))
            if is_product:
                tail = path.rsplit('/', 1)[1]
                pid = int(tail) if tail.isascii() and tail.isdigit() else 0
                if pid not in PRODUCTS:
                    return self.send(404, views.not_found(count))
                return self.send(200, views.product(pid, count))
            if path == '/cart':
                return self.send(200, views.cart(lines, count))
            if path == '/order/new':
                if not lines:
                    return self.send(303, extra={'Location': '/cart'})
                return self.send(200, views.new_order(lines, count))
            return self.send(200, views.order_one(count))

        def do_POST(self):
            path = self.path.split('?')[0]
            if latency:
                time.sleep(latency)
            try:
                size = int(self.headers.get('Content-Length') or 0)
            except ValueError:
                size = -1
            if not 0 <= size <= MAX_BODY:
                return self.send(400, views.not_found())
            form = {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode('utf-8', 'replace')).items()}
            if path == '/cart/add':
                cart_id = cookie(self.headers.get('Cookie'), 'cart')
                if who(self.headers.get('Cookie')) is None or cart_id not in carts:
                    return self.send(303, extra={'Location': '/login'})
                pid, qty = form.get('product', ''), form.get('qty', '1')
                if not (pid.isascii() and pid.isdigit() and int(pid) in PRODUCTS
                        and qty.isascii() and qty.isdigit() and 1 <= int(qty) <= 9):
                    return self.send(400, views.not_found())
                with lock:
                    carts[cart_id][int(pid)] = int(qty)            # SET, not add: a retried click never sums up
                return self.send(303, extra={'Location': '/cart'})
            if path != '/login':
                return self.send(404)
            email = form.get('email') or ''
            if email in accounts and hmac.compare_digest(form.get('password', '').encode(), password.encode()):
                session_id, cart_id = os.urandom(16).hex(), os.urandom(8).hex()
                with lock:
                    sessions[session_id] = email.split('@')[0]
                    carts[cart_id] = {}                            # a new login is a new, empty cart
                return self.send(303, extra={'Location': '/home', 'Set-Cookie': [
                    f'session={session_id}; Path=/; HttpOnly', f'cart={cart_id}; Path=/']})
            return self.send(200, views.login(views.T['bad_login']))

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    server.daemon_threads = True
    server.serve_forever()


if __name__ == '__main__':
    main()
