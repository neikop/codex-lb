## MODIFIED Requirements

### Requirement: Native Codex trace UUIDs on portable retries

The proxy SHALL accept canonical UUID strings in the session_id, thread_id, turn_id and root_turn_id fields of client_metadata when checking fresh requests for cross-account replay. All other metadata and ownership checks SHALL still apply.

#### Scenario: Capacity rejection with a tool result in context

- **WHEN** an eligible request carries native trace UUIDs, a tool call and its result, and its account returns an output-free capacity error with a retry hint of at least 60 seconds
- **THEN** the HTTP bridge SHALL replay the full request on an eligible alternate account under the same model and preserve one downstream response lifecycle.

#### Scenario: Native thread locality on a long capacity wait

- **WHEN** an accepted, self-contained native thread request without an operation or owner pin receives an explicit overload delay of at least 60 seconds
- **THEN** replacement selection SHALL exclude the refusing account and each previously tried account, resolve the thread's legacy owner normally and stop if no eligible alternate can be selected.

#### Scenario: Two consecutive output-free refusals
- **WHEN** an eligible alternate also reports overload before producing output
- **THEN** the bridge SHALL attempt at most one more eligible account within the original deadline, prioritizing healthy accounts and remaining quota within the eligible routing tier.
- **AND** the client SHALL see one response lifecycle and the last refusal if the attempts are exhausted.
