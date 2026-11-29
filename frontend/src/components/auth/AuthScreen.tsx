import React, { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { api, unwrap } from "../../api/client";
import { Activity, Dumbbell, ShieldCheck, Sparkles, ArrowRight, Loader2, ArrowLeft } from "lucide-react";
import { SportSelector } from "../../utils/sports";

type AuthMode = "login" | "register" | "forgot" | "reset";

export const AuthScreen: React.FC = () => {
  const { login, register } = useAuth();
  const [resetToken, setResetToken] = useState<string | null>(() =>
    new URLSearchParams(window.location.search).get("reset_token")
  );
  const [mode, setMode] = useState<AuthMode>(() =>
    new URLSearchParams(window.location.search).get("reset_token") ? "reset" : "login"
  );
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [name, setName] = useState("");
  const [preferredSports, setPreferredSports] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const switchMode = (next: AuthMode) => {
    setMode(next);
    setError(null);
    setNotice(null);
    setPassword("");
    setConfirmPassword("");
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);

    if ((mode === "register" || mode === "reset") && password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);
    try {
      if (mode === "login") {
        await login(email, password);
      } else if (mode === "register") {
        await register(
          email,
          password,
          name.trim() || undefined,
          preferredSports.length > 0 ? preferredSports : undefined
        );
      } else if (mode === "forgot") {
        const res = unwrap(
          await api.POST("/myactivities/auth/forgot-password", { body: { email } }),
          "Failed to send reset link"
        );
        setNotice(res.message);
      } else if (mode === "reset" && resetToken) {
        const res = unwrap(
          await api.POST("/myactivities/auth/reset-password", {
            body: { token: resetToken, new_password: password },
          }),
          "Failed to reset password"
        );
        window.history.replaceState({}, "", "/");
        setResetToken(null);
        setPassword("");
        setConfirmPassword("");
        setMode("login");
        setNotice(res.message);
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "An unexpected error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#282a36] text-[#f8f8f2] flex flex-col justify-center items-center p-4">
      {/* Brand Header */}
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2.5 bg-[#bd93f9]/15 border border-[#bd93f9]/30 rounded-md text-[#bd93f9]">
          <Activity className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-xl font-bold tracking-tight text-[#f8f8f2]">MyActivities</h1>
          <p className="text-xs text-[#6272a4] font-medium">Endurance Training & AI Periodization</p>
        </div>
      </div>

      {/* Auth Card */}
      <div className="w-full max-w-sm bg-[#1e1f29] border border-[#44475a] rounded-lg p-6 shadow-2xl">
        {mode === "login" || mode === "register" ? (
          <div className="flex rounded-md bg-[#282a36] p-1 mb-5 border border-[#44475a]/60">
            <button
              type="button"
              onClick={() => switchMode("login")}
              className={`flex-1 py-1.5 text-xs font-semibold rounded transition-all ${
                mode === "login" ? "bg-[#bd93f9] text-[#282a36]" : "text-[#6272a4] hover:text-[#f8f8f2]"
              }`}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => switchMode("register")}
              className={`flex-1 py-1.5 text-xs font-semibold rounded transition-all ${
                mode === "register" ? "bg-[#bd93f9] text-[#282a36]" : "text-[#6272a4] hover:text-[#f8f8f2]"
              }`}
            >
              Register
            </button>
          </div>
        ) : (
          <div className="mb-5 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-[#f8f8f2]">
              {mode === "forgot" ? "Reset Password" : "Set New Password"}
            </h2>
            <button
              type="button"
              onClick={() => {
                if (mode === "reset") {
                  window.history.replaceState({}, "", "/");
                  setResetToken(null);
                }
                switchMode("login");
              }}
              className="text-xs text-[#6272a4] hover:text-[#f8f8f2] flex items-center gap-1"
            >
              <ArrowLeft className="w-3 h-3" />
              <span>Back to Sign In</span>
            </button>
          </div>
        )}

        {error && (
          <div className="mb-4 p-2.5 rounded-md bg-[#ff5555]/15 border border-[#ff5555]/40 text-[#ff5555] text-xs font-medium">
            {error}
          </div>
        )}

        {notice && (
          <div className="mb-4 p-2.5 rounded-md bg-[#50fa7b]/15 border border-[#50fa7b]/40 text-[#50fa7b] text-xs font-medium">
            {notice}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3.5">
          {mode === "register" && (
            <div>
              <label className="block text-xs font-medium text-[#6272a4] mb-1">Athlete Name</label>
              <input
                type="text"
                placeholder="Alex Morgan"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full px-3 py-2 rounded-md bg-[#282a36] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9] transition-all"
              />
            </div>
          )}

          {(mode === "login" || mode === "register" || mode === "forgot") && (
            <div>
              <label className="block text-xs font-medium text-[#6272a4] mb-1">Email Address</label>
              <input
                type="email"
                required
                autoComplete="email"
                placeholder="athlete@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-3 py-2 rounded-md bg-[#282a36] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9] transition-all"
              />
            </div>
          )}

          {(mode === "login" || mode === "register" || mode === "reset") && (
            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="block text-xs font-medium text-[#6272a4]">
                  {mode === "reset" ? "New Password" : "Password"}
                </label>
                {mode === "login" && (
                  <button
                    type="button"
                    onClick={() => switchMode("forgot")}
                    className="text-[11px] text-[#8be9fd] hover:underline"
                  >
                    Forgot password?
                  </button>
                )}
              </div>
              <input
                type="password"
                required
                minLength={8}
                autoComplete={mode === "login" ? "current-password" : "new-password"}
                placeholder="Minimum 8 characters"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3 py-2 rounded-md bg-[#282a36] border border-[#44475a] text-[#f8f8f2] text-xs focus:outline-none focus:border-[#bd93f9] transition-all"
              />
            </div>
          )}

          {(mode === "register" || mode === "reset") && (
            <div>
              <label className="block text-xs font-medium text-[#6272a4] mb-1">
                {mode === "reset" ? "Re-enter New Password" : "Re-enter Password"}
              </label>
              <input
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
                placeholder="Re-enter password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className={`w-full px-3 py-2 rounded-md bg-[#282a36] border text-[#f8f8f2] text-xs focus:outline-none transition-all ${
                  confirmPassword && confirmPassword !== password
                    ? "border-[#ff5555] focus:border-[#ff5555]"
                    : "border-[#44475a] focus:border-[#bd93f9]"
                }`}
              />
              {confirmPassword && confirmPassword !== password && (
                <p className="mt-1 text-[11px] text-[#ff5555]">Passwords do not match.</p>
              )}
            </div>
          )}

          {mode === "register" && (
            <div>
              <label className="block text-xs font-medium text-[#6272a4] mb-1.5">
                What activities do you mostly do?
              </label>
              <SportSelector
                selectedSports={preferredSports}
                onChange={setPreferredSports}
                pillBgClass="bg-[#282a36]"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full mt-2 py-2 px-3 rounded-md bg-[#bd93f9] hover:bg-[#caa5fb] text-[#282a36] font-semibold text-xs transition-all flex items-center justify-center gap-1.5 disabled:opacity-50"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <>
                <span>
                  {mode === "login"
                    ? "Sign In"
                    : mode === "register"
                      ? "Create Account"
                      : mode === "forgot"
                        ? "Send Reset Link"
                        : "Update Password"}
                </span>
                <ArrowRight className="w-3.5 h-3.5" />
              </>
            )}
          </button>
        </form>

        {/* Feature Highlights */}
        <div className="mt-6 pt-4 border-t border-[#44475a]/60 grid grid-cols-3 gap-2 text-center text-[10px] text-[#6272a4]">
          <div className="flex flex-col items-center gap-1">
            <Sparkles className="w-3.5 h-3.5 text-[#bd93f9]" />
            <span>AI Periodization</span>
          </div>
          <div className="flex flex-col items-center gap-1">
            <Dumbbell className="w-3.5 h-3.5 text-[#50fa7b]" />
            <span>Strava Sync</span>
          </div>
          <div className="flex flex-col items-center gap-1">
            <ShieldCheck className="w-3.5 h-3.5 text-[#8be9fd]" />
            <span>Load Analytics</span>
          </div>
        </div>
      </div>
    </div>
  );
};
