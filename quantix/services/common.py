import os
from datetime import datetime, timedelta

CURRENCY = "₱"
MINUTES_PER_DAY = float(os.getenv("QUANTIX_MINUTES_PER_DAY", "2"))
NEGROS = {"negros occidental", "negros oriental"}
VISAYAS = {
    "cebu",
    "bohol",
    "iloilo",
    "capiz",
    "aklan",
    "antique",
    "guimaras",
    "leyte",
    "southern leyte",
    "samar",
    "eastern samar",
    "northern samar",
    "biliran",
    "siquijor",
}


def delivery_zone(province: str) -> tuple[float, int]:
    """Returns (shipping fee in pesos, delivery days) for a destination province."""
    name = province.strip().lower()
    if name in NEGROS:
        return 79.0, 1
    if name in VISAYAS:
        return 109.0, 2
    return 149.0, 3


def money(value: float) -> str:
    return f"{CURRENCY}{value:,.2f}"


def now() -> datetime:
    return datetime.now()


def stamp(moment: datetime) -> str:
    return moment.strftime("%m/%d/%Y %H:%M")


def sim_days(days: float) -> timedelta:
    """Courier timelines run on a compressed clock so a demo finishes in minutes."""
    return timedelta(minutes=MINUTES_PER_DAY * days)


def shipping_fee(subtotal: float, province: str = "") -> float:
    return 0.0 if subtotal <= 0 else delivery_zone(province)[0]


def delivery_days(province: str) -> int:
    return delivery_zone(province)[1]


def virtual_stamp(moment: datetime, start: datetime) -> str:
    """Shows demo-clock events at real courier pace (1 demo minute-block = 1 real day)."""
    scale = 1440 / MINUTES_PER_DAY
    return stamp(start + (moment - start) * scale)


def relative(moment: datetime) -> str:
    seconds = int((now() - moment).total_seconds())
    if seconds < 60:
        return "Just now"
    if seconds < 3600:
        return f"{seconds // 60}m ago"
    if seconds < 86400:
        return f"{seconds // 3600}h ago"
    if seconds < 7 * 86400:
        return f"{seconds // 86400}d ago"
    return moment.strftime("%b %d, %Y")


_pool = None


def parallel(*calls):
    """Runs independent database reads at the same time. Each read waits one network trip, so three
    reads cost one trip instead of three. Returns the results in the order given."""
    global _pool
    from concurrent.futures import ThreadPoolExecutor

    if _pool is None:
        _pool = ThreadPoolExecutor(max_workers=6, thread_name_prefix="qx-db")
    futures = [_pool.submit(call) for call in calls]
    return [f.result() for f in futures]
