The live instance records overload failures concentrated on some accounts while siblings succeed. Existing route tests explicitly reject native sequenced capacity failures after the lifecycle prelude. This change retains a one-shot replay budget and all ownership guards, but recognizes an explicit output-free capacity terminal as sufficient evidence to retry despite the prelude sequence watermark. Only this path renumbers the replacement generation; transport-close and no-generation prewarm behavior retain their existing contracts. Hard session ownership can still require retrying the same account.


## Verification

- Full direct WebSocket integration module: 169 passed before the final test-only expansions; final affected subset: 39 passed (including six additional cases for created-only and turn-state ownership).
- Related proxy unit selection: 165 passed. One unrelated HTTP normalization test was excluded after reproducing its failure on unchanged HEAD as well as the patch; its mocked HTTP session is never called in this environment. A startup-probe test with a 100ms deadline timed out during concurrent checks and passed on the final isolated run.
- HTTP bridge accepted/capacity regressions: 57 passed.
- New sequenced-capacity and pre-created exclusion regressions fail against the original source and pass with the patch. The two-account route fixture now supplies ORM Account objects so account-health writes are exercised without a SimpleNamespace clone failure.
- Ruff lint/format, scoped ty checks and OpenSpec validation passed (66 main specs).
- Verification uses an isolated Docker test image with frozen development dependencies. The running LB container and its credentials/data were not modified. No live upstream or desktop-client retry was exercised.
