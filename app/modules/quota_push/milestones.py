import json

type Totals = tuple[float | None, float | None]


def notification(before: Totals, after: Totals) -> str | None:
    windows = {"5h": (before[0], after[0]), "Weekly": (before[1], after[1])}
    for previous, current in windows.values():
        if previous is None or current is None:
            continue
        if any(previous < mark <= current or current <= mark < previous for mark in range(10, 100, 10)):
            return json.dumps(windows)
    return None
