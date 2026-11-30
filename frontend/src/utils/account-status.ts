export type DashboardAccountStatus = "active" | "paused" | "limited" | "exceeded" | "reauth" | "deactivated";

const HIGH_QUOTA_PERCENT = 70;
const MEDIUM_QUOTA_PERCENT = 30;

export function quotaTextColor(percent: number): string {
  if (percent >= HIGH_QUOTA_PERCENT) return "text-emerald-700 dark:text-emerald-400";
  if (percent >= MEDIUM_QUOTA_PERCENT) return "text-amber-700 dark:text-amber-400";
  return "text-red-700 dark:text-red-400";
}

export function quotaBarColor(percent: number): string {
  if (percent >= HIGH_QUOTA_PERCENT) return "bg-emerald-500";
  if (percent >= MEDIUM_QUOTA_PERCENT) return "bg-amber-500";
  return "bg-red-500";
}

export function quotaBarTrack(percent: number): string {
  if (percent >= HIGH_QUOTA_PERCENT) return "bg-emerald-500/15";
  if (percent >= MEDIUM_QUOTA_PERCENT) return "bg-amber-500/15";
  return "bg-red-500/15";
}

export function normalizeStatus(status: string): DashboardAccountStatus {
  if (status === "paused") {
    return "paused";
  }
  if (status === "rate_limited") {
    return "limited";
  }
  if (status === "quota_exceeded") {
    return "exceeded";
  }
  if (status === "reauth_required") {
    return "reauth";
  }
  if (status === "deactivated") {
    return "deactivated";
  }
  return "active";
}

function isHardBlockedStatus(status: string): boolean {
  const normalized = normalizeStatus(status);
  return normalized === "paused" || normalized === "reauth" || normalized === "deactivated";
}

export function isAccountAssignmentSelectable(status: string): boolean {
  return !isHardBlockedStatus(status);
}

export function isSingleAccountRoutingSelectable(status: string): boolean {
  return !isHardBlockedStatus(status);
}
