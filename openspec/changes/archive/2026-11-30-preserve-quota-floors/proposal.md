## Why

Preserve accounts can currently be selected for foreground traffic after their standard quota becomes nearly exhausted.

## What Changes

Treat a preserve account as unavailable when its known primary 5h quota is at or below 8% remaining or its known weekly quota is at or below 2% remaining. Keep standard-quota bypasses for additional-quota traffic unchanged.

## Impact

Foreground and opportunistic account selection in the canonical balancer.
