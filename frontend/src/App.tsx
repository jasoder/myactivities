import React, { useEffect, useRef, useState } from "react";
import { QueryClient, QueryClientProvider, useQueryClient } from "@tanstack/react-query";
import { Analytics } from "@vercel/analytics/react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { AuthScreen } from "./components/auth/AuthScreen";
import { CalendarStrip } from "./components/calendar/CalendarStrip";
import { BottomToolbar } from "./components/layout/BottomToolbar";
import { AIChatDrawer } from "./components/chat/AIChatDrawer";
import { TrainingLoadDrawer } from "./components/analytics/TrainingLoadDrawer";
import { SettingsDrawer } from "./components/settings/SettingsDrawer";
import { WorkoutModal } from "./components/workout/WorkoutModal";
import { Activity, Loader2, RefreshCw } from "lucide-react";
import { formatDateLabel, getMonday } from "./utils/date";
import { api } from "./api/client";
import { useSyncStrava } from "./hooks/useQueries";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 2, // 2 minutes
      retry: 1,
    },
  },
});

const isStravaCallbackUrl = (pathname: string, params: URLSearchParams) =>
  pathname === "/strava-callback" ||
  (params.has("state") && (params.has("code") || params.has("error")));

const Dashboard: React.FC = () => {
  const { athlete, isLoading } = useAuth();
  const qc = useQueryClient();
  const syncMutation = useSyncStrava();
  const autoSyncedAthleteRef = useRef<string | null>(null);
  const [isAIOpen, setIsAIOpen] = useState(false);
  const [isAnalyticsOpen, setIsAnalyticsOpen] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isAddWorkoutOpen, setIsAddWorkoutOpen] = useState(false);
  const [selectedAddDate, setSelectedAddDate] = useState<Date | undefined>(undefined);
  const [activeWeekStart, setActiveWeekStart] = useState<Date>(() => getMonday(new Date()));

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (!athlete || !isStravaCallbackUrl(window.location.pathname, params)) return;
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
        params: { query: { code, state: returnedState } },
      })
      .then(async ({ error }) => {
        if (error) {
          alert("Failed to connect Strava account.");
          return;
        }
        qc.invalidateQueries({ queryKey: ["user-profile"] });
        try {
          await api.POST("/myactivities/strava/sync", {
            params: { query: { force: true, limit: 50 } },
          });
        } finally {
          qc.invalidateQueries({ queryKey: ["user-profile"] });
          qc.invalidateQueries({ queryKey: ["activities"] });
        }
      })
      .catch(() => {
        alert("Failed to connect Strava account.");
      });
  }, [athlete, qc]);

  useEffect(() => {
    if (!athlete?.id || !athlete.strava_connected) return;
    const params = new URLSearchParams(window.location.search);
    if (isStravaCallbackUrl(window.location.pathname, params)) return;
    if (autoSyncedAthleteRef.current === athlete.id) return;
    autoSyncedAthleteRef.current = athlete.id;

    api
      .POST("/myactivities/strava/sync", {
        params: { query: { force: false, limit: 50 } },
      })
      .then(({ error }) => {
        if (!error) {
          qc.invalidateQueries({ queryKey: ["activities"] });
          qc.invalidateQueries({ queryKey: ["training-load"] });
          qc.invalidateQueries({ queryKey: ["weekly-recap"] });
          qc.invalidateQueries({ queryKey: ["user-profile"] });
        }
      })
      .catch(() => {});
  }, [athlete?.id, athlete?.strava_connected, qc]);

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
    <div className="min-h-dvh bg-[#282a36] text-[#f8f8f2] flex flex-col pb-16">
      {/* Top Bar */}
      <header className="w-full h-12 sm:h-14 flex items-center border-b border-[#44475a]/60 bg-[#282a36]/90 backdrop-blur-md sticky top-0 z-30 px-3 sm:px-4">
        <div className="w-full max-w-4xl mx-auto flex items-center justify-between">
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

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => {
                if (athlete.strava_connected) {
                  syncMutation.mutate();
                } else {
                  qc.invalidateQueries({ queryKey: ["activities"] });
                  qc.invalidateQueries({ queryKey: ["training-load"] });
                  qc.invalidateQueries({ queryKey: ["weekly-recap"] });
                }
              }}
              disabled={syncMutation.isPending}
              title={athlete.strava_connected ? "Sync Strava & refresh activities" : "Refresh activities"}
              aria-label={athlete.strava_connected ? "Sync Strava and refresh" : "Refresh activities"}
              className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-md text-xs font-medium bg-[#44475a]/50 hover:bg-[#44475a] text-[#f8f8f2] border border-[#6272a4]/40 transition-colors disabled:opacity-50"
            >
              <RefreshCw
                className={`w-3.5 h-3.5 text-[#8be9fd] ${syncMutation.isPending ? "animate-spin" : ""}`}
              />
              <span>{syncMutation.isPending ? "Syncing..." : "Refresh"}</span>
            </button>
            <div className="text-xs font-mono text-[#6272a4] hidden sm:block">
              {formatDateLabel(new Date(), true)}
            </div>
          </div>
        </div>
      </header>

      {/* Main Calendar View */}
      <main className="flex-1 flex flex-col">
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
        <Analytics />
      </AuthProvider>
    </QueryClientProvider>
  );
}
