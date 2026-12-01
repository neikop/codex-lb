## ADDED Requirements

### Requirement: Personal Telegram quota alerts
When an operator configures a Telegram DM, the quota monitor SHALL report remaining quota crossings for the 5h and weekly windows to that destination, independently of desktop registration and delivery. The service SHALL establish its initial baseline silently and retain the last observed totals across restarts.

#### Scenario: Multiple desktop subscriptions
- **WHEN** several browsers are registered and both windows cross thresholds in one sample
- **THEN** the operator receives one Telegram message identifying both changes

#### Scenario: No desktop subscription
- **WHEN** no browser is registered and a quota milestone is reached
- **THEN** the configured operator still receives the Telegram alert
