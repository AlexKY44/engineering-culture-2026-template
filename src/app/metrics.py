from collections import Counter
from math import ceil
from threading import Lock

status_codes: Counter[int] = Counter()
durations: list[float] = []
lock = Lock()


def record_request(status: int, duration_ms: float) -> None:
    with lock:
        status_codes[status] += 1
        durations.append(duration_ms)


def get_metrics() -> dict[str, object]:
    with lock:
        ordered = sorted(durations)
        p95 = 0.0

        if ordered:
            index = ceil(len(ordered) * 0.95) - 1
            p95 = ordered[index]

        return {
            "requests_total": sum(status_codes.values()),
            "errors_total": sum(count for status, count in status_codes.items() if status >= 500),
            "status_codes": {str(status): count for status, count in sorted(status_codes.items())},
            "duration_ms_p95": round(p95, 2),
        }
