## ADDED Requirements

### Requirement: Browser reauthentication identifies the target account
The Accounts dashboard SHALL expose the browser authorization link with a login_hint query parameter containing the reauthentication target email when available. Display, copy and navigation SHALL use the same URL.

#### Scenario: Reauthenticate an account
- **WHEN** an operator starts browser reauthentication for an account with an email
- **THEN** the link includes its email and preserves the OAuth flow parameters

#### Scenario: Add an account
- **WHEN** an operator starts browser authorization without a target account
- **THEN** the dashboard uses the provider URL unchanged
