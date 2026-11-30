## ADDED Requirements

### Requirement: Quota delivery survives ordinary dashboard session expiry

An authorized browser subscription SHALL receive the quota windows and percentages inside the encrypted Web Push payload. Display SHALL work after normal dashboard session expiry without contacting the dashboard. Registration SHALL still require dashboard access.

#### Scenario: Desktop alert after session expiry
- **GIVEN** an authorized browser subscribed before its dashboard cookie expired
- **WHEN** a monitored quota falls from 94% to 78%
- **THEN** the service worker displays both values directly from the push message
