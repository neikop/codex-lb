## ADDED Requirements

### Requirement: Capacity recovery after informational response metadata

For an accepted HTTP bridge response, a matching response.metadata event containing only moderation metadata SHALL remain visible and SHALL NOT by itself disqualify the turn from the existing output-free capacity replay. Account ownership, tool state, replay budget and output checks SHALL continue to apply. Transport disconnects SHALL retain their existing replay rules.

#### Scenario: Portable response rejected after metadata

- **WHEN** a portable request receives response.created, response.in_progress, informational response metadata and an explicit capacity refusal before any model output
- **THEN** the bridge SHALL retry using the existing account failover path and preserve one client response lifecycle.
