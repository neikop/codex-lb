import { useTranslation } from "react-i18next";
import { useQuotaNotifications } from "@/features/accounts/hooks/use-quota-notifications";

import { Checkbox } from "@/components/ui/checkbox";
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
    <div className="flex items-baseline gap-2">
      <dt>{label}</dt>
      <dd className="flex items-baseline gap-1.5 font-semibold tabular-nums">
        {total === null ? "--" : `${Number((total / 100).toFixed(2))}/${accounts.length}`}
        {percent !== null && (
          <span className={quotaTextColor(percent)}>{formatPercentNullable(percent, 1)}</span>
        )}
      </dd>
    </div>
  );
}

export function AccountQuotaTotals({ accounts }: { accounts: AccountSummary[] }) {
  const { notify, busy, changeNotify } = useQuotaNotifications();
  const { t } = useTranslation();
  return (
    <div role="group" aria-label={t("accounts.page.totalRemaining")}>
      <p className="text-xs text-muted-foreground">{t("accounts.page.totalRemaining")}</p>
      <dl className="mt-1 flex gap-5 text-sm">
        <QuotaTotal accounts={accounts} field="primaryRemainingPercent" label="5h" />
        <QuotaTotal accounts={accounts} field="secondaryRemainingPercent" label={t("common.quota.weekly")} />
      </dl>
      <label className="mt-2 flex cursor-pointer items-center gap-2 text-xs">
        <Checkbox disabled={busy} checked={notify} onCheckedChange={(checked) => changeNotify(checked === true)} />
        {t("accounts.page.notifyQuota")}
      </label>
    </div>
  );
}
