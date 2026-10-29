# Retry output-free sequenced capacity failures

## Why
Native Codex WebSocket lifecycle events carry sequence numbers. The blanket sequence guard forwards capacity failures even after only response.created / response.in_progress, so available sibling accounts cannot recover the turn.

## What Changes
- Permit the existing one-shot accepted replay for explicit output-free capacity terminals after a sequenced lifecycle prelude.
- Suppress duplicate lifecycle events and number replacement events continuously after the last successfully delivered event, preserving the client-visible response id.
- Exclude a failed account for safe pre-created capacity retries as well as accepted retries; preserve hard ownership, file pins and anchored replay requirements.
- Keep ambiguous transport closes, quota errors, output-producing turns and exhausted retries fail-closed.

## Impact
Direct Responses WebSocket routing and the responses-api-compat contract. No configuration, database or deployment changes.
