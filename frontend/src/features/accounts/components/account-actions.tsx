import {
  Activity,
  Download,
  Pause,
  Play,
  RefreshCw,
  RotateCcw,
  Route,
  ShieldCheck,
  Trash2,
  Zap,
} from "lucide-react";
import { useTranslation } from "react-i18next";

import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { usePermission } from "@/features/auth/hooks/use-auth";
import type {
  AccountRoutingPolicy,
  AccountSummary,
} from "@/features/accounts/schemas";
import { formatSingleUnitRemaining } from "@/utils/formatters";

export type SharedAccountActionsProps = {
  account: AccountSummary;
  busy: boolean;
  readOnly?: boolean;
  onPause: (accountId: string) => void;
  onResume: (accountId: string) => void;
  onDelete: (accountId: string) => void;
  onReauth: () => void;
  onResetCredit: (accountId: string) => void;
  showResetCreditExpiryBadge?: boolean;
  onRoutingPolicyChange: (
    accountId: string,
    routingPolicy: AccountRoutingPolicy,
  ) => void;
};

export type AccountActionsProps = SharedAccountActionsProps & (
  | { compact: true }
  | {
      compact?: false;
      onProbe: (accountId: string) => void;
      onExportAuth: (accountId: string) => void;
      onSecurityWorkAuthorizedChange: (accountId: string, enabled: boolean) => void;
      onLimitWarmupChange: (accountId: string, enabled: boolean) => void;
    }
);

