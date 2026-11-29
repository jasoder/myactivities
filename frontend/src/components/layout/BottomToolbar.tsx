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
        className="flex items-center gap-2 p-1.5 rounded-xl bg-[#1e1f29]/95 border border-[#44475a] shadow-2xl backdrop-blur-md"
      >
        {/* AI Assistant */}
        <button
          type="button"
          onClick={onOpenAI}
          className="p-2.5 rounded-lg bg-[#bd93f9]/15 hover:bg-[#bd93f9]/25 border border-[#bd93f9]/40 text-[#bd93f9] flex items-center justify-center shadow-sm"
          title="AI Coach"
          aria-label="AI Coach"
        >
          <Sparkles className="w-4 h-4" />
        </button>

        {/* Add Workout (+) */}
        <button
          type="button"
          onClick={onOpenAddWorkout}
          className="p-2.5 rounded-lg bg-[#bd93f9] hover:bg-[#caa5fb] border border-[#bd93f9] text-[#282a36] flex items-center justify-center shadow-sm"
          title="Add Workout"
          aria-label="Add Workout"
        >
          <Plus className="w-4 h-4 stroke-[2.5]" />
        </button>

        {/* Progress & Load */}
        <button
          type="button"
          onClick={onOpenAnalytics}
          className="p-2.5 rounded-lg bg-[#44475a]/45 hover:bg-[#44475a]/80 border border-[#6272a4]/40 text-[#50fa7b] flex items-center justify-center shadow-sm"
          title="Progress & Training Load"
          aria-label="Progress and Training Load"
        >
          <TrendingUp className="w-4 h-4" />
        </button>

        {/* Profile & Preferences */}
        <button
          type="button"
          onClick={onOpenSettings}
          className="p-2.5 rounded-lg bg-[#44475a]/45 hover:bg-[#44475a]/80 border border-[#6272a4]/40 text-[#8be9fd] flex items-center justify-center shadow-sm"
          title="Me — Profile, Goals & Preferences"
          aria-label="Profile and Settings"
        >
          <User className="w-4 h-4" />
        </button>
      </nav>
    </div>
  );
};
