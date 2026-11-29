import React, { useState } from "react";
import { Flame } from "lucide-react";
import type { TrainingLoadResponse } from "../../api/client";
import { getSportIcon } from "../../utils/sports";

interface ProgressTabProps {
  loadData: TrainingLoadResponse | undefined;
  weeklyTargetHours: number | null;
}

export const ProgressTab: React.FC<ProgressTabProps> = ({ loadData, weeklyTargetHours }) => {
  const [chartMetric, setChartMetric] = useState<"hours" | "distance_km" | "sessions">("hours");
  const [selectedWeekIdx, setSelectedWeekIdx] = useState<number | null>(null);

  const weeklySeries = loadData?.weekly_series ?? [];
  const sportBreakdown = loadData?.sport_breakdown ?? [];
  const milestones = loadData?.milestones;

  const metricValues = weeklySeries.map((w) => w[chartMetric]);
  const rawMax = Math.max(
    ...metricValues,
    chartMetric === "hours" && weeklyTargetHours ? weeklyTargetHours : 0,
    1
  );
  const maxBar = rawMax * 1.1;
  const totalSportHours = Math.max(
    sportBreakdown.reduce((acc, s) => acc + s.hours, 0),
    0.1
  );

  const activeWeekPoint =
    selectedWeekIdx !== null && weeklySeries[selectedWeekIdx]
      ? weeklySeries[selectedWeekIdx]
      : weeklySeries[weeklySeries.length - 1];

  return (
    <>
      <div className="bg-[#1e1f29] border border-[#44475a] rounded-md p-3.5 space-y-3">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <div>
            {activeWeekPoint && (
              <p className="text-[11px] font-mono text-[#8be9fd]">
                {activeWeekPoint.week_number ? `W${activeWeekPoint.week_number} · ` : ""}
                {activeWeekPoint.range_label || activeWeekPoint.label}:{" "}
                {chartMetric === "hours"
                  ? `${activeWeekPoint.hours} h`
                  : chartMetric === "distance_km"
                  ? `${activeWeekPoint.distance_km} km`
                  : `${activeWeekPoint.sessions} sessions`}
              </p>
            )}
          </div>

          <div className="flex rounded-md bg-[#282a36] border border-[#44475a] p-0.5 text-[11px]">
            {(
              [
                ["hours", "Hours"],
                ["distance_km", "Distance"],
                ["sessions", "Sessions"],
              ] as const
            ).map(([key, label]) => (
              <button
                key={key}
                type="button"
                onClick={() => setChartMetric(key)}
                className={`px-2 py-0.5 rounded transition-all ${
                  chartMetric === key
                    ? "bg-[#bd93f9] text-[#282a36] font-semibold"
                    : "text-[#6272a4] hover:text-[#f8f8f2]"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        <div className="relative h-28 flex items-end gap-1.5 pt-3">
          {chartMetric === "hours" && weeklyTargetHours && weeklyTargetHours > 0 && (
            <div
              className="absolute left-0 right-0 border-t border-dashed border-[#bd93f9]/60 pointer-events-none"
              style={{
                bottom: `${Math.min(95, (weeklyTargetHours / maxBar) * 100)}%`,
              }}
            >
              <span className="absolute right-0 -top-4 text-[9px] font-mono text-[#bd93f9]">
                Target {weeklyTargetHours}h
              </span>
            </div>
          )}

          {weeklySeries.map((wk, idx) => {
            const val = wk[chartMetric];
            const pct = Math.max(val > 0 ? 8 : 3, Math.min(100, (val / maxBar) * 100));
            const isCurrent = idx === weeklySeries.length - 1;
            const isSelected = selectedWeekIdx === idx;
            return (
              <button
                key={wk.week_start}
                type="button"
                onClick={() => setSelectedWeekIdx(isSelected ? null : idx)}
                className="flex-1 h-full flex flex-col items-center justify-end gap-1 group"
                title={`Week of ${wk.label}: ${val}`}
              >
                <div className="w-full flex-1 flex items-end">
                  <div
                    className={`w-full rounded-t transition-all ${
                      isSelected
                        ? "bg-[#8be9fd]"
                        : isCurrent
                        ? "bg-[#50fa7b]"
                        : val > 0
                        ? "bg-[#bd93f9]/70 group-hover:bg-[#bd93f9]"
                        : "bg-[#44475a]/40"
                    }`}
                    style={{ height: `${pct}%` }}
                  />
                </div>
                <span className="text-[9px] font-mono text-[#6272a4] leading-none">
                  {wk.week_number ? `W${wk.week_number}` : wk.label}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-2 text-center text-[11px] bg-[#1e1f29] border border-[#44475a] rounded-md p-2.5">
        <div>
          <p className="text-[#6272a4] flex items-center justify-center gap-1">
            <Flame className="w-3 h-3 text-[#ffb86c]" /> Streak
          </p>
          <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
            {milestones?.active_weeks_streak ?? 0} wk
          </p>
        </div>
        <div>
          <p className="text-[#6272a4]">Longest Session</p>
          <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
            {milestones?.longest_session_min ?? 0} min
          </p>
        </div>
        <div>
          <p className="text-[#6272a4]">Longest Dist</p>
          <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
            {milestones?.longest_distance_km ?? 0} km
          </p>
        </div>
      </div>

      <div className="bg-[#1e1f29] border border-[#44475a] rounded-md p-3.5 space-y-2.5">
        <h4 className="text-xs font-semibold text-[#f8f8f2]">Sport Mix (28d)</h4>
        {sportBreakdown.length === 0 ? (
          <p className="text-xs text-[#6272a4] italic">
            No completed workouts in the last 28 days yet.
          </p>
        ) : (
          <div className="space-y-2">
            {sportBreakdown.map((row) => {
              const widthPct = Math.max(6, Math.round((row.hours / totalSportHours) * 100));
              return (
                <div key={row.sport} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="flex items-center gap-1.5 text-[#f8f8f2] font-medium">
                      {getSportIcon(row.sport)}
                      <span>{row.sport}</span>
                    </span>
                    <span className="font-mono text-[11px] text-[#6272a4]">
                      {row.hours}h · {row.sessions}x
                      {row.distance_km > 0 ? ` · ${row.distance_km}km` : ""}
                    </span>
                  </div>
                  <div className="h-1.5 w-full rounded-full bg-[#282a36] overflow-hidden">
                    <div
                      className="h-full rounded-full bg-[#8be9fd]"
                      style={{ width: `${widthPct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </>
  );
};
