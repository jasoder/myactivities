import React from "react";
import { DAY_NAMES, FULL_DAY_NAMES } from "../../utils/date";
import { SportSelector } from "../../utils/sports";

export interface SettingsFormState {
  athleteName: string;
  weeklyHours: number | "";
  maxDaysPerWeek: number;
  restDays: string[];
  selectedSports: string[];
  splitNotes: string;
  weightKg: number | "";
  ftpWatts: number | "";
  maxHrBpm: number | "";
  lthrBpm: number | "";
  thresholdPaceMinKm: number | "";
}

const WEEKDAYS = FULL_DAY_NAMES.map((key, idx) => ({ key, label: DAY_NAMES[idx] }));

interface GoalsTabProps {
  form: SettingsFormState;
  setField: <K extends keyof SettingsFormState>(key: K, value: SettingsFormState[K]) => void;
  toggleRestDay: (day: string) => void;
}

export const GoalsTab: React.FC<GoalsTabProps> = ({ form, setField, toggleRestDay }) => (
  <div className="space-y-4">
    <div>
      <label className="block text-xs font-medium text-[#6272a4] mb-1">
        Athlete Display Name
      </label>
      <input
        type="text"
        placeholder="e.g. Alex"
        value={form.athleteName}
        onChange={(e) => setField("athleteName", e.target.value)}
        className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9]"
      />
    </div>

    <div className="grid grid-cols-2 gap-3">
      <div>
        <label className="block text-xs font-medium text-[#6272a4] mb-1">
          Weekly Hours Target
        </label>
        <input
          type="number"
          step="0.5"
          min="1"
          max="40"
          placeholder="e.g. 8.0"
          value={form.weeklyHours}
          onChange={(e) =>
            setField("weeklyHours", e.target.value === "" ? "" : Number(e.target.value))
          }
          className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9]"
        />
      </div>

      <div>
        <label className="block text-xs font-medium text-[#6272a4] mb-1">
          Max Training Days / Week
        </label>
        <input
          type="number"
          min="1"
          max="7"
          value={form.maxDaysPerWeek}
          onChange={(e) => setField("maxDaysPerWeek", Number(e.target.value))}
          className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9]"
        />
      </div>
    </div>

    <div>
      <label className="block text-xs font-medium text-[#6272a4] mb-1.5">
        Preferred Rest Days
      </label>
      <div className="grid grid-cols-7 gap-1">
        {WEEKDAYS.map((day) => {
          const isRest = form.restDays.includes(day.key);
          return (
            <button
              key={day.key}
              type="button"
              onClick={() => toggleRestDay(day.key)}
              className={`py-1.5 text-center text-xs font-medium rounded-md border transition-all ${
                isRest
                  ? "bg-[#ff79c6]/20 border-[#ff79c6]/60 text-[#ff79c6]"
                  : "bg-[#1e1f29] border-[#44475a] text-[#6272a4] hover:text-[#f8f8f2]"
              }`}
            >
              {day.label}
            </button>
          );
        })}
      </div>
      <p className="text-[10px] text-[#6272a4] mt-1">
        AI coach avoids scheduling hard sessions on selected rest days.
      </p>
    </div>

    <div>
      <label className="block text-xs font-medium text-[#6272a4] mb-1.5">Active Sports</label>
      <SportSelector
        selectedSports={form.selectedSports}
        onChange={(next) => setField("selectedSports", next)}
      />
    </div>

    <div>
      <label className="block text-xs font-medium text-[#6272a4] mb-1">
        Training Focus & Instructions
      </label>
      <textarea
        rows={3}
        placeholder="e.g. Preparing for autumn marathon. Long run on Sunday, recovery ride on Tuesday."
        value={form.splitNotes}
        onChange={(e) => setField("splitNotes", e.target.value)}
        className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9] resize-none"
      />
    </div>
  </div>
);
