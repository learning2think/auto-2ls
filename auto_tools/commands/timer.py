from __future__ import annotations

import time


def run_timer(args) -> int:
    total_seconds = max(1, int(args.minutes * 60))
    end_time = time.monotonic() + total_seconds

    while True:
        remaining = int(end_time - time.monotonic())
        if remaining <= 0:
            break
        minutes, seconds = divmod(remaining, 60)
        print(f"\r{minutes:02d}:{seconds:02d}", end="", flush=True)
        time.sleep(min(1, remaining))

    print(f"\r[OK] {args.message}")
    print("\a", end="")
    return 0
