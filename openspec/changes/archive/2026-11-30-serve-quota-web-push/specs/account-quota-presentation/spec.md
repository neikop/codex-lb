## MODIFIED Requirements

### Requirement: Accounts quota milestone notifications

The Accounts page SHALL offer opt-in desktop alerts. The service SHALL monitor total remaining 5h and weekly quota after the page closes and send one alert per window reaching or passing any 10% milestone from 10% through 90% in either direction. The first observation SHALL establish a silent baseline. Disabling alerts SHALL unsubscribe that browser.

#### Scenario: Closed Accounts tab
- **GIVEN** the browser has registered for alerts
- **WHEN** a background quota observation decreases from 94% to 78% after the tab closes
- **THEN** the service sends one 5h quota notification and an unchanged sample sends none

#### Scenario: Quota falls across multiple thresholds
- **WHEN** a 5h observation drops from 94% to 78%
- **THEN** one alert shows the previous and current percentages

#### Scenario: Accounts is open in the background
- **WHEN** the user leaves Accounts open in a background tab
- **THEN** server-side monitoring continues and the tab does not emit duplicate alerts

#### Scenario: Weekly quota recovers
- **WHEN** weekly quota increases from 15% to 90%
- **THEN** the browser receives one weekly recovery alert
