## ADDED Requirements

### Requirement: Each quota notification includes both windows
Desktop and Telegram quota notifications SHALL report both the 5h and weekly windows whenever either crosses a milestone. Unknown percentages SHALL be shown as unavailable.

#### Scenario: Only weekly quota crosses a milestone
- **WHEN** weekly remaining quota recovers from 12% to 90% while 5h remains at 94%
- **THEN** the alert shows both the weekly recovery and the 94% remaining in the 5h window
