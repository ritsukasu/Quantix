"""Small load test: many concurrent clients hit the backend (login page + websocket-free HTTP).

    python scripts/loadtest.py http://localhost:3000 --clients 50 --seconds 15
"""

import argparse
import asyncio
import statistics
import time
import urllib.request


async def worker(url, stop, times, errors):
    loop = asyncio.get_running_loop()
    while time.time() < stop:
        t = time.perf_counter()
        try:
            await loop.run_in_executor(None, lambda: urllib.request.urlopen(url, timeout=10).read())
            times.append((time.perf_counter() - t) * 1000)
        except Exception:
            errors.append(1)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?", default="http://localhost:3000/shop")
    ap.add_argument("--clients", type=int, default=50)
    ap.add_argument("--seconds", type=int, default=15)
    a = ap.parse_args()
    times, errors = [], []
    stop = time.time() + a.seconds
    await asyncio.gather(*(worker(a.url, stop, times, errors) for _ in range(a.clients)))
    times.sort()
    n = len(times)
    print(f"{a.clients} clients, {a.seconds}s: {n} ok, {len(errors)} failed, {n / a.seconds:.0f} req/s")
    if n:
        print(f"median {statistics.median(times):.0f} ms, p95 {times[int(n * .95) - 1]:.0f} ms, max {times[-1]:.0f} ms")


asyncio.run(main())
