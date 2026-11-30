## ADDED Requirements

### Requirement: Preserve accounts keep standard quota floors

Canonical selection MUST apply the configured standard-quota floors to accounts whose effective routing policy is `preserve`.

#### Scenario: Primary floor blocks preserve account

- **GIVEN** a preserve account has 8% or less remaining in its primary 5h window
- **WHEN** standard-quota traffic selects an account
- **THEN** the preserve account is excluded from the candidate pool

#### Scenario: Weekly floor blocks preserve account

- **GIVEN** a preserve account has 2% or less remaining in its secondary weekly window
- **WHEN** standard-quota traffic selects an account
- **THEN** the preserve account is excluded from the candidate pool

#### Scenario: Preserve account above floors remains eligible

- **GIVEN** a preserve account has more than 8% primary quota and more than 2% weekly quota remaining
- **WHEN** standard-quota traffic selects an account
- **THEN** the floor rule does not exclude the preserve account

#### Scenario: Unknown usage does not invent a block

- **GIVEN** a preserve account has no known value for one quota window
- **WHEN** standard-quota traffic selects an account
- **THEN** the unknown window alone does not exclude the preserve account

#### Scenario: Additional quota bypass keeps preserve account eligible

- **GIVEN** a preserve account is below a standard quota floor
- **AND** the request explicitly bypasses standard quota for an additional quota
- **WHEN** the additional-quota pool selects an account
- **THEN** standard quota floors do not exclude the account
