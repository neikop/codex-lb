import { useTranslation } from "react-i18next";

import type { AccountSummary } from "@/features/accounts/schemas";
import { quotaTextColor } from "@/utils/account-status";
import { formatPercentNullable } from "@/utils/formatters";

function QuotaTotal({ accounts, field, label }: {
  accounts: AccountSummary[];
  field: "primaryRemainingPercent" | "secondaryRemainingPercent";
  label: string;
}) {
  let total: number | null = null;
  for (const account of accounts) {
    const remaining = account.usage?.[field];
    if (remaining != null) total = (total ?? 0) + remaining;
  }
  const percent = total === null ? null : total / accounts.length;
  return (
    <div className="flex items-baseline gap-1.5 whitespace-nowrap">
      <dt className="text-sm font-semibold text-foreground">{label}</dt>
      <dd className="flex items-baseline gap-1 tabular-nums">
        <span className={`text-sm font-semibold leading-4 tracking-tight ${percent === null ? "text-muted-foreground" : quotaTextColor(percent)}`}>
          {formatPercentNullable(percent, 1)}
        </span>
        {total !== null && (
          <span className="text-xs text-muted-foreground">
            {Number((total / 100).toFixed(2))}/{accounts.length}
          </span>
        )}
      </dd>
    </div>
  );
}

export function AccountQuotaTotals({ accounts }: { accounts: AccountSummary[] }) {
  const { t } = useTranslation();
  return (
    <div role="group" aria-label={t("accounts.page.totalRemaining")}>
      <dl className="flex items-baseline gap-3 sm:gap-4">
        <QuotaTotal accounts={accounts} field="primaryRemainingPercent" label="5h" />
        <QuotaTotal accounts={accounts} field="secondaryRemainingPercent" label={t("common.quota.weekly")} />
      </dl>
    </div>
  );
}
