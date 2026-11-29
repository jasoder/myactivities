import React, { useState } from "react";
import { Check, CheckCircle2, Gauge, LogOut, Save, Sliders, Target, User } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import {
  useSyncStrava,
  useTrainingPreferences,
  useUpdatePreferences,
  useUpdateProfile,
} from "../../hooks/useQueries";
import { api } from "../../api/client";
import { ModalDrawer } from "../layout/ModalDrawer";
import { GoalsTab, type SettingsFormState } from "./GoalsTab";
import { MetricsTab } from "./MetricsTab";
import { IntegrationsTab } from "./IntegrationsTab";

interface SettingsDrawerProps {
  isOpen: boolean;
  onClose: () => void;
}

const buildInitialForm = (
  athlete: ReturnType<typeof useAuth>["athlete"],
  preferences: ReturnType<typeof useTrainingPreferences>["data"]
): SettingsFormState => ({
  athleteName: athlete?.name || "",
  weeklyHours: athlete?.weekly_training_hours ?? "",
  maxDaysPerWeek: preferences?.max_days_per_week ?? 6,
  restDays: preferences?.rest_day_preference || ["Monday"],
  selectedSports: athlete?.preferred_sports ?? [],
  splitNotes: preferences?.split_notes || "",
  weightKg: athlete?.weight ?? "",
  ftpWatts: athlete?.ftp ?? "",
  maxHrBpm: athlete?.max_hr ?? "",
  lthrBpm: athlete?.lthr ?? "",
  thresholdPaceMinKm: athlete?.threshold_pace ?? "",
});

const toNum = (v: number | "") => (v === "" ? undefined : Number(v));

export const SettingsDrawer: React.FC<SettingsDrawerProps> = ({ isOpen, onClose }) => {
  const { athlete } = useAuth();
  const { data: preferences } = useTrainingPreferences(isOpen);

  return (
    <ModalDrawer
      isOpen={isOpen}
      onClose={onClose}
      title="Athlete Profile & Settings"
      subtitle={athlete?.email}
      icon={<User className="w-4 h-4" />}
      panelClassName="max-w-lg rounded-t-lg sm:rounded-lg flex flex-col h-[85dvh] sm:h-[650px] max-h-[90dvh]"
    >
      <SettingsForm
        key={`${athlete?.updated_at ?? ""}-${preferences?.updated_at ?? ""}`}
        onClose={onClose}
        preferences={preferences}
      />
    </ModalDrawer>
  );
};

