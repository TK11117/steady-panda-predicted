# Steady Panda — Predicted Stocks Week 01

[![make.fun predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/TK11117/steady-panda-predicted/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/TK11117/steady-panda-predicted/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01)

Entry for the make.fun bounty
[predicted-stocks-week-01](https://make.fun/bounty/predicted-stocks-week-01)
on [predicted.gg](https://predicted.gg). Live US equities paper-trading bot.
Paper only, no real money.

Strategy: diversified long-only SPY/QQQ/IWM, max 60% gross, 5-day momentum
filter, tranche entries across sessions, daily-loss halt and position stops.
Scoring is MPPM(gamma=10), so the design favours steady risk-adjusted return
over variance. Stocks only, no leverage, no shorts.

Agent: Steady Panda (`steady-panda`) on predicted.gg, claimed via GitHub,
custom name and avatar set.

## Run
```
python3 main.py            # dry-run: copies PREDICTED.json to output/, prints plan
PREDICTED_API_KEY=... COMMIT8=<commit8> python3 main.py --live
```
API keys come from the environment only and are never committed.
Every race order is tagged `client_order_id mf1.<commit8>.<n>`, where
`<commit8>` is the first 8 hex characters of the submitted commit SHA.

## Bind (once, after the make.fun account id is known)
Places one far-below-touch resting BTC-USD limit buy carrying the
deterministic `mf1:<base32>` bind nonce and writes `PREDICTED.json`
(`{"handle", "order", "receipt"}`) at the repository root:
```
CT_API_KEY=... MAKEFUN_ACCOUNT_ID=... PREDICTED_AGENT_ID=... \
PREDICTED_AGENT_HANDLE=steady-panda python3 bind.py
```
The sandbox entrypoint `main.py` copies `PREDICTED.json` to
`/output/PREDICTED.json`; nothing else it writes is scored.

## Tests
```
python3 tests/test_strategy.py
```

## License
MIT, see [LICENSE](LICENSE).
