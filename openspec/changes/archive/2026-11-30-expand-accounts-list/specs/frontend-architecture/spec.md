## ADDED Requirements

### Requirement: Expanded Accounts list
The Accounts page SHALL allow operators to expand and collapse its list while retaining search, filter, sort and selection. The expanded list SHALL display account label, email, plan, stored creation date and remaining five-hour and weekly quotas, respecting identity privacy and representing unavailable quotas as unknown. The accounts summary API SHALL expose the stored creation timestamp as `createdAt`.

#### Scenario: Manage an account from the list
- **WHEN** an operator expands the list and uses pause or resume, routing policy, reset credit, deletion or reauthentication on a displayed account
- **THEN** the operation MUST target that account with existing permission, status and confirmation safeguards
- **AND** reauthentication MUST use the targeted account's login hint.
