## ADDED Requirements

### Requirement: Capacity fallback preserves upstream refusal
The native Codex HTTP bridge SHALL forward the original capacity terminal, including its retry hint, when a long-delay replay selects no alternate account.

#### Scenario: No eligible alternate
- **WHEN** a portable accepted thread receives an output-free overload with a long retry hint and no alternate account is eligible
- **THEN** the client receives the original capacity error under the accepted response ID.

#### Scenario: Sequenced metadata on a direct WebSocket
- **WHEN** a direct WebSocket forwards sequenced response.created and response.metadata before the capacity terminal
- **THEN** the proxy forwards the terminal without replaying the request.
