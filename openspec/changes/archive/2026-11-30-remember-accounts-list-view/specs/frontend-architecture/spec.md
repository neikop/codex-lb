## ADDED Requirements

### Requirement: Accounts list layout preference
The Accounts page SHALL remember the most recently chosen expanded or collapsed layout across reloads and sign-ins in the same browser profile and origin. It SHALL initially use the collapsed layout when no saved preference exists.

#### Scenario: Return to Accounts
- **WHEN** the operator expands the list and returns after reloading or signing in again
- **THEN** the list opens expanded until the operator selects the detail layout.
