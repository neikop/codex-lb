## ADDED Requirements

### Requirement: Account identity follows current session access
When account identity visibility changes, the frontend SHALL discard cached account lists, overview data and request logs from the previous visibility level and refetch active views.

#### Scenario: Admin signs in after browsing as a guest
- **WHEN** a guest with cached masked accounts signs in with account write permission
- **THEN** the open view retrieves the admin account identities without waiting for a reload or polling interval.
