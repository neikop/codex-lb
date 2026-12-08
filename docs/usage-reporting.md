# Usage Reporting

codex-lb records the token counts reported in the terminal Responses API event. It does not retokenize prompts or responses, and it does not estimate hidden reasoning usage.

For direct Codex traffic over HTTP or WebSocket, the reported buckets have these relationships:

- `input_tokens` includes the full input count; cached input is reported as a subset.
- `output_tokens` includes all generated output, including reasoning tokens.
- `reasoning_tokens` is the reported reasoning subset of `output_tokens`.
- Total tokens are `input_tokens + output_tokens`. Do not add cached input or reasoning tokens again.

## Dashboard

On **Accounts**, select **Quota alerts** and grant browser notification permission to receive a desktop alert when total remaining 5h or weekly quota crosses a milestone from 10% to 90% in either direction. Once enabled on HTTPS or localhost, Web Push works with the Accounts tab closed. The Codex LB service must remain running and be able to reach the browser’s push provider. Notifications include both windows, showing the previous and current percentages for changes, even after the dashboard session expires. Opening Accounts or registering a new subscription requires dashboard access. Turn off the checkbox to unsubscribe that browser. [Quota presentation specification](../openspec/specs/account-quota-presentation/spec.md)

For a personal Telegram copy of quota alerts, pipe a JSON object containing the bot `token` and a positive private `chat_id` to `python -m app.modules.quota_push.telegram` inside the service container. Start a DM with the bot first. The command stores the configuration encrypted in the service data directory. The monitor sends one message per sampled milestone change regardless of browser subscriptions. The first sample is silent. Remove `quota-telegram.enc` to stop Telegram delivery.


The **Request Logs** token cell shows total tokens, with reported cached-input and reasoning counts underneath. Open **Details** to see the exact reported reasoning count and its relationship to output tokens.

The **Reports** page shows the reported reasoning total for the selected date range and filters. Its coverage count states how many requests supplied a reasoning value. The daily breakdown and CSV export include the same reasoning field.

## Missing Usage

A reported zero remains `0`. A missing value remains unknown and appears as `—` in the daily report or is omitted from request details. codex-lb does not turn missing usage into zero.

Reasoning usage may be missing when the upstream terminal event does not include it, when a stream ends before that event arrives, or for older request-log rows. The dashboard does not backfill those rows. Custom OpenAI-compatible model sources do not currently feed reasoning details into this reporting path.

## Pricing and Missing Costs

codex-lb refreshes OpenAI text-token pricing hourly from models.dev. Compatible LiteLLM data supplies missing tier rates and additional models. Price lookups use the in-memory catalog; an upstream outage falls back to the last successful disk cache and bundled pricing snapshot. These amounts use API-equivalent token prices, not ChatGPT subscription credit multipliers.

When a model's price becomes available, retained subscription requests with missing costs are repaired automatically in small batches. Their dashboard, report, account, and API-key usage aggregates are corrected in the same transaction. Existing costs, including zero, and API-key limit counters are preserved. Requests whose raw logs have already been deleted by retention cannot be reconstructed.

The Codex client-version fallback is also retained across restarts. Bundled prices and the stable Codex version are maintained by a daily update workflow that opens a reviewable PR. Operators do not need an extra API key or configuration setting.

*Spec: [upstream-metadata](https://github.com/Soju06/codex-lb/tree/main/openspec/specs/upstream-metadata)*

---

*Spec: [frontend-architecture](https://github.com/Soju06/codex-lb/tree/main/openspec/specs/frontend-architecture)*

## Filtering accounts and sorting quota

Use the plan picker on the Accounts page to narrow the list to a subscription plan. You can combine it with search and the status filter. The browser remembers your last sort selection.

On the Accounts page, use the sort selector to order accounts by status or by remaining 5-hour, weekly, or monthly quota, in either direction. Unknown quota values stay last. Zero means a known exhausted quota. Sorting only affects the displayed list. The default remains **Most reset credits**.

Spec: [frontend-architecture](https://github.com/Soju06/codex-lb/tree/main/openspec/specs/frontend-architecture).
