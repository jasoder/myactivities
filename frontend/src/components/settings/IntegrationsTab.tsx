import React from "react";
import { CheckCircle2, ExternalLink, RefreshCw, Trash2, Unlink } from "lucide-react";

interface IntegrationsTabProps {
  isStravaConnected: boolean;
  isSyncing: boolean;
  isDeleting: boolean;
  onConnectStrava: () => void;
  onSyncNow: () => void;
  onDisconnectStrava: () => void;
  onDeleteAccount: () => void;
}

export const IntegrationsTab: React.FC<IntegrationsTabProps> = ({
  isStravaConnected,
  isSyncing,
  isDeleting,
  onConnectStrava,
  onSyncNow,
  onDisconnectStrava,
  onDeleteAccount,
}) => (
  <div className="space-y-4">
    <div className="p-4 rounded-md bg-[#1e1f29] border border-[#44475a] space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-md bg-[#ff5555]/15 text-[#ff5555] font-bold text-xs flex items-center justify-center border border-[#ff5555]/30">
            S
          </div>
          <div>
            <p className="text-xs font-semibold text-[#f8f8f2]">Strava Integration</p>
            <p className="text-[11px] text-[#6272a4]">
              {isStravaConnected
                ? "Connected & Synchronized"
                : "Connect to sync completed workouts"}
            </p>
          </div>
        </div>

        {isStravaConnected ? (
          <span className="px-2 py-0.5 rounded text-[10px] font-mono text-[#50fa7b] bg-[#50fa7b]/15 border border-[#50fa7b]/30 flex items-center gap-1">
            <CheckCircle2 className="w-3 h-3" /> Synced
          </span>
        ) : (
          <button
            type="button"
            onClick={onConnectStrava}
            className="px-3 py-1.5 rounded-md bg-[#ff5555] hover:bg-[#ff6e6e] text-white text-xs font-medium flex items-center gap-1 transition-all"
          >
            <span>Connect</span>
            <ExternalLink className="w-3 h-3" />
          </button>
        )}
      </div>

      {isStravaConnected && (
        <div className="pt-3 border-t border-[#44475a]/40 flex items-center justify-between">
          <button
            type="button"
            onClick={onSyncNow}
            disabled={isSyncing}
            className="px-3 py-1.5 rounded-md bg-[#44475a]/60 hover:bg-[#44475a] text-xs font-medium text-[#f8f8f2] flex items-center gap-1.5 transition-all disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isSyncing ? "animate-spin" : ""}`} />
            <span>{isSyncing ? "Syncing..." : "Sync Now"}</span>
          </button>

          <button
            type="button"
            onClick={onDisconnectStrava}
            className="text-xs text-[#ff5555]/80 hover:text-[#ff5555] flex items-center gap-1 transition-all"
          >
            <Unlink className="w-3.5 h-3.5" />
            <span>Disconnect</span>
          </button>
        </div>
      )}
    </div>

    <div className="p-4 rounded-md bg-[#1e1f29] border border-[#ff5555]/30 flex items-center justify-between gap-3">
      <div>
        <p className="text-xs font-semibold text-[#f8f8f2]">Delete Account</p>
        <p className="text-[11px] text-[#6272a4]">
          Permanently remove your profile, plans, and activity history.
        </p>
      </div>
      <button
        type="button"
        onClick={onDeleteAccount}
        disabled={isDeleting}
        className="px-3 py-1.5 rounded-md bg-[#ff5555]/15 hover:bg-[#ff5555] text-[#ff5555] hover:text-white border border-[#ff5555]/40 text-xs font-medium flex items-center gap-1.5 transition-all shrink-0 disabled:opacity-50"
      >
        <Trash2 className="w-3.5 h-3.5" />
        <span>{isDeleting ? "Deleting..." : "Delete"}</span>
      </button>
    </div>
  </div>
);
