## Why

An unsuccessful alternate-account lookup hides the original capacity refusal. A sequenced WebSocket metadata frame can also be mistaken for response.in_progress.

## What Changes

Preserve the native capacity terminal when no alternate is available and check the exact direct WebSocket prelude before replay.

## Impact

Affects accepted native HTTP bridge requests and sequenced direct Responses WebSockets.