const SettingsForm: React.FC<{
  onClose: () => void;
  preferences: ReturnType<typeof useTrainingPreferences>["data"];
}> = ({ onClose, preferences }) => {
  const { athlete, logout, refreshProfile } = useAuth();
  const syncMutation = useSyncStrava();
  const updatePreferencesMutation = useUpdatePreferences();
  const updateProfileMutation = useUpdateProfile();

  const [activeTab, setActiveTab] = useState<"goals" | "metrics" | "integrations">("goals");
  const [form, setForm] = useState<SettingsFormState>(() => buildInitialForm(athlete, preferences));
  const [isSaved, setIsSaved] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const setField = <K extends keyof SettingsFormState>(key: K, value: SettingsFormState[K]) =>
    setForm((prev) => ({ ...prev, [key]: value }));

  const toggleRestDay = (value: string) =>
    setForm((prev) => ({
      ...prev,
      restDays: prev.restDays.includes(value)
        ? prev.restDays.filter((item) => item !== value)
        : [...prev.restDays, value],
    }));

  const isStravaConnected = Boolean(athlete?.strava_connected);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await updateProfileMutation.mutateAsync({
        name: form.athleteName.trim() || undefined,
        weekly_training_hours: toNum(form.weeklyHours),
        weight: toNum(form.weightKg),
        ftp: toNum(form.ftpWatts),
        max_hr: toNum(form.maxHrBpm),
        lthr: toNum(form.lthrBpm),
        threshold_pace: toNum(form.thresholdPaceMinKm),
        preferred_sports: form.selectedSports,
      });

      await updatePreferencesMutation.mutateAsync({
        max_days_per_week: Number(form.maxDaysPerWeek),
        rest_day_preference: form.restDays,
        split_notes: form.splitNotes.trim() || undefined,
      });

      setIsSaved(true);
      setTimeout(() => setIsSaved(false), 2500);
    } catch {
      alert("Failed to save changes. Please check input values.");
    }
  };

  const handleConnectStrava = async () => {
    try {
      const redirectUri = `${window.location.origin}/`;
      const nonce = crypto.randomUUID();
      const { data, error } = await api.GET("/myactivities/strava/auth-url", {
        params: { query: { redirect_uri: redirectUri, nonce } },
      });
      if (error) {
        alert("Failed to obtain Strava authorization link");
        return;
      }
      const payload = data as { auth_url?: string; state?: string } | undefined;
      if (!payload?.auth_url || !payload?.state) {
        alert("Failed to obtain Strava authorization link");
        return;
      }
      const parsed = new URL(payload.auth_url);
      if (
        parsed.protocol !== "https:" ||
        parsed.hostname !== "www.strava.com" ||
        parsed.pathname !== "/oauth/authorize"
      ) {
        alert("Invalid Strava authorization URL");
        return;
      }
      sessionStorage.setItem("strava_oauth_state", payload.state);
      window.location.assign(parsed.toString());
    } catch {
      alert("Error initiating Strava connection");
    }
  };

  const handleDisconnectStrava = async () => {
    if (!confirm("Are you sure you want to disconnect Strava?")) return;
    try {
      await api.DELETE("/myactivities/user/strava");
      await refreshProfile();
    } catch {
      alert("Failed to disconnect Strava");
    }
  };

  const handleDeleteAccount = async () => {
    if (!confirm("Delete your account and all workouts permanently? This cannot be undone.")) return;
    setIsDeleting(true);
    try {
      const { error } = await api.DELETE("/myactivities/user");
      if (error) {
        alert("Failed to delete account");
        return;
      }
      logout();
      onClose();
    } catch {
      alert("Failed to delete account");
    } finally {
      setIsDeleting(false);
    }
  };

  const tabs = [
    { key: "goals" as const, label: "Goals & Preferences", icon: <Target className="w-3.5 h-3.5" />, active: "border-[#bd93f9] text-[#bd93f9]" },
    { key: "metrics" as const, label: "Metrics", icon: <Gauge className="w-3.5 h-3.5" />, active: "border-[#8be9fd] text-[#8be9fd]" },
    { key: "integrations" as const, label: "Integrations", icon: <Sliders className="w-3.5 h-3.5" />, active: "border-[#ff5555] text-[#ff5555]" },
  ];

  return (
    <>
      <div className="flex border-b border-[#44475a]/60 px-5 pt-2 bg-[#282a36] gap-2">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            type="button"
            onClick={() => setActiveTab(tab.key)}
            className={`pb-2.5 px-2 text-xs font-medium border-b-2 flex items-center gap-1.5 transition-all ${
              activeTab === tab.key
                ? tab.active
                : "border-transparent text-[#6272a4] hover:text-[#f8f8f2]"
            }`}
          >
            {tab.icon}
            <span>{tab.label}</span>
          </button>
        ))}
      </div>

      <form onSubmit={handleSave} className="flex-1 flex flex-col min-h-0">
        <div className="flex-1 overflow-y-auto p-5 space-y-5">
          {activeTab === "goals" && (
            <GoalsTab form={form} setField={setField} toggleRestDay={toggleRestDay} />
          )}
          {activeTab === "metrics" && <MetricsTab form={form} setField={setField} />}
          {activeTab === "integrations" && (
            <IntegrationsTab
              isStravaConnected={isStravaConnected}
              isSyncing={syncMutation.isPending}
              isDeleting={isDeleting}
              onConnectStrava={handleConnectStrava}
              onSyncNow={() => syncMutation.mutate()}
              onDisconnectStrava={handleDisconnectStrava}
              onDeleteAccount={handleDeleteAccount}
            />
          )}
        </div>

        <div className="px-5 py-3.5 border-t border-[#44475a]/60 bg-[#282a36] flex items-center justify-between gap-3 shrink-0">
          <div className="flex items-center gap-3">
            <button
              type="submit"
              disabled={updateProfileMutation.isPending || updatePreferencesMutation.isPending}
              className={`px-4 py-2 rounded-md text-xs font-medium flex items-center gap-1.5 transition-all ${
                isSaved
                  ? "bg-[#50fa7b] text-[#282a36]"
                  : "bg-[#bd93f9] hover:bg-[#caa5fb] text-[#282a36]"
              }`}
            >
              {isSaved ? (
                <>
                  <Check className="w-3.5 h-3.5" />
                  <span>Saved</span>
                </>
              ) : (
                <>
                  <Save className="w-3.5 h-3.5" />
                  <span>Save Changes</span>
                </>
              )}
            </button>
            {isSaved && (
              <span className="text-xs font-medium text-[#50fa7b] flex items-center gap-1">
                <CheckCircle2 className="w-3.5 h-3.5" />
                <span>Settings saved</span>
              </span>
            )}
          </div>

          <button
            type="button"
            onClick={() => {
              logout();
              onClose();
            }}
            className="px-3 py-2 rounded-md text-xs text-[#ff5555] hover:bg-[#ff5555]/15 transition-all flex items-center gap-1.5"
          >
            <LogOut className="w-3.5 h-3.5" />
            <span>Sign Out</span>
          </button>
        </div>
      </form>
    </>
  );
};
