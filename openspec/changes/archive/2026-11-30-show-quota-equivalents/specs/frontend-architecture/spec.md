## MODIFIED Requirements

### Requirement: Accounts header quota totals
For each five-hour and weekly window, the Accounts header SHALL divide the sum of reported remaining percentages by 100 to show full-account equivalents alongside the total account count. It SHALL color the percentage of the complete pool green from 70%, amber from 30%, and red below 30%. A window with no reported values SHALL display an unavailable value.

#### Scenario: Totals span multiple accounts
- **WHEN** ten accounts together report 300% remaining for a window
- **THEN** both layouts show ×3/10 and 30% for that window.
