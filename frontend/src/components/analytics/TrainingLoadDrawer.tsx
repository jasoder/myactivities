import React, { useState } from "react";
import { useTrainingLoad, useWeeklyRecap } from "../../hooks/useQueries";
import { TrendingUp, HeartPulse, BatteryCharging, Zap, Award, Info } from "lucide-react";
import { formatISODate, getMonday } from "../../utils/date";
import { ModalDrawer } from "../layout/ModalDrawer";

interface TrainingLoadDrawerProps {
  isOpen: boolean;
  onClose: () => void;
}

const METRIC_INFO: Record<
  "ctl" | "atl" | "tsb" | "recap",
  { title: string; body: string; ranges: string }
> = {
  ctl: {
    title: "CTL — Fitness (42-day average)",
    body: "Your long-term training base built over the last 6 weeks. It rises gradually with consistent training and drops slowly during rest.",
    ranges:
      "Typical ranges: < 20 Beginner/Base · 20–50 Recreational (3–6 h/wk) · 50–80 Intermediate (6–10 h/wk) · 80+ High-volume",
  },
  atl: {
    title: "ATL — Fatigue (7-day average)",
    body: "Your short-term workload from the past week. Hard or high-volume weeks push ATL up quickly; easy or rest days bring it back down.",
    ranges:
      "Suggested target: keep ATL roughly near CTL (within ~1.0x–1.3x CTL during build weeks; lower during recovery weeks).",
  },
  tsb: {
    title: "TSB — Form (CTL minus ATL)",
    body: "Readiness balance between fitness and recent fatigue.",
    ranges:
      "Suggested ranges: > +5 Fresh (race-ready) · -10 to +5 Optimal (steady training) · -25 to -10 Hard build · < -25 Overreaching risk",
  },
  recap: {
    title: "Weekly Compliance & Sessions",
    body: "Tracks how many of this week's planned workouts you have marked Done so far, plus your overall weekly completion percentage.",
    ranges:
      "Suggested target: 80%+ weekly compliance builds steady fitness without forcing missed-session catch-up.",
  },
};

