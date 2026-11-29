import React, { useEffect, useState } from "react";
import { QueryClient, QueryClientProvider, useQueryClient } from "@tanstack/react-query";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { AuthScreen } from "./components/auth/AuthScreen";
import { CalendarStrip } from "./components/calendar/CalendarStrip";
import { BottomToolbar } from "./components/layout/BottomToolbar";
import { AIChatDrawer } from "./components/chat/AIChatDrawer";
import { TrainingLoadDrawer } from "./components/analytics/TrainingLoadDrawer";
import { SettingsDrawer } from "./components/settings/SettingsDrawer";
import { WorkoutModal } from "./components/workout/WorkoutModal";
import { Activity, Loader2 } from "lucide-react";
import { formatDateLabel, getMonday } from "./utils/date";
import { api } from "./api/client";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 2, // 2 minutes
      retry: 1,
    },
  },
});

const Dashboard: React.FC = () => {
  const { athlete, isLoading } = useAuth();
  const qc = useQueryClient();
  const [isAIOpen, setIsAIOpen] = useState(false);
  const [isAnalyticsOpen, setIsAnalyticsOpen] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isAddWorkoutOpen, setIsAddWorkoutOpen] = useState(false);
  const [selectedAddDate, setSelectedAddDate] = useState<Date | undefined>(undefined);
  const [activeWeekStart, setActiveWeekStart] = useState<Date>(() => getMonday(new Date()));

  useEffect(() => {
    if (!athlete || window.location.pathname !== "/strava-callback") return;
    const params = new URLSearchParams(window.location.search);
    const code = params.get("code");
    const returnedState = params.get("state");
    const expectedState = sessionStorage.getItem("strava_oauth_state");
    sessionStorage.removeItem("strava_oauth_state");
    window.history.replaceState({}, "", "/");

    if (!code || !returnedState || !expectedState || returnedState !== expectedState) {
      alert("Invalid or expired Strava OAuth state.");
      return;
    }

    api
      .POST("/myactivities/strava/oauth/callback", {
        params: { query: { code, state: returnedState } as any },
      })
      .then(({ error }) => {
        if (error) {
          alert("Failed to connect Strava account.");
          return;
        }
        qc.invalidateQueries({ queryKey: ["user-profile"] });
        qc.invalidateQueries({ queryKey: ["activities"] });
      })
      .catch(() => {
        alert("Failed to connect Strava account.");
      });
  }, [athlete, qc]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#282a36] flex items-center justify-center text-[#bd93f9]">
        <Loader2 className="w-8 h-8 animate-spin" />
      </div>
    );
  }

  if (!athlete) {
    return <AuthScreen />;
  }

  const handleOpenAddWorkout = (date?: Date) => {
    setSelectedAddDate(date);
    setIsAddWorkoutOpen(true);
  };

  return (
    <div className="min-h-screen bg-[#282a36] text-[#f8f8f2] flex flex-col pb-24">
      {/* Top Bar */}
      <header className="w-full border-b border-[#44475a]/60 bg-[#282a36]/90 backdrop-blur-md sticky top-0 z-30 px-4 py-3">
        <div className="max-w-4xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-1.5 rounded-md bg-[#bd93f9]/15 text-[#bd93f9] border border-[#bd93f9]/30">
              <Activity className="w-4 h-4" />
            </div>
            <div>
              <h1 className="text-sm font-semibold tracking-tight text-[#f8f8f2] leading-none">
                MyActivities
              </h1>
              <p className="text-[11px] text-[#6272a4] mt-0.5">{athlete.name || athlete.email}</p>
            </div>
          </div>

          <div className="text-xs font-mono text-[#6272a4]">
            {formatDateLabel(new Date(), true)}
          </div>
        </div>
      </header>

      {/* Main Calendar View */}
      <main className="flex-1">
        <CalendarStrip
          weekStart={activeWeekStart}
          onWeekStartChange={setActiveWeekStart}
          onOpenAI={() => setIsAIOpen(true)}
          onOpenAddWorkout={handleOpenAddWorkout}
        />
      </main>

      {/* Fixed Bottom Toolbar */}
      <BottomToolbar
        onOpenAI={() => setIsAIOpen(true)}
        onOpenAnalytics={() => setIsAnalyticsOpen(true)}
        onOpenAddWorkout={() => handleOpenAddWorkout()}
        onOpenSettings={() => setIsSettingsOpen(true)}
      />

      {/* Modals & Drawers */}
      <AIChatDrawer
        isOpen={isAIOpen}
        onClose={() => setIsAIOpen(false)}
        activeWeekStart={activeWeekStart}
      />
      <TrainingLoadDrawer isOpen={isAnalyticsOpen} onClose={() => setIsAnalyticsOpen(false)} />
      <SettingsDrawer isOpen={isSettingsOpen} onClose={() => setIsSettingsOpen(false)} />
      <WorkoutModal
        key={selectedAddDate ? selectedAddDate.toISOString() : "default"}
        isOpen={isAddWorkoutOpen}
        onClose={() => setIsAddWorkoutOpen(false)}
        defaultDate={selectedAddDate}
      />
    </div>
  );
};

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <Dashboard />
      </AuthProvider>
    </QueryClientProvider>
  );
}
