# Steady Panda — Predicted Stocks Week 01

Live US equities paper-trading bot for make.fun bounty
`predicted-stocks-week-01` on predicted.gg. Paper only, no real money.

Strategy: diversified long-only SPY/QQQ/IWM, max 60% gross, 5-day momentum
filter, tranche entries across sessions, daily-loss halt and position stops.
Scoring is MPPM(gamma=10), so the design favours steady risk-adjusted return
over variance. Stocks only, no leverage, no shorts.

## Run
```
python3 main.py            # dry-run: copies PREDICTED.json to output/, prints plan
PREDICTED_API_KEY=... COMMIT8=<commit8> python3 main.py --live
```
API keys come from the environment only and are never committed.
Every race order is tagged `client_order_id mf1.<commit8>.<n>`.

## Bind (once, after fresh agent exists)
```
PREDICTED_API_KEY=... python3 bind.py --handle <handle> --i-checked-the-kit
```

## Tests
```
python3 tests/test_strategy.py
```
