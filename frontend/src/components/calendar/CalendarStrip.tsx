import React, { useState, useRef } from "react";
import { useQueryClient } from "@tanstack/react-query";
import {
  ChevronLeft,
  ChevronRight,
  RotateCcw,
  Sparkles,
  Plus,
  CheckCircle2,
  AlertCircle,
  CalendarDays,
  ArrowUp,
  ArrowDown,
  ArrowUpDown,
} from "lucide-react";
import { api, unwrap } from "../../api/client";
import { getSportIcon } from "../../utils/sports";
import { useActivities } from "../../hooks/useQueries";
import { WorkoutDetailInline } from "../workout/WorkoutDetailInline";
import {
  getMonday,
  addDays,
  buildDayShiftUpdate,
  buildTimestampUpdate,
  formatISODate,
  formatDateLabel,
  isSameDay,
  DAY_NAMES
} from "../../utils/date";

interface CalendarStripProps {
  weekStart: Date;
  onWeekStartChange: (nextMonday: Date) => void;
  onOpenAI: () => void;
  onOpenAddWorkout: (date: Date) => void;
}

export const CalendarStrip: React.FC<CalendarStripProps> = ({
  weekStart: currentMonday,
  onWeekStartChange,
  onOpenAI,
  onOpenAddWorkout,
}) => {
  const [expandedActivityId, setExpandedActivityId] = useState<string | null>(null);
  const [isMoveMode, setIsMoveMode] = useState(false);
  const [isReordering, setIsReordering] = useState(false);
  const [lastMovedId, setLastMovedId] = useState<string | null>(null);
  const [slideDir, setSlideDir] = useState<"next" | "prev" | null>(null);
  const movedTimerRef = useRef<number | null>(null);
  const queryClient = useQueryClient();

  // Swipe gesture tracking
  const touchStartX = useRef<number | null>(null);
  const touchEndX = useRef<number | null>(null);

  const sunday = addDays(currentMonday, 6);
  const startDateStr = formatISODate(currentMonday);
  const endDateStr = formatISODate(sunday);

  const { data: events = [], isLoading } = useActivities(startDateStr, endDateStr);

  const isCurrentWeek = isSameDay(currentMonday, getMonday(new Date()));

  const handlePrevWeek = () => {
    setSlideDir("prev");
    onWeekStartChange(addDays(currentMonday, -7));
    setExpandedActivityId(null);
  };

  const handleNextWeek = () => {
    setSlideDir("next");
    onWeekStartChange(addDays(currentMonday, 7));
    setExpandedActivityId(null);
  };

  const handleResetToday = () => {
    const todayMonday = getMonday(new Date());
    setSlideDir(todayMonday.getTime() >= currentMonday.getTime() ? "next" : "prev");
    onWeekStartChange(todayMonday);
    setExpandedActivityId(null);
  };

  const handleMoveEvent = async (
    dayEventsList: typeof events,
    idx: number,
    direction: -1 | 1
  ) => {
    if (isReordering) return;
    const current = dayEventsList[idx];
    if (current.status === "completed") return;
    setIsReordering(true);
    try {
      setLastMovedId(current.id);
      if (movedTimerRef.current) window.clearTimeout(movedTimerRef.current);
      movedTimerRef.current = window.setTimeout(() => setLastMovedId(null), 650);
      const targetIdx = idx + direction;
      const neighbor =
        targetIdx >= 0 && targetIdx < dayEventsList.length ? dayEventsList[targetIdx] : null;
      const canSwapInDay = neighbor !== null && neighbor.status !== "completed";

      const patchActivity = async (activityId: string, body: ReturnType<typeof buildTimestampUpdate>) =>
        unwrap(
          await api.PUT("/myactivities/activities/{activity_id}", {
            params: { path: { activity_id: activityId } },
            body,
          }),
          "Failed to move activity"
        );

      if (!canSwapInDay) {
        const updateBody = buildDayShiftUpdate(current.date, current.status, direction);
        queryClient.setQueryData<typeof events>(["activities", startDateStr, endDateStr], (old) =>
          (old || [])
            .map((ev) => (ev.id === current.id ? { ...ev, date: updateBody.planned_date } : ev))
            .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
        );
        await patchActivity(current.id, updateBody);
      } else {
        const curMs = new Date(current.date).getTime();
        const nbrMs = new Date(neighbor.date).getTime();

        if (curMs !== nbrMs) {
          queryClient.setQueryData<typeof events>(["activities", startDateStr, endDateStr], (old) =>
            (old || [])
              .map((ev) => {
                if (ev.id === current.id) return { ...ev, date: neighbor.date };
                if (ev.id === neighbor.id) return { ...ev, date: current.date };
                return ev;
              })
              .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
          );
          await Promise.all([
            patchActivity(current.id, buildTimestampUpdate(neighbor.date, current.status)),
            patchActivity(neighbor.id, buildTimestampUpdate(current.date, neighbor.status)),
          ]);
        } else {
          const movableDay = dayEventsList.filter((e) => e.status !== "completed");
          const mIdx = movableDay.findIndex((e) => e.id === current.id);
          const mTarget = movableDay.findIndex((e) => e.id === neighbor.id);
          const reordered = [...movableDay];
          [reordered[mIdx], reordered[mTarget]] = [reordered[mTarget], reordered[mIdx]];
          const dayStr = formatISODate(new Date(current.date));
          const slotMap = new Map(
            reordered.map((item, slotIdx) => [
              item.id,
              `${dayStr}T${String(10 + slotIdx).padStart(2, "0")}:00:00Z`,
            ])
          );
          queryClient.setQueryData<typeof events>(["activities", startDateStr, endDateStr], (old) =>
            (old || [])
              .map((ev) => (slotMap.has(ev.id) ? { ...ev, date: slotMap.get(ev.id)! } : ev))
              .sort((a, b) => new Date(a.date).getTime() - new Date(b.date).getTime())
          );
          await Promise.all(
            reordered.map((item) =>
              patchActivity(item.id, buildTimestampUpdate(slotMap.get(item.id)!, item.status))
            )
          );
        }
      }

      await queryClient.invalidateQueries({ queryKey: ["activities"] });
    } finally {
      setIsReordering(false);
    }
  };

  // Touch Swipe handlers
  const handleTouchStart = (e: React.TouchEvent) => {
    touchStartX.current = e.targetTouches[0].clientX;
  };

  const handleTouchMove = (e: React.TouchEvent) => {
    touchEndX.current = e.targetTouches[0].clientX;
  };

  const handleTouchEnd = () => {
    if (!touchStartX.current || !touchEndX.current) return;
    const diff = touchStartX.current - touchEndX.current;
    if (diff > 50) {
      handleNextWeek(); // swiped left
    } else if (diff < -50) {
      handlePrevWeek(); // swiped right
    }
    touchStartX.current = null;
    touchEndX.current = null;
  };

  const days = Array.from({ length: 7 }).map((_, idx) => addDays(currentMonday, idx));

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "completed":
        return (
          <span className="text-[10px] text-[#50fa7b] bg-[#50fa7b]/10 border border-[#50fa7b]/30 px-1.5 py-0.5 rounded font-mono flex items-center gap-1">
            <CheckCircle2 className="w-2.5 h-2.5" /> Done
          </span>
        );
      case "missed":
        return (
          <span className="text-[10px] text-[#ff5555] bg-[#ff5555]/10 border border-[#ff5555]/30 px-1.5 py-0.5 rounded font-mono flex items-center gap-1">
            <AlertCircle className="w-2.5 h-2.5" /> Missed
          </span>
        );
      case "modified":
        return (
          <span className="text-[10px] text-[#ffb86c] bg-[#ffb86c]/10 border border-[#ffb86c]/30 px-1.5 py-0.5 rounded font-mono">
            Modified
          </span>
        );
      default:
        return (
          <span className="text-[10px] text-[#8be9fd] bg-[#8be9fd]/10 border border-[#8be9fd]/30 px-1.5 py-0.5 rounded font-mono">
            Planned
          </span>
        );
    }
  };

  return (
    <div
      className="w-full max-w-4xl mx-auto px-3 sm:px-4 pt-1 sm:pt-2 pb-2 sm:pb-3 flex-1 flex flex-col"
      onTouchStart={handleTouchStart}
      onTouchMove={handleTouchMove}
      onTouchEnd={handleTouchEnd}
    >
      {/* Calendar Header Navigation */}
      <div className="sticky top-12 sm:top-14 z-20 bg-[#282a36]/95 backdrop-blur-md -mx-3 sm:-mx-4 px-3 sm:px-4 py-1.5 sm:py-2.5 mb-1.5 sm:mb-2.5 border-b border-[#44475a]/40 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <CalendarDays className="w-4 h-4 text-[#bd93f9]" />
          <h2 className="text-sm sm:text-base font-semibold text-[#f8f8f2]">
            {formatDateLabel(currentMonday)} – {formatDateLabel(sunday)}
          </h2>
          {!isCurrentWeek && (
            <button
              onClick={handleResetToday}
              className="ml-2 px-2 py-0.5 rounded-md bg-[#44475a]/60 hover:bg-[#44475a] text-[11px] font-mono text-[#8be9fd] flex items-center gap-1 transition-all border border-[#44475a]"
            >
              <RotateCcw className="w-3 h-3" />
              Today
            </button>
          )}
        </div>

        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={() => setIsMoveMode((v) => !v)}
            aria-label={isMoveMode ? "Done moving activities" : "Edit activity days"}
            className={`px-2 py-1 rounded-md text-xs font-medium flex items-center gap-1 border transition-all mr-1 ${
              isMoveMode
                ? "bg-[#bd93f9] text-[#282a36] border-[#bd93f9]"
                : "bg-[#44475a]/40 hover:bg-[#44475a] text-[#f8f8f2] border-[#44475a]/60"
            }`}
          >
            <ArrowUpDown className="w-3.5 h-3.5" />
            <span>{isMoveMode ? "Done" : "Edit"}</span>
          </button>
          <button
            onClick={handlePrevWeek}
            aria-label="Previous week"
            className="p-1.5 rounded-md bg-[#44475a]/40 hover:bg-[#44475a] text-[#f8f8f2] transition-all border border-[#44475a]/60"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button
            onClick={handleNextWeek}
            aria-label="Next week"
            className="p-1.5 rounded-md bg-[#44475a]/40 hover:bg-[#44475a] text-[#f8f8f2] transition-all border border-[#44475a]/60"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* 7-Day Microcycle Strip */}
      <div className="flex-1 flex flex-col overflow-x-hidden">
        <div
          key={startDateStr}
          className={`flex-1 flex flex-col gap-1 sm:gap-1.5 ${
            slideDir === "next"
              ? "animate-week-slide-next"
              : slideDir === "prev"
                ? "animate-week-slide-prev"
                : ""
          }`}
        >
        {days.map((dayDate, dayIdx) => {
          const isToday = isSameDay(dayDate, new Date());
          const dateISO = formatISODate(dayDate);

          // Find activities matching this day
          const dayEvents = events.filter((ev) => {
            const evDate = new Date(ev.date);
            return isSameDay(evDate, dayDate);
          });

          return (
            <div
              key={dateISO}
              className={`flex-1 min-h-[2.6rem] sm:min-h-[3.25rem] flex flex-col justify-center rounded-lg border transition-all ${
                isToday
                  ? "bg-[#44475a]/30 border-[#bd93f9]/50 shadow-sm"
                  : "bg-[#44475a]/15 border-[#44475a]/50 hover:border-[#6272a4]/50"
              } px-2 py-1 sm:px-2.5 sm:py-2`}
            >
              <div className="flex items-center justify-between gap-2">
                {/* Day Header Info */}
                <div className="flex items-center gap-1.5 sm:gap-2 min-w-0">
                  <div
                    className={`w-6 h-6 sm:w-7 sm:h-7 shrink-0 rounded-md flex flex-col items-center justify-center font-mono font-bold transition-all ${
                      isToday
                        ? "bg-[#bd93f9] text-[#282a36]"
                        : "bg-[#1e1f29] text-[#6272a4] border border-[#44475a]/60"
                    }`}
                  >
                    <span className="text-[8px] sm:text-[9px] uppercase leading-none font-semibold">
                      {DAY_NAMES[dayIdx]}
                    </span>
                    <span className="text-[10px] sm:text-[11px] leading-none mt-0.5">{dayDate.getDate()}</span>
                  </div>

                  <span className="text-[11px] sm:text-xs font-mono text-[#6272a4] shrink-0">
                    {formatDateLabel(dayDate)}
                  </span>

                  {dayEvents.length === 0 && (
                    <span className="text-[10px] sm:text-[11px] text-[#6272a4]/70 italic truncate">
                      · Rest
                    </span>
                  )}
                </div>

                {/* Day Add Workout Trigger */}
                <button
                  onClick={() => onOpenAddWorkout(dayDate)}
                  className="p-1 sm:px-1.5 sm:py-1 rounded text-[#6272a4] hover:text-[#bd93f9] hover:bg-[#44475a]/50 transition-all text-xs flex items-center gap-1 border border-transparent hover:border-[#44475a] shrink-0"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline text-[11px]">Add</span>
                </button>
              </div>

              {/* Day Workouts Cards */}
              {dayEvents.length > 0 && (
                <div className="mt-1 sm:mt-1.5 space-y-1">
                  {dayEvents.map((event, eventIdx) => {
                    const isExpanded = expandedActivityId === event.id;
                    const durationMin = event.data?.duration_s
                      ? Math.round(event.data.duration_s / 60)
                      : null;
                    const distanceKm = event.data?.distance_m
                      ? (event.data.distance_m / 1000).toFixed(1)
                      : null;

                    return (
                      <div
                        key={event.id}
                        className={`w-full rounded-md ${
                          lastMovedId === event.id ? "animate-activity-moved" : ""
                        }`}
                      >
                        <div className="flex items-center gap-1.5">
                          <button
                            type="button"
                            onClick={() => setExpandedActivityId(isExpanded ? null : event.id)}
                            className={`flex-1 min-w-0 text-left px-2 py-1 sm:px-2.5 sm:py-1.5 rounded-md border transition-all flex items-center justify-between gap-2 sm:gap-3 ${
                              isExpanded
                                ? "bg-[#1e1f29] border-[#bd93f9]/70 shadow-sm"
                                : "bg-[#1e1f29]/70 border-[#44475a]/60 hover:bg-[#1e1f29] hover:border-[#6272a4]/70"
                            }`}
                          >
                            <div className="flex items-center gap-2 min-w-0">
                              <div className="p-1 rounded bg-[#44475a]/40 shrink-0">
                                {getSportIcon(event.type, event.title)}
                              </div>
                              <div className="truncate flex items-center gap-2">
                                <p className="text-xs font-medium text-[#f8f8f2] truncate">
                                  {event.title || "Untitled Activity"}
                                </p>
                                {(durationMin || distanceKm) && (
                                  <div className="flex items-center gap-1.5 text-[10px] font-mono text-[#6272a4] shrink-0">
                                    {durationMin ? <span>{durationMin}m</span> : null}
                                    {distanceKm ? <span>{distanceKm}km</span> : null}
                                  </div>
                                )}
                              </div>
                            </div>

                            <div className="shrink-0">{getStatusBadge(event.status)}</div>
                          </button>

                          {isMoveMode && event.status !== "completed" && (
                            <div className="flex items-center rounded-md border border-[#44475a] bg-[#1e1f29] overflow-hidden shrink-0">
                              <button
                                type="button"
                                disabled={isReordering}
                                onClick={() => handleMoveEvent(dayEvents, eventIdx, -1)}
                                title={eventIdx > 0 ? "Move up in day" : "Move to previous day"}
                                aria-label={eventIdx > 0 ? "Move up in day" : "Move to previous day"}
                                className="p-1.5 text-[#8be9fd] hover:bg-[#44475a]/60 border-r border-[#44475a]/60 disabled:opacity-50"
                              >
                                <ArrowUp className="w-3.5 h-3.5" />
                              </button>
                              <button
                                type="button"
                                disabled={isReordering}
                                onClick={() => handleMoveEvent(dayEvents, eventIdx, 1)}
                                title={
                                  eventIdx < dayEvents.length - 1
                                    ? "Move down in day"
                                    : "Move to next day"
                                }
                                aria-label={
                                  eventIdx < dayEvents.length - 1
                                    ? "Move down in day"
                                    : "Move to next day"
                                }
                                className="p-1.5 text-[#8be9fd] hover:bg-[#44475a]/60 disabled:opacity-50"
                              >
                                <ArrowDown className="w-3.5 h-3.5" />
                              </button>
                            </div>
                          )}
                        </div>

                        {/* Inline Detail Expansion */}
                        {isExpanded && (
                          <WorkoutDetailInline
                            activityId={event.id}
                            onClose={() => setExpandedActivityId(null)}
                          />
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
        </div>
      </div>

      {/* Empty State Banner (if entire week has 0 events) */}
      {!isLoading && events.length === 0 && (
        <div className="mt-6 p-5 rounded-lg bg-[#44475a]/15 border border-[#bd93f9]/20 text-center space-y-3">
          <div className="w-9 h-9 mx-auto rounded-md bg-[#bd93f9]/15 flex items-center justify-center text-[#bd93f9] border border-[#bd93f9]/30">
            <Sparkles className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-xs font-semibold text-[#f8f8f2]">No workouts scheduled this week</h3>
            <p className="text-[11px] text-[#6272a4] mt-1 max-w-sm mx-auto">
              Tap "AI Coach" in the bottom dock to generate a periodized training block, or log an activity manually.
            </p>
          </div>
          <button
            onClick={onOpenAI}
            className="px-3.5 py-1.5 rounded-md bg-[#bd93f9] text-[#282a36] font-medium text-xs transition-all hover:bg-[#caa5fb]"
          >
            Plan with AI Coach
          </button>
        </div>
      )}
    </div>
  );
};
