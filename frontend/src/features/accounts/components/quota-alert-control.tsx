import { Loader2 } from "lucide-react";
import { useTranslation } from "react-i18next";

import { buttonVariants } from "@/components/ui/button-variants";
import { Checkbox } from "@/components/ui/checkbox";
import { cn } from "@/lib/utils";
import { useQuotaNotifications } from "@/features/accounts/hooks/use-quota-notifications";

export function QuotaAlertControl() {
  const { notify, busy, changeNotify } = useQuotaNotifications();
  const { t } = useTranslation();
  return (
    <label
      className={cn(buttonVariants({ variant: "outline", size: "sm" }), "cursor-pointer px-2 text-muted-foreground has-[:disabled]:cursor-wait whitespace-nowrap")}
      title={t("accounts.page.notifyQuota")}
    >
      <span className="relative grid size-4 shrink-0 place-items-center">
        <Checkbox
          aria-labelledby="quota-alert-caption"
          aria-busy={busy}
          className="disabled:opacity-0"
          disabled={busy}
          checked={notify}
          onCheckedChange={(checked) => changeNotify(checked === true)}
        />
        {busy && (
          <span role="status" className="pointer-events-none absolute inset-0">
            <Loader2 aria-hidden="true" className="size-4 animate-spin" />
            <span className="sr-only">{t("common.loading")}</span>
          </span>
        )}
      </span>
      <span id="quota-alert-caption">{t("accounts.page.shortQuotaAlerts")}</span>
    </label>
  );
}
