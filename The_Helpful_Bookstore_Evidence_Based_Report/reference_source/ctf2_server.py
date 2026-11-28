#!/usr/bin/env python3
"""
CHALLENGE 2 - "The Helpful Bookstore" (local training lab)

Python standard library only (no pip install needed).
Listens on 127.0.0.1:8000 ONLY. Stop Challenge 1's server first (Ctrl+C).

Run:   python3 ctf2_server.py
Stop:  Ctrl + C

Do NOT read the rest of this file before finishing the challenge.
"""
import base64
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 8000


def _d(s):
    return base64.b64decode(s).decode()


F1, F2, F3, F4 = _d("RkxBR3tqYXZhc2NyaXB0X2ZpbGVzX2xlYWtfdGhlX21hcH0="), _d("RkxBR3tsb2dnZWRfaW5faXNfbm90X3RoZV9zYW1lX2FzX2FsbG93ZWR9"), _d("RkxBR3tpZG9yX3NvbWVvbmVfZWxzZXNfb3JkZXJ9"), _d("RkxBR3tmb3Jnb3R0ZW5fZW5kcG9pbnRfbm9fYXV0aH0=")

USERS = {"guest": "guest123", "admin": "Xq9!rT2#vLm8"}
TOKENS = {}

ORDERS = {
    1001: {"owner": "guest", "customer": "Guest User", "item": "Learn Python the Easy Way",
           "total": 2450, "address": "12 Lake Road, Colombo 07", "phone": "077-0000001",
           "note": "Thanks for shopping with us! " + F2},
    1002: {"owner": "nimali", "customer": "Nimali Perera", "item": "Cooking with Coconut",
           "total": 3100, "address": "45 Temple Lane, Kandy", "phone": "071-5550123",
           "note": "Gift wrap please. " + F3},
    1003: {"owner": "kasun", "customer": "Kasun Silva", "item": "Intro to Networking",
           "total": 5200, "address": "8 Beach Road, Galle", "phone": "076-5550456",
           "note": "Deliver after 5pm."},
    1004: {"owner": "dilani", "customer": "Dilani Fernando", "item": "Garden Design",
           "total": 1800, "address": "3 Hill Street, Nuwara Eliya", "phone": "070-5550789",
           "note": ""},
    1005: {"owner": "admin", "customer": "BookNest Staff", "item": "Office supplies",
           "total": 15000, "address": "BookNest HQ, Colombo 03", "phone": "011-5550000",
           "note": "Internal: the nightly customer export lives at "
                   "/api/v1/internal/export - lock it down before launch!"},
}

HOME = """<!DOCTYPE html>
<html><head><title>BookNest - Online Bookstore</title></head>
<body style="font-family:sans-serif;max-width:640px;margin:40px auto">
<h1>BookNest</h1>
<p>Sri Lanka's friendly online bookstore. Our new customer portal is in beta.</p>
<p><b>Demo account for beta testers:</b> username <code>guest</code>, password <code>guest123</code></p>
<p>Portal status: <span id="status">loading...</span></p>
<script src="/static/app.js"></script>
</body></html>"""

APP_JS = ("""// BookNest portal client v0.3
// dev note: flag 1 -> """ + F1 + """

const API = "/api/v1";
let token = null;

async function login(username, password) {
  const r = await fetch(API + "/login", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({username: username, password: password})
  });
  const data = await r.json();
  token = data.token;
  return data;
}

async function getOrder(id) {
  const r = await fetch(API + "/orders/" + id, {
    headers: {"X-Auth-Token": token}
  });
  return r.json();
}

async function myOrders() {
  const r = await fetch(API + "/orders", {headers: {"X-Auth-Token": token}});
  return r.json();
}

document.getElementById("status").textContent = "beta";
""")


class Handler(BaseHTTPRequestHandler):
    server_version = "BookNest/1.2"

    def _send(self, code, body, ctype="text/html"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, indent=2), "application/json")

    def _user(self):
        return TOKENS.get(self.headers.get("X-Auth-Token", ""))

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        p = self.path.split("?")[0].rstrip("/") or "/"
        if p == "/":
            return self._send(200, HOME)
        if p == "/static/app.js":
            return self._send(200, APP_JS, "application/javascript")
        if p == "/api/v1/internal/export":
            # BUG (intentional): no authentication here
            customers = [{"name": o["customer"], "phone": o["phone"]} for o in ORDERS.values()]
            return self._json(200, {"flag": F4, "customers": customers})
        if p == "/api/v1/orders":
            u = self._user()
            if not u:
                return self._json(401, {"error": "login required"})
            mine = [i for i, o in ORDERS.items() if o["owner"] == u]
            return self._json(200, {"your_order_ids": mine})
        if p.startswith("/api/v1/orders/"):
            u = self._user()
            if not u:
                return self._json(401, {"error": "login required"})
            try:
                oid = int(p.rsplit("/", 1)[1])
            except ValueError:
                return self._json(400, {"error": "bad order id"})
            o = ORDERS.get(oid)
            if not o:
                return self._json(404, {"error": "order not found"})
            # BUG (intentional): we check that the user is logged in,
            # but never check that the order belongs to them.
            out = {k: v for k, v in o.items() if k != "owner"}
            out["order_id"] = oid
            return self._json(200, out)
        return self._json(404, {"error": "not found"})

    def do_POST(self):
        p = self.path.split("?")[0].rstrip("/")
        if p == "/api/v1/login":
            try:
                n = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(n) or b"{}")
            except Exception:
                return self._json(400, {"error": "bad json"})
            u, pw = body.get("username"), body.get("password")
            if USERS.get(u) == pw and pw is not None:
                t = secrets.token_hex(16)
                TOKENS[t] = u
                return self._json(200, {"token": t, "user": u})
            return self._json(401, {"error": "invalid credentials"})
        return self._json(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    print(f"Lab running at http://{HOST}:{PORT}  (Ctrl+C to stop)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
