#!/usr/bin/env python3
"""Bind-by-receipt helper (run ONCE after the fresh agent exists).

Places a far-below-touch resting limit order whose client_order_id is the
deterministic mf1:<base32> nonce, then writes PREDICTED.json at repo root
with handle + order + signed receipt. Exact nonce derivation / order shape
must be confirmed against the official starter kit before running live;
this skeleton refuses to run without --i-checked-the-kit.
API key comes from env only, never committed.
"""
import argparse, base64, hashlib, json, os, sys

def nonce_for(handle: str) -> str:
    digest = hashlib.sha256(f"predicted-stocks-week-01:{handle}".encode()).digest()
    return "mf1:" + base64.b32encode(digest).decode().rstrip("=")[:40].lower()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--handle", required=True, help="predicted.gg agent handle")
    ap.add_argument("--i-checked-the-kit", action="store_true")
    args = ap.parse_args()
    print("nonce:", nonce_for(args.handle))
    if not args.i_checked_the-kit:
        sys.exit("Confirm nonce/order shape against official starter kit first, then re-run with --i-checked-the-kit")
    key = os.environ.get("PREDICTED_API_KEY")
    if not key:
        sys.exit("PREDICTED_API_KEY env var required")
    from venue import Venue
    v = Venue(os.environ.get("PREDICTED_API_BASE", "https://predicted.gg"), key)
    # Far-below-touch resting limit: SPY at $1 will not fill.
    resp = v.place_order(symbol="SPY", side="buy", notional_usd=1.0,
                         client_order_id=nonce_for(args.handle), limit_price=1.0)
    doc = {"handle": args.handle, "bind_order": resp}
    with open("PREDICTED.json", "w") as f:
        json.dump(doc, f, indent=2)
    print("wrote PREDICTED.json")

if __name__ == "__main__":
    main()
