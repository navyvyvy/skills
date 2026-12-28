const WEEK_MS = 604800000;

/** Time left before the late fee is added. */
export function feeCountdown(due: number, now: number): number {
  return Math.max(0, due + WEEK_MS - now);
}