export function AccountActions(props: AccountActionsProps) {
  const {
    account,
    busy,
    readOnly = false,
    onPause,
    onResume,
    onDelete,
    onReauth,
    onResetCredit,
    showResetCreditExpiryBadge = true,
    onRoutingPolicyChange,
  } = props;
  const { t } = useTranslation();
  // Credential export is its own permission (`accounts:export`), not part of account writes.
  const canExport = usePermission("accounts:export");
  const showOperatorRecoveryAction =
    account.status === "reauth_required" || account.status === "deactivated";
  // A deactivated account can be returned to active directly: the reactivate
  // endpoint clears the deactivation reason and only refuses
  // `reauth_required`, where the stored refresh token really is unusable.
  const canResume = account.status === "paused" || account.status === "deactivated";
  const probeDisabled =
    busy || readOnly || account.status === "paused" || showOperatorRecoveryAction;
  const resetCountdown = showResetCreditExpiryBadge && account.resetCreditNearestExpiresAt
    ? formatSingleUnitRemaining(account.resetCreditNearestExpiresAt)
    : null;
  const availableResetCredits = account.availableResetCredits ?? 0;
  const hasResetCredits = availableResetCredits > 0;
  const resetCreditDisabled =
    busy ||
    readOnly ||
    account.status === "paused" ||
    showOperatorRecoveryAction;

  return (
    <div className={props.compact ? "mt-2 space-y-3 pt-2" : "space-y-3 border-t pt-4"}>
      {!showOperatorRecoveryAction ? (
        <div className="flex flex-col gap-2 rounded-md border bg-muted/30 p-3 sm:flex-row sm:items-center sm:gap-3">
          <div className="flex min-w-0 items-center gap-2 text-sm font-medium sm:min-w-36">
            <Route className="h-4 w-4 text-muted-foreground" />
            {t("accounts.actions.routingPolicy")}
          </div>
          <Select
            value={account.routingPolicy ?? "normal"}
            onValueChange={(value) =>
              onRoutingPolicyChange(
                account.accountId,
                value as AccountRoutingPolicy,
              )
            }
            disabled={busy || readOnly}
          >
            <SelectTrigger
              aria-label={t("accounts.actions.routingPolicy")}
              size="sm"
              className="h-8 w-full min-w-0 text-xs sm:min-w-32 sm:flex-1"
            >
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="burn_first">{t("common.routingPolicies.burnFirst")}</SelectItem>
              <SelectItem value="normal">{t("common.routingPolicies.normal")}</SelectItem>
              <SelectItem value="preserve">{t("common.routingPolicies.preserve")}</SelectItem>
            </SelectContent>
          </Select>
        </div>
      ) : null}

      {!props.compact && (
        <label
          htmlFor={`security-work-authorized-${account.accountId}`}
          className="flex min-w-0 items-center justify-between gap-3 rounded-md border px-3 py-2"
        >
          <span className="flex min-w-0 items-center gap-2 text-xs font-medium">
            <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
            <span className="truncate">{t("accounts.actions.trustedAccess")}</span>
          </span>
          <Switch
            id={`security-work-authorized-${account.accountId}`}
            className="shrink-0"
            checked={account.securityWorkAuthorized ?? false}
            disabled={busy || readOnly}
            onCheckedChange={(checked) =>
              props.onSecurityWorkAuthorizedChange(account.accountId, checked)
            }
          />
        </label>
      )}

      <div className="flex flex-wrap gap-2">
        {canResume ? (
          <Button
            type="button"
            size="sm"
            className="h-8 gap-1.5 text-xs"
            onClick={() => onResume(account.accountId)}
            disabled={busy || readOnly}
          >
            <Play className="h-3.5 w-3.5" />
            {t("common.actions.resume")}
          </Button>
        ) : showOperatorRecoveryAction ? null : (
          <Button
            type="button"
            size="sm"
            variant="outline"
            className="h-8 gap-1.5 text-xs"
            onClick={() => onPause(account.accountId)}
            disabled={busy || readOnly}
          >
            <Pause className="h-3.5 w-3.5" />
            {t("common.actions.pause")}
          </Button>
        )}

        {(props.compact || showOperatorRecoveryAction) ? (
          <Button
            type="button"
            size="sm"
            variant={showOperatorRecoveryAction ? "destructive" : "outline"}
            className="h-8 gap-1.5 text-xs"
            onClick={onReauth}
            disabled={busy || readOnly}
          >
            <RefreshCw className="h-3.5 w-3.5" />
            {t("common.actions.reauthenticate")}
          </Button>
        ) : null}

        {!props.compact && (
          <>
            <Button
              type="button"
              size="sm"
              variant="outline"
              className="h-8 gap-1.5 text-xs"
              onClick={() => props.onProbe(account.accountId)}
              disabled={probeDisabled}
            >
              <Activity className="h-3.5 w-3.5" />
              {t("accounts.actions.forceProbe")}
            </Button>

            <Button
              type="button"
              size="sm"
              variant="outline"
              className="h-8 gap-1.5 text-xs"
              onClick={() =>
                props.onLimitWarmupChange(account.accountId, !account.limitWarmupEnabled)
              }
              disabled={busy || readOnly}
            >
              <Zap className="h-3.5 w-3.5" />
              {account.limitWarmupEnabled ? t("accounts.actions.disableWarmup") : t("accounts.actions.enableWarmup")}
            </Button>

            {canExport ? (
              <Button
                type="button"
                size="sm"
                variant="outline"
                className="h-8 gap-1.5 text-xs"
                onClick={() => props.onExportAuth(account.accountId)}
                disabled={busy || readOnly}
              >
                <Download className="h-3.5 w-3.5" />
                {t("common.actions.export")}
              </Button>
            ) : null}
          </>
        )}

        {(hasResetCredits || props.compact) ? (
          <Button
            type="button"
            size="sm"
            variant="outline"
            className="relative h-8 gap-1.5 pr-8 text-xs"
            onClick={() => onResetCredit(account.accountId)}
            disabled={resetCreditDisabled || !hasResetCredits}
          >
            <RotateCcw className="h-3.5 w-3.5" />
            {hasResetCredits ? t("accounts.actions.resetWithCount", { count: availableResetCredits }) : t("common.actions.reset")}
            {resetCountdown ? (
              <span
                aria-hidden="true"
                className={[
                  "pointer-events-none absolute -top-1 right-1 text-[10px] tabular-nums",
                  resetCountdown.expiringSoon
                    ? "text-destructive"
                    : "text-muted-foreground",
                ].join(" ")}
              >
                {resetCountdown.label}
              </span>
            ) : null}
          </Button>
        ) : null}

        <Button
          type="button"
          size="sm"
          variant="outline"
          className="h-8 gap-1.5 border-destructive/50 text-xs text-destructive hover:bg-destructive/10 hover:text-destructive dark:border-destructive/50 dark:hover:bg-destructive/10"
          onClick={() => onDelete(account.accountId)}
          disabled={busy || readOnly}
        >
          <Trash2 className="h-3.5 w-3.5" />
          {t("common.actions.delete")}
        </Button>
      </div>
    </div>
  );
}
