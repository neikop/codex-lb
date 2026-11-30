## ADDED Requirements

### Requirement: Accounts quota milestone notifications

The Accounts page SHALL provide a checkbox, off by default, to send desktop alerts with browser permission when the displayed total remaining 5h or weekly quota reaches or crosses a multiple of ten percent from 10% through 90% in either direction. Each alert SHALL identify the window, direction, and current remaining quota. The first observation SHALL establish a baseline silently. The dashboard SHALL remember the checkbox preference in browser storage when available.

#### Scenario: Quota falls across multiple thresholds

- **GIVEN** alerts are enabled and remaining 5h quota is 94%
- **WHEN** the next observation reports 78%
- **THEN** a single decrease notification reports 78% remaining
- **AND** observing 78% again emits no notification

#### Scenario: Accounts is open in the background

- **GIVEN** the user has enabled alerts and granted desktop notification permission
- **WHEN** the Accounts tab is in the background
- **THEN** the account list continues polling for threshold crossings

#### Scenario: Weekly quota recovers

- **GIVEN** alerts are enabled and weekly quota is 15%
- **WHEN** the next observation reports 90%
- **THEN** a weekly recovery notification reports 90% remaining
