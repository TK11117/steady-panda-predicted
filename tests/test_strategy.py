import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config import Config
from strategy import target_weights, plan_orders, risk_check
from bind import nonce_for
from main import nyse_open
from datetime import datetime
from zoneinfo import ZoneInfo

cfg = Config()

def test_targets_capped():
    t = target_weights(cfg, {"SPY": 0.02, "QQQ": 0.03, "IWM": 0.01})
    assert sum(t.values()) <= cfg.max_gross + 1e-9
    assert all(v <= cfg.max_per_symbol + 1e-9 for v in t.values())

def test_all_down_cash():
    t = target_weights(cfg, {"SPY": -0.05, "QQQ": -0.06, "IWM": -0.04})
    assert all(v == 0 for v in t.values())

def test_plan_tranches_and_min():
    t = target_weights(cfg, {"SPY": 0.02, "QQQ": 0.02, "IWM": 0.02})
    p0 = plan_orders(cfg, 100_000, {}, t, 0)
    p2 = plan_orders(cfg, 100_000, {}, t, 2)
    assert p0 and all(n >= cfg.min_order_usd for _, _, n in p0)
    assert sum(n for _, _, n in p2) > sum(n for _, _, n in p0)

def test_sell_capped_by_position():
    t = {s: 0.0 for s in cfg.symbols}
    p = plan_orders(cfg, 100_000, {"SPY": 10_000}, t, 2)
    assert p == [("SPY", "sell", 10000.0)] or all(n <= 10_000 for _, _, n in p)

def test_risk():
    assert risk_check(cfg, -0.03, 0) == "halt"
    assert risk_check(cfg, 0, -0.04) == "exit"
    assert risk_check(cfg, 0, 0.05) == "exit"
    assert risk_check(cfg, 0, 0.01) == "ok"

def test_nonce():
    n = nonce_for("daring-panda-53-4136")
    assert n.startswith("mf1:") and len(n) == 44 and n == nonce_for("daring-panda-53-4136")

def test_hours():
    et = ZoneInfo("America/New_York")
    assert nyse_open(datetime(2026, 12, 28, 10, 0, tzinfo=et))      # Monday
    assert not nyse_open(datetime(2026, 12, 26, 10, 0, tzinfo=et))  # Saturday
    assert not nyse_open(datetime(2026, 12, 28, 20, 0, tzinfo=et))

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("all tests passed")
