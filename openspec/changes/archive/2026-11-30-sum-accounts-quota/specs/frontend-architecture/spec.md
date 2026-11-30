## ADDED Requirements

### Requirement: Accounts header quota totals
The Accounts header SHALL sum all known remaining percentages independently for the five-hour and weekly windows across the full account list. Totals MAY exceed 100%. A window with no reported values SHALL display an unavailable value.

#### Scenario: Totals span multiple accounts
- **WHEN** two accounts report 20% and 50% remaining in the five-hour window
- **THEN** the header displays 70% for that window in both list layouts.
