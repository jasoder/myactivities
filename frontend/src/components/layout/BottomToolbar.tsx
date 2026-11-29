import React from "react";
import { Sparkles, TrendingUp, Plus, User } from "lucide-react";

interface BottomToolbarProps {
  onOpenAI: () => void;
  onOpenAnalytics: () => void;
  onOpenAddWorkout: () => void;
  onOpenSettings: () => void;
}

export const BottomToolbar: React.FC<BottomToolbarProps> = ({
  onOpenAI,
  onOpenAnalytics,
  onOpenAddWorkout,
  onOpenSettings,
}) => {
  return (
    <div className="fixed bottom-3 left-1/2 -translate-x-1/2 z-40 max-w-[calc(100vw-1rem)]">
      <nav
        aria-label="Bottom Navigation"
        className="flex items-center gap-1.5 p-1.5 rounded-xl bg-[#1e1f29]/95 border border-[#44475a] shadow-2xl backdrop-blur-md"
      >
        {/* AI Assistant */}
        <button
          type="button"
          onClick={onOpenAI}
          className="px-3 py-1.5 rounded-lg text-xs font-medium bg-[#bd93f9]/15 hover:bg-[#bd93f9]/25 border border-[#bd93f9]/40 text-[#bd93f9] flex items-center gap-1.5 whitespace-nowrap shadow-sm"
          title="AI Coach Chat"
        >
          <Sparkles className="w-3.5 h-3.5" />
          <span>AI Coach</span>
        </button>

        {/* Add Workout (+) */}
        <button
          type="button"
          onClick={onOpenAddWorkout}
          className="px-2.5 py-1.5 rounded-lg bg-[#bd93f9] hover:bg-[#caa5fb] border border-[#bd93f9] text-[#282a36] font-semibold text-xs flex items-center gap-1 whitespace-nowrap shadow-sm"
          title="Add Workout"
          aria-label="Add Workout"
        >
          <Plus className="w-4 h-4 stroke-[2.5]" />
          <span className="hidden sm:inline">Add</span>
        </button>

        {/* Load / Analytics */}
        <button
          type="button"
          onClick={onOpenAnalytics}
          className="px-3 py-1.5 rounded-lg text-xs font-medium bg-[#44475a]/45 hover:bg-[#44475a]/80 border border-[#6272a4]/40 text-[#f8f8f2] flex items-center gap-1.5 whitespace-nowrap shadow-sm"
          title="Training Load & Readiness"
        >
          <TrendingUp className="w-3.5 h-3.5 text-[#50fa7b]" />
          <span>Load</span>
        </button>

        {/* Athlete Profile & Preferences */}
        <button
          type="button"
          onClick={onOpenSettings}
          className="px-3 py-1.5 rounded-lg text-xs font-medium bg-[#44475a]/45 hover:bg-[#44475a]/80 border border-[#6272a4]/40 text-[#f8f8f2] flex items-center gap-1.5 whitespace-nowrap shadow-sm"
          title="Athlete Profile, Goals & Preferences"
        >
          <User className="w-3.5 h-3.5 text-[#8be9fd]" />
          <span>Athlete</span>
        </button>
      </nav>
    </div>
  );
};
