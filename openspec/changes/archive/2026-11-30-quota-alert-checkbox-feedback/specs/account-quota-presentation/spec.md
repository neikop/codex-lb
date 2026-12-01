## ADDED Requirements

### Requirement: Quota alert checkbox interaction
Only the checkbox SHALL toggle desktop quota alerts. Its caption SHALL provide its accessible name. While a subscription change is pending the control SHALL show visible loading feedback and prevent another toggle.

#### Scenario: Enable alerts
- **WHEN** the user clicks the caption
- **THEN** the preference stays unchanged
- **WHEN** the user activates the checkbox
- **THEN** loading feedback remains visible until the operation finishes
