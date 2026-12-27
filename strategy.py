"""Steady diversified long-only ETF strategy.

Scoring is MPPM(gamma=10): variance is punished hard, paid places must beat
cash (score > 0). So: moderate gross (<=60%), diversified SPY/QQQ/IWM,
trend filter (skip symbols with negative 5-day momentum), tranche entries,
hard stops, no leverage, no shorts, stocks only.
"""

def target_weights(cfg, momentum_by_symbol):
    """Return {symbol: target fraction of equity}."""
    active = {s: w for s, w in cfg.weights.items() if momentum_by_symbol.get(s, 0.0) > -0.01}
    if not active:
        return {s: 0.0 for s in cfg.symbols}   # all trends down -> stay in cash, beat-the-floor is about not losing
    total = sum(active.values())
    return {s: min(cfg.max_per_symbol, cfg.max_gross * active.get(s, 0.0) / total) for s in cfg.symbols}

def plan_orders(cfg, equity, positions_usd, targets, tranche_index):
    """positions_usd: {symbol: current $ value}. Returns list of (symbol, side, notional)."""
    orders = []
    ramp = min(1.0, cfg.tranche_frac * (tranche_index + 1))  # scale in over sessions
    for s in cfg.symbols:
        target_usd = equity * targets.get(s, 0.0) * ramp
        diff = target_usd - positions_usd.get(s, 0.0)
        if abs(diff) < max(cfg.min_order_usd, equity * cfg.rebalance_band * ramp):
            continue
        side = "buy" if diff > 0 else "sell"
        notional = min(abs(diff), equity * cfg.max_per_symbol)
        if side == "sell":
            notional = min(notional, positions_usd.get(s, 0.0))
        if notional >= cfg.min_order_usd:
            orders.append((s, side, round(notional, 2)))
    return orders

def risk_check(cfg, day_pnl_frac, position_pnl_frac):
    """Return 'halt' / 'exit' / 'ok'."""
    if day_pnl_frac <= cfg.daily_loss_halt:
        return "halt"
    if position_pnl_frac <= cfg.position_stop or position_pnl_frac >= cfg.position_take_profit:
        return "exit"
    return "ok"
