import React, { useState } from "react";
import { Activity, Bike, Dumbbell, Footprints, Moon, Plus, Volleyball, Waves } from "lucide-react";

export const STANDARD_SPORTS = [
  "Run",
  "Ride",
  "Swim",
  "WeightTraining",
  "Tennis",
  "Padel",
  "Badminton",
  "Walk",
  "Rowing",
];

export const getSportIcon = (type?: string | null, title?: string | null) => {
  const t = (type || "").toLowerCase();
  const titleLower = (title || "").toLowerCase();
  if (t === "rest" || (t === "other" && titleLower.includes("rest")) || titleLower.includes("rest")) {
    return <Moon className="w-3.5 h-3.5 text-[#6272a4]" />;
  }
  if (t.includes("run") || t.includes("jog")) {
    return <Footprints className="w-3.5 h-3.5 text-[#50fa7b]" />;
  }
  if (t.includes("ride") || t.includes("bike") || t.includes("cycl")) {
    return <Bike className="w-3.5 h-3.5 text-[#8be9fd]" />;
  }
  if (t.includes("swim")) {
    return <Waves className="w-3.5 h-3.5 text-[#bd93f9]" />;
  }
  if (t.includes("tennis") || t.includes("padel") || t.includes("badminton")) {
    return <Volleyball className="w-3.5 h-3.5 text-[#f1fa8c]" />;
  }
  if (t.includes("weight") || t.includes("strength") || t.includes("gym") || t.includes("lift")) {
    return <Dumbbell className="w-3.5 h-3.5 text-[#ffb86c]" />;
  }
  return <Activity className="w-3.5 h-3.5 text-[#ff79c6]" />;
};

interface SportSelectorProps {
  selectedSports: string[];
  onChange: (next: string[]) => void;
  pillBgClass?: string;
}

export const SportSelector: React.FC<SportSelectorProps> = ({
  selectedSports,
  onChange,
  pillBgClass = "bg-[#1e1f29]",
}) => {
  const [showOtherInput, setShowOtherInput] = useState(false);
  const [customSport, setCustomSport] = useState("");

  const customSelected = selectedSports.filter((s) => !STANDARD_SPORTS.includes(s));
  const allOptions = [...STANDARD_SPORTS, ...customSelected];

  const toggleSport = (sport: string) => {
    onChange(
      selectedSports.includes(sport)
        ? selectedSports.filter((s) => s !== sport)
        : [...selectedSports, sport]
    );
  };

  const addCustomSport = () => {
    const trimmed = customSport.trim().slice(0, 40);
    if (!trimmed) return;
    if (!selectedSports.some((s) => s.toLowerCase() === trimmed.toLowerCase())) {
      onChange([...selectedSports, trimmed]);
    }
    setCustomSport("");
    setShowOtherInput(false);
  };

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap gap-1.5">
        {allOptions.map((sport) => {
          const isSelected = selectedSports.includes(sport);
          return (
            <button
              key={sport}
              type="button"
              onClick={() => toggleSport(sport)}
              className={`px-2.5 py-1 text-xs rounded-md border transition-all flex items-center gap-1.5 ${
                isSelected
                  ? "bg-[#bd93f9]/20 border-[#bd93f9]/60 text-[#bd93f9] font-medium"
                  : `${pillBgClass} border-[#44475a] text-[#6272a4] hover:text-[#f8f8f2]`
              }`}
            >
              {getSportIcon(sport)}
              <span>{sport}</span>
            </button>
          );
        })}
        <button
          type="button"
          onClick={() => setShowOtherInput((v) => !v)}
          className={`px-2.5 py-1 text-xs rounded-md border transition-all flex items-center gap-1 ${
            showOtherInput
              ? "bg-[#ff79c6]/20 border-[#ff79c6]/60 text-[#ff79c6]"
              : `${pillBgClass} border-[#44475a] text-[#6272a4] hover:text-[#f8f8f2]`
          }`}
        >
          <Plus className="w-3 h-3" />
          <span>Other</span>
        </button>
      </div>

      {showOtherInput && (
        <div className="flex gap-1.5">
          <input
            type="text"
            value={customSport}
            onChange={(e) => setCustomSport(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                addCustomSport();
              }
            }}
            placeholder="e.g. Padel, Climbing, Boxing"
            maxLength={40}
            className={`flex-1 px-2.5 py-1.5 rounded-md ${pillBgClass} border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9]`}
          />
          <button
            type="button"
            onClick={addCustomSport}
            className="px-3 py-1.5 rounded-md bg-[#bd93f9] hover:bg-[#caa5fb] text-[#282a36] text-xs font-semibold"
          >
            Add
          </button>
        </div>
      )}
    </div>
  );
};
