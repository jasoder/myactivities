import React, { useState } from "react";
import { HeartPulse, BatteryCharging, Zap, Award, Info } from "lucide-react";
import type { TrainingLoadResponse, WeeklyRecapResponse } from "../../api/client";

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

interface LoadTabProps {
  loadData: TrainingLoadResponse | undefined;
  recapData: WeeklyRecapResponse | undefined;
  isRecapLoading: boolean;
}

export const LoadTab: React.FC<LoadTabProps> = ({ loadData, recapData, isRecapLoading }) => {
  const [activeInfo, setActiveInfo] = useState<"ctl" | "atl" | "tsb" | "recap" | null>(null);
  const toggleInfo = (key: "ctl" | "atl" | "tsb" | "recap") =>
    setActiveInfo((prev) => (prev === key ? null : key));

  const ctl = Math.round(loadData?.ctl ?? 0);
  const atl = Math.round(loadData?.atl ?? 0);
  const tsb = Math.round(loadData?.tsb ?? 0);
  const formStatus =
    loadData?.form_status || (tsb > 5 ? "Fresh" : tsb < -10 ? "Fatigued" : "Optimal");
  const pmcSeries = loadData?.pmc_series ?? [];

  const svgW = 320;
  const svgH = 96;
  const padL = 24;
  const padR = 6;
  const padT = 8;
  const padB = 16;
  const plotW = svgW - padL - padR;
  const plotH = svgH - padT - padB;
  const pmcMax = Math.max(...pmcSeries.flatMap((p) => [p.ctl, p.atl]), 10);
  const yCeiling = Math.ceil(pmcMax * 1.1);
  const toPoints = (getter: (p: (typeof pmcSeries)[number]) => number) =>
    pmcSeries
      .map((p, i) => {
        const x = padL + (pmcSeries.length > 1 ? (i / (pmcSeries.length - 1)) * plotW : plotW / 2);
        const y = padT + plotH - (getter(p) / yCeiling) * plotH;
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      })
      .join(" ");

  const loadCards = [
    {
      key: "ctl" as const,
      label: "CTL",
      value: ctl,
      sub: "Fitness (42d)",
      icon: <HeartPulse className="w-3 h-3 text-[#50fa7b]" />,
      valClass: "text-[#50fa7b]",
      subClass: "text-[#6272a4]",
      activeClass: "border-[#50fa7b]/80 ring-1 ring-[#50fa7b]/40",
    },
    {
      key: "atl" as const,
      label: "ATL",
      value: atl,
      sub: "Fatigue (7d)",
      icon: <BatteryCharging className="w-3 h-3 text-[#ff5555]" />,
      valClass: "text-[#ff5555]",
      subClass: "text-[#6272a4]",
      activeClass: "border-[#ff5555]/80 ring-1 ring-[#ff5555]/40",
    },
    {
      key: "tsb" as const,
      label: "TSB",
      value: tsb > 0 ? `+${tsb}` : tsb,
      sub: formStatus,
      icon: <Zap className="w-3 h-3 text-[#bd93f9]" />,
      valClass: tsb >= 0 ? "text-[#8be9fd]" : "text-[#ffb86c]",
      subClass: "font-medium text-[#f8f8f2]",
      activeClass: "border-[#bd93f9]/80 ring-1 ring-[#bd93f9]/40",
    },
  ];

  return (
    <>
      <div className="grid grid-cols-3 gap-2.5">
        {loadCards.map((card) => (
          <button
            key={card.key}
            type="button"
            onClick={() => toggleInfo(card.key)}
            className={`bg-[#1e1f29] border p-3 rounded-md text-center transition-all ${
              activeInfo === card.key
                ? card.activeClass
                : "border-[#44475a] hover:border-[#6272a4]"
            }`}
          >
            <div className="flex items-center justify-center gap-1 text-[10px] font-mono text-[#6272a4]">
              {card.icon} {card.label} <Info className="w-2.5 h-2.5 opacity-60" />
            </div>
            <p className={`text-xl font-mono font-bold mt-1 ${card.valClass}`}>{card.value}</p>
            <span className={`text-[10px] ${card.subClass}`}>{card.sub}</span>
          </button>
        ))}
      </div>

      {activeInfo && activeInfo !== "recap" && (
        <div className="p-3 rounded-md bg-[#44475a]/30 border border-[#8be9fd]/40 text-xs space-y-1.5">
          <p className="font-semibold text-[#8be9fd]">{METRIC_INFO[activeInfo].title}</p>
          <p className="text-[#f8f8f2]/90 leading-relaxed">{METRIC_INFO[activeInfo].body}</p>
          <p className="text-[11px] font-mono text-[#50fa7b] leading-relaxed">
            {METRIC_INFO[activeInfo].ranges}
          </p>
        </div>
      )}

      {pmcSeries.length > 1 && (
        <div className="bg-[#1e1f29] border border-[#44475a] rounded-md p-3 space-y-2">
          <div className="flex items-center justify-between text-[11px]">
            <span className="font-semibold text-[#f8f8f2]">28-Day Fitness vs Fatigue</span>
            <span className="flex items-center gap-3 font-mono text-[10px]">
              <span className="text-[#50fa7b]">● CTL</span>
              <span className="text-[#ff5555]">● ATL</span>
            </span>
          </div>
          <svg viewBox={`0 0 ${svgW} ${svgH}`} className="w-full h-24 overflow-visible">
            {[0, 0.5, 1].map((frac) => {
              const y = padT + plotH - frac * plotH;
              const val = Math.round(frac * yCeiling);
              return (
                <g key={frac}>
                  <line
                    x1={padL}
                    y1={y}
                    x2={svgW - padR}
                    y2={y}
                    stroke={frac === 0 ? "#6272a4" : "#44475a"}
                    strokeWidth={frac === 0 ? "1" : "0.75"}
                    strokeDasharray={frac === 0 ? undefined : "3 3"}
                  />
                  <text
                    x={padL - 4}
                    y={y + 3}
                    textAnchor="end"
                    fill="#6272a4"
                    fontSize="8"
                    fontFamily="monospace"
                  >
                    {val}
                  </text>
                </g>
              );
            })}

            {[0, 0.5, 1].map((frac) => {
              const x = padL + frac * plotW;
              const idx = Math.min(pmcSeries.length - 1, Math.round(frac * (pmcSeries.length - 1)));
              const dateLbl = frac === 1 ? "Today" : (pmcSeries[idx]?.date || "").slice(5);
              return (
                <g key={frac}>
                  <line
                    x1={x}
                    y1={padT}
                    x2={x}
                    y2={padT + plotH}
                    stroke={frac === 0 ? "#6272a4" : "#44475a"}
                    strokeWidth={frac === 0 ? "1" : "0.75"}
                    strokeDasharray={frac === 0 ? undefined : "3 3"}
                  />
                  <text
                    x={x}
                    y={svgH - 2}
                    textAnchor={frac === 0 ? "start" : frac === 1 ? "end" : "middle"}
                    fill="#6272a4"
                    fontSize="8"
                    fontFamily="monospace"
                  >
                    {dateLbl}
                  </text>
                </g>
              );
            })}

            <polyline
              fill="none"
              stroke="#50fa7b"
              strokeWidth="2"
              strokeLinejoin="round"
              points={toPoints((p) => p.ctl)}
            />
            <polyline
              fill="none"
              stroke="#ff5555"
              strokeWidth="2"
              strokeLinejoin="round"
              points={toPoints((p) => p.atl)}
            />
          </svg>
        </div>
      )}

      <div className="grid grid-cols-3 gap-2 text-center text-[11px] bg-[#1e1f29]/60 border border-[#44475a]/60 rounded-md p-2.5">
        <div>
          <p className="text-[#6272a4]">28d Workouts</p>
          <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
            {loadData?.total_activities ?? 0}
          </p>
        </div>
        <div>
          <p className="text-[#6272a4]">Avg / Week</p>
          <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
            {loadData?.average_weekly_hours ?? 0} h
          </p>
        </div>
        <div>
          <p className="text-[#6272a4]">28d Distance</p>
          <p className="font-mono font-semibold text-[#f8f8f2] mt-0.5">
            {loadData?.total_distance_km ?? 0} km
          </p>
        </div>
      </div>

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
          <p className="text-xs text-[#6272a4] italic">No weekly recap data available.</p>
        )}
      </div>
    </>
  );
};
