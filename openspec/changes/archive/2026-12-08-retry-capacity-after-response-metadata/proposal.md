## Why

A native Codex HTTP bridge turn received response.created, response.in_progress and a response.metadata envelope before an explicit upstream capacity refusal. Counting the informational envelope as a third lifecycle event prevented automatic failover.

## What Changes

Recognize the observed metadata-only prelude when classifying an explicit capacity failure. Preserve normal downstream delivery, replay eligibility and account ownership checks.