export const TrainingLoadDrawer: React.FC<TrainingLoadDrawerProps> = ({ isOpen, onClose }) => {
  const [activeInfo, setActiveInfo] = useState<"ctl" | "atl" | "tsb" | "recap" | null>(null);
  const currentMondayStr = formatISODate(getMonday(new Date()));
  const { data: loadDataRaw, isLoading: isLoadLoading } = useTrainingLoad(isOpen);
  const { data: recapDataRaw, isLoading: isRecapLoading } = useWeeklyRecap(currentMondayStr, isOpen);

  const toggleInfo = (key: "ctl" | "atl" | "tsb" | "recap") =>
    setActiveInfo((prev) => (prev === key ? null : key));

  const loadData = loadDataRaw as Record<string, any> | undefined;
  const recapData = recapDataRaw as Record<string, any> | undefined;

  const ctl = Math.round(loadData?.ctl ?? 0);
  const atl = Math.round(loadData?.atl ?? 0);
  const tsb = Math.round(loadData?.tsb ?? 0);
  const formStatus = loadData?.form_status || (tsb > 5 ? "Fresh" : tsb < -10 ? "Fatigued" : "Optimal");

  return (
    <ModalDrawer
      isOpen={isOpen}
      onClose={onClose}
      title="Training Load & Physiology"
      subtitle="Chronic & Acute Workload Analytics"
      icon={<TrendingUp className="w-4 h-4" />}
      iconClassName="bg-[#8be9fd]/15 text-[#8be9fd] border-[#8be9fd]/30"
      panelClassName="max-w-lg rounded-t-lg sm:rounded-lg max-h-[85vh] flex flex-col"
    >
      <div className="p-5 space-y-5 overflow-y-auto">
        {isLoadLoading ? (
          <div className="p-8 text-center text-xs text-[#6272a4] animate-pulse">
            Calculating physiological load...
          </div>
        ) : (
          <div className="grid grid-cols-3 gap-2.5">
            <button
              type="button"
              onClick={() => toggleInfo("ctl")}
              className={`bg-[#1e1f29] border p-3 rounded-md text-center transition-all ${
                activeInfo === "ctl"
                  ? "border-[#50fa7b]/80 ring-1 ring-[#50fa7b]/40"
                  : "border-[#44475a] hover:border-[#6272a4]"
              }`}
            >
              <div className="flex items-center justify-center gap-1 text-[10px] font-mono text-[#6272a4]">
                <HeartPulse className="w-3 h-3 text-[#50fa7b]" /> CTL <Info className="w-2.5 h-2.5 opacity-60" />
              </div>
              <p className="text-xl font-mono font-bold text-[#50fa7b] mt-1">{ctl}</p>
              <span className="text-[10px] text-[#6272a4]">Fitness (42d)</span>
            </button>

            <button
              type="button"
              onClick={() => toggleInfo("atl")}
              className={`bg-[#1e1f29] border p-3 rounded-md text-center transition-all ${
                activeInfo === "atl"
                  ? "border-[#ff5555]/80 ring-1 ring-[#ff5555]/40"
                  : "border-[#44475a] hover:border-[#6272a4]"
              }`}
            >
              <div className="flex items-center justify-center gap-1 text-[10px] font-mono text-[#6272a4]">
                <BatteryCharging className="w-3 h-3 text-[#ff5555]" /> ATL <Info className="w-2.5 h-2.5 opacity-60" />
              </div>
              <p className="text-xl font-mono font-bold text-[#ff5555] mt-1">{atl}</p>
              <span className="text-[10px] text-[#6272a4]">Fatigue (7d)</span>
            </button>

            <button
              type="button"
              onClick={() => toggleInfo("tsb")}
              className={`bg-[#1e1f29] border p-3 rounded-md text-center transition-all ${
                activeInfo === "tsb"
                  ? "border-[#bd93f9]/80 ring-1 ring-[#bd93f9]/40"
                  : "border-[#44475a] hover:border-[#6272a4]"
              }`}
            >
              <div className="flex items-center justify-center gap-1 text-[10px] font-mono text-[#6272a4]">
                <Zap className="w-3 h-3 text-[#bd93f9]" /> TSB <Info className="w-2.5 h-2.5 opacity-60" />
              </div>
              <p className={`text-xl font-mono font-bold mt-1 ${tsb >= 0 ? "text-[#8be9fd]" : "text-[#ffb86c]"}`}>
                {tsb > 0 ? `+${tsb}` : tsb}
              </p>
              <span className="text-[10px] font-medium text-[#f8f8f2]">{formStatus}</span>
            </button>
          </div>
        )}

        {activeInfo && activeInfo !== "recap" && (
          <div className="p-3 rounded-md bg-[#44475a]/30 border border-[#8be9fd]/40 text-xs space-y-1.5">
            <p className="font-semibold text-[#8be9fd]">{METRIC_INFO[activeInfo].title}</p>
            <p className="text-[#f8f8f2]/90 leading-relaxed">{METRIC_INFO[activeInfo].body}</p>
            <p className="text-[11px] font-mono text-[#50fa7b] leading-relaxed">
              {METRIC_INFO[activeInfo].ranges}
            </p>
          </div>
        )}

        {!isLoadLoading && loadData && (
          <div className="grid grid-cols-3 gap-2 text-center text-[11px] bg-[#1e1f29]/60 border border-[#44475a]/60 rounded-md p-2.5">
            <div>
              <p className="text-[#6272a4]">28d Workouts</p>
              <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
                {loadData.total_activities ?? 0}
              </p>
            </div>
            <div>
              <p className="text-[#6272a4]">Avg / Week</p>
              <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
                {loadData.average_weekly_hours ?? 0} h
              </p>
            </div>
            <div>
              <p className="text-[#6272a4]">28d Distance</p>
              <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
                {loadData.total_distance_km ?? 0} km
              </p>
            </div>
          </div>
        )}

        <div className="space-y-2.5 pt-2 border-t border-[#44475a]/60">
          <div className="flex items-center gap-2">
            <Award className="w-4 h-4 text-[#bd93f9]" />
            <h4 className="text-xs font-semibold text-[#f8f8f2]">Current Week Recap</h4>
          </div>

          {isRecapLoading ? (
            <div className="p-4 text-center text-xs text-[#6272a4] animate-pulse">
              Compiling weekly performance summary...
            </div>
          ) : recapData ? (
            <button
              type="button"
              onClick={() => toggleInfo("recap")}
              className={`w-full text-left bg-[#1e1f29] border p-3.5 rounded-md space-y-2.5 transition-all ${
                activeInfo === "recap"
                  ? "border-[#bd93f9] ring-1 ring-[#bd93f9]/40"
                  : "border-[#bd93f9]/30 hover:border-[#bd93f9]/60"
              }`}
            >
              <div className="flex justify-between items-center text-xs">
                <span className="text-[#6272a4] flex items-center gap-1">
                  Compliance Rate <Info className="w-3 h-3 opacity-60" />
                </span>
                <span className="font-mono font-semibold text-[#50fa7b]">
                  {recapData.compliance_rate ? `${Math.round(recapData.compliance_rate)}%` : "N/A"}
                </span>
              </div>
              <div className="flex justify-between items-center text-xs">
                <span className="text-[#6272a4]">Sessions Completed / Planned:</span>
                <span className="font-mono font-semibold text-[#f8f8f2]">
                  {recapData.completed_sessions ?? 0} / {recapData.planned_sessions ?? 0}
                </span>
              </div>
              {activeInfo === "recap" && (
                <div className="pt-2 border-t border-[#44475a]/40 text-xs space-y-1">
                  <p className="text-[#8be9fd] leading-relaxed">{METRIC_INFO.recap.body}</p>
                  <p className="text-[11px] font-mono text-[#50fa7b] leading-relaxed">
                    {METRIC_INFO.recap.ranges}
                  </p>
                </div>
              )}
              {recapData.coach_feedback && (
                <div className="pt-2 border-t border-[#44475a]/40 text-xs text-[#bd93f9] leading-relaxed">
                  <span className="font-semibold text-[#f8f8f2]">Coach Review: </span>
                  {recapData.coach_feedback}
                </div>
              )}
            </button>
          ) : (
            <p className="text-xs text-[#6272a4] italic">No recap available for this microcycle yet.</p>
          )}
        </div>
      </div>
    </ModalDrawer>
  );
};
