"""Configuration. Secrets come only from environment variables, never from files."""
import os
from dataclasses import dataclass, field

@dataclass
class Config:
    api_base: str = field(default_factory=lambda: os.environ.get("PREDICTED_API_BASE", "https://predicted.gg"))
    api_key: str = field(default_factory=lambda: os.environ.get("PREDICTED_API_KEY", ""))
    commit8: str = field(default_factory=lambda: os.environ.get("COMMIT8", ""))
    symbols: tuple = ("SPY", "QQQ", "IWM")
    weights: dict = field(default_factory=lambda: {"SPY": 0.50, "QQQ": 0.30, "IWM": 0.20})
    max_gross: float = 0.60          # at most 60% of equity invested (MPPM gamma=10 punishes variance)
    max_per_symbol: float = 0.30
    tranche_frac: float = 0.34       # enter in ~3 tranches across sessions -> >=10 fills with exits
    daily_loss_halt: float = -0.02   # stop opening new risk after -2% day
    position_stop: float = -0.03
    position_take_profit: float = 0.04
    min_order_usd: float = 500.0
    rebalance_band: float = 0.05     # only trade if target differs by >5% of equity
    state_path: str = "state.json"
    log_path: str = "bot.log"

    def validate_live(self):
        if not self.api_key:
            raise SystemExit("PREDICTED_API_KEY env var required for --live (never commit it)")
        if len(self.commit8) != 8:
            raise SystemExit("COMMIT8 env var must be first 8 chars of repo commit SHA")
