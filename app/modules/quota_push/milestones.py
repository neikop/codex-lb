import json

type Totals = tuple[float | None, float | None]


def notification(before: Totals, after: Totals) -> str | None:
    changes = {}
    for window, previous, current in zip(("5h", "Weekly"), before, after, strict=True):
        if previous is None or current is None:
            continue
        if any(previous < mark <= current or current <= mark < previous for mark in range(10, 100, 10)):
            changes[window] = [previous, current]
    return json.dumps(changes) if changes else None
