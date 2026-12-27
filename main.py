#!/usr/bin/env python3
"""Entrypoint. Default = dry-run (copies PREDICTED.json to output/, prints plan).
Live: PREDICTED_API_KEY=... COMMIT8=xxxxxxxx python3 main.py --live
Every race order is tagged client_order_id mf1.<commit8>.<n> (>=80% required).
"""
import argparse, json, logging, os, shutil, sys
from datetime import datetime
from zoneinfo import ZoneInfo

from config import Config
from strategy import target_weights, plan_orders, risk_check
import quotes

ET = ZoneInfo("America/New_York")

def nyse_open(now=None):
    now = now or datetime.now(ET)
    if now.weekday() >= 5:
        return False
    mins = now.hour * 60 + now.minute
    return 9 * 60 + 35 <= mins <= 15 * 60 + 55   # avoid open/close auctions

def load_state(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"order_counter": 0, "tranche_index": 0, "sessions_traded": []}

def save_state(path, state):
    with open(path, "w") as f:
        json.dump(state, f, indent=2)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="actually place paper orders")
    ap.add_argument("--force", action="store_true", help="ignore NYSE-hours guard (testing only)")
    args = ap.parse_args()
    cfg = Config()
    logging.basicConfig(filename=cfg.log_path, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("bot")
    log.addHandler(logging.StreamHandler(sys.stdout))

    # Grader requirement: entrypoint copies PREDICTED.json to /output/PREDICTED.json
    os.makedirs("output", exist_ok=True)
    src = "PREDICTED.json" if os.path.exists("PREDICTED.json") else "/bot/PREDICTED.json"
    if os.path.exists(src):
        shutil.copy(src, "output/PREDICTED.json")
        if os.path.isdir("/output"):
            shutil.copy(src, "/output/PREDICTED.json")
        log.info("copied PREDICTED.json to output/")
    else:
        log.warning("PREDICTED.json missing (bind step not done yet)")

    state = load_state(cfg.state_path)
    today = datetime.now(ET).date().isoformat()
    if today not in state["sessions_traded"]:
        state["tranche_index"] = len(state["sessions_traded"])
        state["sessions_traded"].append(today)

    mom = {}
    for s in cfg.symbols:
        try:
            mom[s] = quotes.momentum(s)
        except Exception as e:
            log.warning("momentum %s failed: %s", s, e); mom[s] = 0.0
    targets = target_weights(cfg, mom)
    log.info("momentum=%s targets=%s tranche=%s", mom, targets, state["tranche_index"])

    if not args.live:
        equity = 100_000.0
        plan = plan_orders(cfg, equity, {}, targets, state["tranche_index"])
        log.info("DRY-RUN plan on $100k paper: %s", plan)
        save_state(cfg.state_path, state)
        return

    cfg.validate_live()
    if not nyse_open() and not args.force:
        log.info("NYSE closed, not trading"); return
    from venue import Venue
    v = Venue(cfg.api_base, cfg.api_key)
    acct = v.account()
    equity = float(acct.get("equity") or acct.get("equity_usd") or 100_000)
    day_pnl = float(acct.get("day_pnl_pct") or 0.0)
    if risk_check(cfg, day_pnl, 0.0) == "halt":
        log.warning("daily loss halt, no new orders"); return
    pos = {}
    for p in v.positions().get("positions", []):
        pos[p["symbol"]] = float(p.get("market_value") or p.get("value_usd") or 0)
    for symbol, side, notional in plan_orders(cfg, equity, pos, targets, state["tranche_index"]):
        state["order_counter"] += 1
        coid = f"mf1.{cfg.commit8}.{state['order_counter']}"
        try:
            price = quotes.last_price(symbol)
            limit = price * (1.001 if side == "buy" else 0.999)
        except Exception:
            limit = None
        resp = v.place_order(symbol=symbol, side=side, notional_usd=notional,
                             client_order_id=coid, limit_price=limit)
        log.info("order %s %s %s $%s -> %s", coid, side, symbol, notional, str(resp)[:200])
        save_state(cfg.state_path, state)   # persist counter after every order (idempotency)
    save_state(cfg.state_path, state)

if __name__ == "__main__":
    main()
