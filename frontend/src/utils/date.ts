const isoDateFormatter = new Intl.DateTimeFormat("en-CA");

export function getMonday(d: Date): Date {
  const date = new Date(d);
  const day = date.getDay();
  const diff = date.getDate() - day + (day === 0 ? -6 : 1);
  date.setDate(diff);
  date.setHours(0, 0, 0, 0);
  return date;
}

export function addDays(d: Date, days: number): Date {
  const result = new Date(d);
  result.setDate(result.getDate() + days);
  return result;
}

export function formatISODate(d: Date): string {
  return isoDateFormatter.format(d);
}

export function buildTimestampUpdate(iso: string, status: string | null | undefined) {
  return {
    planned_date: iso,
    ...(status ? { status: status as any } : {}),
    ...(status === "completed" ? { actual_date: iso } : {}),
  };
}

export function buildDayShiftUpdate(
  baseDate: string | null | undefined,
  status: string | null | undefined,
  delta: -1 | 1
) {
  const shifted = addDays(baseDate ? new Date(baseDate) : new Date(), delta);
  return buildTimestampUpdate(`${formatISODate(shifted)}T09:00:00Z`, status);
}

export function formatDateLabel(d: Date, withWeekday = false): string {
  return d.toLocaleDateString("en-US", {
    ...(withWeekday ? { weekday: "short" } : {}),
    month: "short",
    day: "numeric",
  });
}

export function isSameDay(d1: Date, d2: Date): boolean {
  return (
    d1.getFullYear() === d2.getFullYear() &&
    d1.getMonth() === d2.getMonth() &&
    d1.getDate() === d2.getDate()
  );
}

export const DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] as const;
export const FULL_DAY_NAMES = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
] as const;
