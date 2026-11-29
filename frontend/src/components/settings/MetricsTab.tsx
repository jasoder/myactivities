import React from "react";
import type { SettingsFormState } from "./GoalsTab";

interface MetricsTabProps {
  form: SettingsFormState;
  setField: <K extends keyof SettingsFormState>(key: K, value: SettingsFormState[K]) => void;
}

export const MetricsTab: React.FC<MetricsTabProps> = ({ form, setField }) => (
  <div className="space-y-4">
    <div className="grid grid-cols-2 gap-3">
      <div>
        <label className="block text-xs font-medium text-[#6272a4] mb-1">Weight (kg)</label>
        <input
          type="number"
          step="0.5"
          min="30"
          max="250"
          placeholder="72.0"
          value={form.weightKg}
          onChange={(e) =>
            setField("weightKg", e.target.value === "" ? "" : Number(e.target.value))
          }
          className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#8be9fd]"
        />
      </div>

      <div>
        <label className="block text-xs font-medium text-[#6272a4] mb-1">FTP (Watts)</label>
        <input
          type="number"
          min="50"
          max="600"
          placeholder="250"
          value={form.ftpWatts}
          onChange={(e) =>
            setField("ftpWatts", e.target.value === "" ? "" : Number(e.target.value))
          }
          className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#8be9fd]"
        />
      </div>
    </div>

    <div className="grid grid-cols-2 gap-3">
      <div>
        <label className="block text-xs font-medium text-[#6272a4] mb-1">
          Max Heart Rate (bpm)
        </label>
        <input
          type="number"
          min="100"
          max="240"
          placeholder="190"
          value={form.maxHrBpm}
          onChange={(e) =>
            setField("maxHrBpm", e.target.value === "" ? "" : Number(e.target.value))
          }
          className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#8be9fd]"
        />
      </div>

      <div>
        <label className="block text-xs font-medium text-[#6272a4] mb-1">
          LTHR (Lactate Threshold HR)
        </label>
        <input
          type="number"
          min="80"
          max="220"
          placeholder="172"
          value={form.lthrBpm}
          onChange={(e) =>
            setField("lthrBpm", e.target.value === "" ? "" : Number(e.target.value))
          }
          className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#8be9fd]"
        />
      </div>
    </div>

    <div>
      <label className="block text-xs font-medium text-[#6272a4] mb-1">
        Threshold Pace (min/km)
      </label>
      <input
        type="number"
        step="0.05"
        min="2.5"
        max="12.0"
        placeholder="4.50"
        value={form.thresholdPaceMinKm}
        onChange={(e) =>
          setField("thresholdPaceMinKm", e.target.value === "" ? "" : Number(e.target.value))
        }
        className="w-full px-3 py-2 rounded-md bg-[#1e1f29] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#8be9fd]"
      />
      <p className="text-[10px] text-[#6272a4] mt-1">
        Used for calculating running training stress score (rTSS) and workout intervals.
      </p>
    </div>
  </div>
);
