import React, { useState } from "react";
import { BarChart3, HeartPulse, TrendingUp } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { useTrainingLoad, useWeeklyRecap } from "../../hooks/useQueries";
import { formatISODate, getMonday } from "../../utils/date";
import { ModalDrawer } from "../layout/ModalDrawer";
import { ProgressTab } from "./ProgressTab";
import { LoadTab } from "./LoadTab";

interface TrainingLoadDrawerProps {
  isOpen: boolean;
  onClose: () => void;
}

export const TrainingLoadDrawer: React.FC<TrainingLoadDrawerProps> = ({ isOpen, onClose }) => {
  const { athlete } = useAuth();
  const [activeTab, setActiveTab] = useState<"progress" | "load">("progress");

  const currentMondayStr = formatISODate(getMonday(new Date()));
  const { data: loadData, isLoading: isLoadLoading } = useTrainingLoad(isOpen);
  const { data: recapData, isLoading: isRecapLoading } = useWeeklyRecap(currentMondayStr, isOpen);

  return (
    <ModalDrawer
      isOpen={isOpen}
      onClose={onClose}
      title="Progress & Training Load"
      subtitle="8-Week Trends & Physiological Workload"
      icon={<TrendingUp className="w-4 h-4" />}
      iconClassName="bg-[#8be9fd]/15 text-[#8be9fd] border-[#8be9fd]/30"
      panelClassName="max-w-lg rounded-t-lg sm:rounded-lg flex flex-col h-[85dvh] sm:h-[650px] max-h-[90dvh]"
    >
      <div className="flex border-b border-[#44475a]/60 px-5 pt-2 bg-[#282a36] gap-3">
        <button
          type="button"
          onClick={() => setActiveTab("progress")}
          className={`pb-2.5 px-2 text-xs font-medium border-b-2 flex items-center gap-1.5 transition-all ${
            activeTab === "progress"
              ? "border-[#50fa7b] text-[#50fa7b]"
              : "border-transparent text-[#6272a4] hover:text-[#f8f8f2]"
          }`}
        >
          <BarChart3 className="w-3.5 h-3.5" />
          <span>Progress</span>
        </button>
        <button
          type="button"
          onClick={() => setActiveTab("load")}
          className={`pb-2.5 px-2 text-xs font-medium border-b-2 flex items-center gap-1.5 transition-all ${
            activeTab === "load"
              ? "border-[#8be9fd] text-[#8be9fd]"
              : "border-transparent text-[#6272a4] hover:text-[#f8f8f2]"
          }`}
        >
          <HeartPulse className="w-3.5 h-3.5" />
          <span>Load & Form</span>
        </button>
      </div>

      <div className="flex-1 p-5 space-y-4 overflow-y-auto">
        {isLoadLoading ? (
          <div className="p-8 text-center text-xs text-[#6272a4] animate-pulse">
            Analyzing training history...
          </div>
        ) : activeTab === "progress" ? (
          <ProgressTab
            loadData={loadData}
            weeklyTargetHours={athlete?.weekly_training_hours ?? null}
          />
        ) : (
          <LoadTab
            loadData={loadData}
            recapData={recapData}
            isRecapLoading={isRecapLoading}
          />
        )}
      </div>
    </ModalDrawer>
  );
};
