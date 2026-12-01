## MODIFIED Requirements

### Requirement: Quota alert checkbox interaction
The full desktop alert box, including its caption, SHALL toggle the checkbox. The read-only remaining quota summary SHALL occupy a separate area to its right. The checkbox SHALL retain its accessible name and keyboard interaction. While a change is pending the control SHALL indicate loading and prevent another toggle.

#### Scenario: Enable alerts
- **WHEN** the user clicks the alert caption
- **THEN** the subscription change starts once and loading feedback remains visible until it finishes
