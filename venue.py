"""predicted.gg HTTP client (stdlib only). Paper trading; no real money."""
import json, urllib.request, urllib.error

class VenueError(Exception):
    pass

class Venue:
    def __init__(self, base, api_key, timeout=20):
        self.base = base.rstrip("/")
        self.key = api_key
        self.timeout = timeout

    def _req(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("authorization", f"Bearer {self.key}")
        if data:
            req.add_header("content-type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            raise VenueError(f"{method} {path} -> {e.code} {e.read().decode()[:300]}") from e

    def status(self):    return self._req("GET", "/v1/status")
    def account(self):   return self._req("GET", "/v1/account")
    def positions(self): return self._req("GET", "/v1/positions")
    def orders(self, after=0): return self._req("GET", f"/v1/orders?after={after}")

    def place_order(self, *, symbol, side, notional_usd, client_order_id, limit_price=None):
        body = {
            "client_order_id": client_order_id,
            "symbol": symbol,
            "asset_class": "stock",
            "side": side,
            "notional": f"{notional_usd:.2f}",   # decimal string, never a number
            "type": "limit" if limit_price else "market",
            "time_in_force": "day",
        }
        if limit_price:
            body["limit_price"] = f"{limit_price:.2f}"
        return self._req("POST", "/v1/orders", body)

    def cancel(self, order_id):
        return self._req("DELETE", f"/v1/orders/{order_id}")
