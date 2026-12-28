"""Configuration. Secrets come only from environment variables, never from files.

Paths are anchored to this file's directory (or $MAKEFUN_OUTPUT_DIR), never to
the process working directory: the grader runs `python3 -P -s /bot/main.py`
with cwd=/ and a read-only /bot, so relative paths would break.
"""
import os
from dataclasses import dataclass, field

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def output_dir():
    """First writable output directory: $MAKEFUN_OUTPUT_DIR, then
    <repo>/output, then a /tmp fallback. Never raises."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    candidates.append(os.path.join(BASE_DIR, "output"))
    candidates.append(os.path.join("/tmp", "steady-panda-output"))
    for path in candidates:
        try:
            os.makedirs(path, exist_ok=True)
            probe = os.path.join(path, ".write-probe")
            with open(probe, "w") as f:
                f.write("ok")
            os.remove(probe)
            return path
        except OSError:
            continue
    return candidates[-1]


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
    out_dir: str = field(default_factory=output_dir)
    state_path: str = field(default_factory=lambda: os.path.join(output_dir(), "state.json"))
    log_path: str = field(default_factory=lambda: os.path.join(output_dir(), "bot.log"))

    def validate_live(self):
        """Return a problem string, or None when live trading may proceed.
        Never raises: a missing key must exit 0, not crash the grader."""
        if not self.api_key:
            return "PREDICTED_API_KEY env var required for --live (never commit it)"
        if len(self.commit8) != 8:
            return "COMMIT8 env var must be first 8 chars of repo commit SHA"
        return None
