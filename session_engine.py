"""
Part 8: Session-wise Behavior
Current UTC time ke basis par batata hai abhi kaunsa trading session active hai.
"""

from datetime import datetime, timezone


# Rough session windows in UTC (approximate, overlaps possible)
SESSION_WINDOWS = {
    "Asian": (0, 9),
    "London": (7, 16),
    "New York": (12, 21),
}


def get_active_sessions() -> list:
    """Current UTC hour ke basis par active session(s) return karta hai."""
    hour = datetime.now(timezone.utc).hour
    active = []
    for name, (start, end) in SESSION_WINDOWS.items():
        if start <= hour < end:
            active.append(name)
    return active if active else ["Off-hours (low liquidity)"]


def session_notes() -> dict:
    """Har session ke liye ek chhota context note — general trading knowledge se."""
    return {
        "Asian": "Range-bound movement zyada, lower volatility — JPY pairs active rehte hain.",
        "London": "Volatility badhti hai — EUR/GBP pairs mein bade moves is session mein aate hain.",
        "New York": "Highest volume — US news/data releases isi session mein aate hain, USD pairs active.",
    }
