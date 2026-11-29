export interface paths {
    "/myactivities/auth/register": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Register Endpoint
         * @description Register a new athlete with email and password.
         */
        post: operations["register_endpoint_myactivities_auth_register_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/auth/login": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Login Endpoint
         * @description Authenticate athlete with email and password.
         */
        post: operations["login_endpoint_myactivities_auth_login_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/auth/forgot-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Forgot Password Endpoint
         * @description Send a password reset link if an account exists for the provided email.
         */
        post: operations["forgot_password_endpoint_myactivities_auth_forgot_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/auth/reset-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Reset Password Endpoint
         * @description Reset athlete password using a valid single-use reset token.
         */
        post: operations["reset_password_endpoint_myactivities_auth_reset_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/user": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Current User Profile
         * @description Get profile of the currently authenticated user.
         */
        get: operations["get_current_user_profile_myactivities_user_get"];
        /**
         * Update Current User Profile
         * @description Update profile of the currently authenticated user.
         */
        put: operations["update_current_user_profile_myactivities_user_put"];
        post?: never;
        /**
         * Delete Current User Account
         * @description Delete the authenticated user's account and associated data.
         */
        delete: operations["delete_current_user_account_myactivities_user_delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/user/strava": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        /**
         * Disconnect User Strava
         * @description Disconnect Strava integration from the authenticated user's account.
         */
        delete: operations["disconnect_user_strava_myactivities_user_strava_delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/user/preferences": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get User Training Preferences
         * @description Get training preferences for the authenticated user.
         */
        get: operations["get_user_training_preferences_myactivities_user_preferences_get"];
        /**
         * Update User Training Preferences
         * @description Update training preferences for the authenticated user.
         */
        put: operations["update_user_training_preferences_myactivities_user_preferences_put"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/user/activities": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Current User Activities
         * @description Get activity events for the authenticated user within the date range (for calendar view).
         */
        get: operations["get_current_user_activities_myactivities_user_activities_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/activities/": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Create Activity Endpoint
         * @description Create a new planned or completed activity for the authenticated athlete.
         */
        post: operations["create_activity_endpoint_myactivities_activities__post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/activities/detail/{activity_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Activity Detail Endpoint */
        get: operations["get_activity_detail_endpoint_myactivities_activities_detail__activity_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/activities/{activity_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /** Update Activity Endpoint */
        put: operations["update_activity_endpoint_myactivities_activities__activity_id__put"];
        post?: never;
        /** Delete Activity Endpoint */
        delete: operations["delete_activity_endpoint_myactivities_activities__activity_id__delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/strava/auth-url": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Strava Auth Url
         * @description Get Strava OAuth authorization URL with signed state bound to the authenticated user.
         */
        get: operations["get_strava_auth_url_myactivities_strava_auth_url_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/strava/oauth/callback": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Strava Oauth Callback
         * @description Handle Strava OAuth callback for the authenticated athlete.
         */
        post: operations["strava_oauth_callback_myactivities_strava_oauth_callback_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/strava/sync": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Sync Strava Activities
         * @description Sync Strava activities for the authenticated athlete.
         */
        post: operations["sync_strava_activities_myactivities_strava_sync_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/strava/webhook": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Strava Webhook Subscription
         * @description Strava Webhook subscription challenge verification.
         */
        get: operations["strava_webhook_subscription_myactivities_strava_webhook_get"];
        put?: never;
        /**
         * Strava Webhook Event
         * @description Receive push events from Strava and trigger activity sync.
         */
        post: operations["strava_webhook_event_myactivities_strava_webhook_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/ai/training-load": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Training Load
         * @description Calculate historical training load for the authenticated athlete.
         */
        get: operations["get_training_load_myactivities_ai_training_load_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/ai/generate-plan": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Generate Plan Preview
         * @description Generate an AI adaptive training plan preview (1 to 60 days) or answer a coaching question.
         */
        post: operations["generate_plan_preview_myactivities_ai_generate_plan_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/ai/confirm-plan": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Confirm Plan Endpoint
         * @description Confirm and write the AI generated plan and removals to DB for the authenticated athlete.
         */
        post: operations["confirm_plan_endpoint_myactivities_ai_confirm_plan_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/myactivities/ai/weekly-recap": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get Weekly Recap Endpoint
         * @description Generate recap comparing planned vs completed activities.
         */
        get: operations["get_weekly_recap_endpoint_myactivities_ai_weekly_recap_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
}
export type webhooks = Record<string, never>;
export interface components {
    schemas: {
        /** ActivitiesEntry */
        ActivitiesEntry: {
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Date
             * Format: date-time
             */
            date: string;
            /**
             * Title
             * @default Untitled Activity
             */
            title: string | null;
            /**
             * Type
             * @default Other
             */
            type: string | null;
            /**
             * Status
             * @enum {string}
             */
            status: "planned" | "completed" | "missed" | "modified";
            data: components["schemas"]["ActivitiesSummary"];
        };
        /** ActivitiesResponse */
        ActivitiesResponse: {
            /** Events */
            events: components["schemas"]["ActivitiesEntry"][];
        };
        /** ActivitiesSummary */
        ActivitiesSummary: {
            /** Distance M */
            distance_m?: number | null;
            /** Duration S */
            duration_s?: number | null;
            /** Training Load */
            training_load?: number | null;
        };
        /** ActivityCreate */
        ActivityCreate: {
            /** Athlete Id */
            athlete_id?: string | null;
            /** @default manual */
            source: components["schemas"]["ActivitySource"];
            /** @default planned */
            status: components["schemas"]["ActivityStatus"];
            /** Sport Type */
            sport_type?: string | null;
            /** Planned Date */
            planned_date?: string | null;
            /** Actual Date */
            actual_date?: string | null;
            /** Name */
            name?: string | null;
            /** Description */
            description?: string | null;
            /** Duration Min */
            duration_min?: number | null;
            /** Distance M */
            distance_m?: number | null;
            /** Intensity */
            intensity?: number | null;
            /** Week Plan Id */
            week_plan_id?: string | null;
            /** Matched Strava Activity Id */
            matched_strava_activity_id?: string | null;
            /** Reconciliation Note */
            reconciliation_note?: string | null;
            /** Plan Metadata */
            plan_metadata?: {
                [key: string]: unknown;
            } | null;
        };
        /** ActivityMetricRead */
        ActivityMetricRead: {
            /** Distance M */
            distance_m?: number | null;
            /** Duration Min */
            duration_min?: number | null;
            /** Elevation Gain M */
            elevation_gain_m?: number | null;
            /** Average Speed Mps */
            average_speed_mps?: number | null;
            /** Average Hr Bpm */
            average_hr_bpm?: number | null;
            /** Max Hr Bpm */
            max_hr_bpm?: number | null;
            /** Average Power W */
            average_power_w?: number | null;
            /** Calories Kcal */
            calories_kcal?: number | null;
            /** Device Name */
            device_name?: string | null;
            /**
             * Activity Id
             * Format: uuid
             */
            activity_id: string;
        };
        /** ActivityRead */
        ActivityRead: {
            /** Athlete Id */
            athlete_id?: string | null;
            /** @default manual */
            source: components["schemas"]["ActivitySource"];
            /** @default planned */
            status: components["schemas"]["ActivityStatus"];
            /** Sport Type */
            sport_type?: string | null;
            /** Planned Date */
            planned_date?: string | null;
            /** Actual Date */
            actual_date?: string | null;
            /** Name */
            name?: string | null;
            /** Description */
            description?: string | null;
            /** Duration Min */
            duration_min?: number | null;
            /** Distance M */
            distance_m?: number | null;
            /** Intensity */
            intensity?: number | null;
            /** Week Plan Id */
            week_plan_id?: string | null;
            /** Matched Strava Activity Id */
            matched_strava_activity_id?: string | null;
            /** Reconciliation Note */
            reconciliation_note?: string | null;
            /** Plan Metadata */
            plan_metadata?: {
                [key: string]: unknown;
            } | null;
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Updated At */
            updated_at?: string | null;
            metrics?: components["schemas"]["ActivityMetricRead"] | null;
        };
        /**
         * ActivitySource
         * @enum {string}
         */
        ActivitySource: "strava" | "manual" | "ai_generated" | "strava";
        /**
         * ActivityStatus
         * @enum {string}
         */
        ActivityStatus: "planned" | "completed" | "missed" | "modified";
        /** ActivityUpdate */
        ActivityUpdate: {
            status?: components["schemas"]["ActivityStatus"] | null;
            /** Sport Type */
            sport_type?: string | null;
            /** Planned Date */
            planned_date?: string | null;
            /** Actual Date */
            actual_date?: string | null;
            /** Name */
            name?: string | null;
            /** Description */
            description?: string | null;
            /** Duration Min */
            duration_min?: number | null;
            /** Distance M */
            distance_m?: number | null;
            /** Intensity */
            intensity?: number | null;
            /** Week Plan Id */
            week_plan_id?: string | null;
            /** Matched Strava Activity Id */
            matched_strava_activity_id?: string | null;
            /** Reconciliation Note */
            reconciliation_note?: string | null;
            /** Plan Metadata */
            plan_metadata?: {
                [key: string]: unknown;
            } | null;
        };
        /**
         * AthleteRead
         * @description Sanitized, safe public profile of an athlete.
         */
        AthleteRead: {
            /**
             * Email
             * Format: email
             */
            email: string;
            /** Name */
            name?: string | null;
            /** Ftp */
            ftp?: number | null;
            /** Threshold Pace */
            threshold_pace?: number | null;
            /** Weight */
            weight?: number | null;
            /** Max Hr */
            max_hr?: number | null;
            /** Lthr */
            lthr?: number | null;
            /** Preferred Sports */
            preferred_sports?: string[] | null;
            /**
             * Timezone
             * @default UTC
             */
            timezone: string | null;
            /** Weekly Training Hours */
            weekly_training_hours?: number | null;
            /**
             * Ai Enabled
             * @default true
             */
            ai_enabled: boolean | null;
            /**
             * Id
             * Format: uuid
             */
            id: string;
            /**
             * Strava Connected
             * @default false
             */
            strava_connected: boolean;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /** AthleteUpdate */
        AthleteUpdate: {
            /** Name */
            name?: string | null;
            /** Ftp */
            ftp?: number | null;
            /** Threshold Pace */
            threshold_pace?: number | null;
            /** Weight */
            weight?: number | null;
            /** Max Hr */
            max_hr?: number | null;
            /** Lthr */
            lthr?: number | null;
            /** Preferred Sports */
            preferred_sports?: string[] | null;
            /** Timezone */
            timezone?: string | null;
            /** Weekly Training Hours */
            weekly_training_hours?: number | null;
            /** Ai Enabled */
            ai_enabled?: boolean | null;
        };
        /** ChatTurn */
        ChatTurn: {
            /**
             * Role
             * @enum {string}
             */
            role: "user" | "assistant";
            /** Content */
            content: string;
        };
        /**
         * ConfirmPlanRequest
         * @example {
         *       "athlete_id": "00000000-0000-0000-0000-000000000000",
         *       "duration_days": 28,
         *       "reasoning": "4-week periodized build block with deload",
         *       "start_date": "2026-09-08T00:00:00Z",
         *       "workouts": [
         *         {
         *           "day_offset": 0,
         *           "description": "Zone 2 aerobic pace",
         *           "distance_m": 10000,
         *           "duration_min": 60,
         *           "intensity": 70,
         *           "name": "Base Endurance Run",
         *           "planned_date": "2026-09-08T08:00:00Z",
         *           "sport_type": "Run"
         *         }
         *       ]
         *     }
         */
        ConfirmPlanRequest: {
            /** Athlete Id */
            athlete_id?: string | null;
            /** Start Date */
            start_date?: string | null;
            /** Week Start Date */
            week_start_date?: string | null;
            /**
             * Duration Days
             * @default 7
             */
            duration_days: number | null;
            /**
             * Reasoning
             * @default Adaptive training plan
             */
            reasoning: string | null;
            /** Workouts */
            workouts?: components["schemas"]["ConfirmWeekPlanWorkout"][];
            /** Remove Workout Ids */
            remove_workout_ids?: string[] | null;
            /**
             * Replace Existing Planned
             * @default false
             */
            replace_existing_planned: boolean;
        };
        /** ConfirmPlanResponse */
        ConfirmPlanResponse: {
            /** Plan Id */
            plan_id: string;
            /** Week Plan Id */
            week_plan_id: string;
            /** Status */
            status: string;
        };
        /** ConfirmWeekPlanWorkout */
        ConfirmWeekPlanWorkout: {
            /**
             * Day Offset
             * @default 0
             */
            day_offset: number;
            /** Planned Date */
            planned_date?: string | null;
            /**
             * Name
             * @default Base Endurance Run
             */
            name: string;
            /**
             * Sport Type
             * @default Run
             */
            sport_type: string;
            /**
             * Duration Min
             * @default 60
             */
            duration_min: number | null;
            /** Distance M */
            distance_m?: number | null;
            /** Target Distance M */
            target_distance_m?: number | null;
            /** Intensity */
            intensity?: number | null;
            /** Target Intensity */
            target_intensity?: number | null;
            /**
             * Description
             * @default Zone 2 aerobic base stimulus
             */
            description: string | null;
            /** Plan Metadata */
            plan_metadata?: {
                [key: string]: unknown;
            } | null;
        };
        /**
         * ErrorMessage
         * @description Represents a single error message.
         */
        ErrorMessage: {
            /** Msg */
            msg: string;
        };
        /**
         * ErrorResponse
         * @description Defines the structure for API error responses.
         */
        ErrorResponse: {
            /** Detail */
            detail?: components["schemas"]["ErrorMessage"][] | null;
        };
        /** ForgotPasswordRequest */
        ForgotPasswordRequest: {
            /**
             * Email
             * Format: email
             */
            email: string;
        };
        /** GeneratePlanRequest */
        GeneratePlanRequest: {
            /** Chat History */
            chat_history?: components["schemas"]["ChatTurn"][] | null;
            /** Draft Plan */
            draft_plan?: {
                [key: string]: unknown;
            } | null;
        };
        /** GeneratePlanResponse */
        GeneratePlanResponse: {
            /** Athlete Id */
            athlete_id: string;
            /**
             * Mode
             * @default plan
             */
            mode: string;
            /** Start Date */
            start_date?: string | null;
            /** Week Start Date */
            week_start_date?: string | null;
            /**
             * Duration Days
             * @default 7
             */
            duration_days: number;
            /**
             * Reasoning
             * @default
             */
            reasoning: string;
            /** Workouts */
            workouts?: components["schemas"]["PlanWorkoutRead"][];
            /** Remove Workout Ids */
            remove_workout_ids?: string[];
            /** Removed Workouts */
            removed_workouts?: components["schemas"]["RemovedWorkoutRead"][];
        };
        /** HTTPValidationError */
        HTTPValidationError: {
            /** Detail */
            detail?: components["schemas"]["ValidationError"][];
        };
        /** LoginRequest */
        LoginRequest: {
            /**
             * Email
             * Format: email
             */
            email: string;
            /** Password */
            password: string;
        };
        /** MessageResponse */
        MessageResponse: {
            /** Message */
            message: string;
        };
        /** MilestonesRead */
        MilestonesRead: {
            /**
             * Longest Session Min
             * @default 0
             */
            longest_session_min: number;
            /**
             * Longest Distance Km
             * @default 0
             */
            longest_distance_km: number;
            /**
             * Active Weeks Streak
             * @default 0
             */
            active_weeks_streak: number;
        };
        /** PlanWorkoutRead */
        PlanWorkoutRead: {
            /** Day Offset */
            day_offset: number;
            /** Planned Date */
            planned_date?: string | null;
            /** Name */
            name: string;
            /** Sport Type */
            sport_type: string;
            /** Duration Min */
            duration_min: number;
            /** Distance M */
            distance_m?: number | null;
            /** Intensity */
            intensity?: number | null;
            /** Plan Metadata */
            plan_metadata?: {
                [key: string]: unknown;
            };
        };
        /** PmcSeriesPoint */
        PmcSeriesPoint: {
            /** Date */
            date: string;
            /** Ctl */
            ctl: number;
            /** Atl */
            atl: number;
            /** Tsb */
            tsb: number;
        };
        /** RegisterRequest */
        RegisterRequest: {
            /**
             * Email
             * Format: email
             */
            email: string;
            /**
             * Password
             * @description Password must be 8-128 characters
             */
            password: string;
            /** Name */
            name?: string | null;
            /** Preferred Sports */
            preferred_sports?: string[] | null;
        };
        /** RemovedWorkoutRead */
        RemovedWorkoutRead: {
            /** Id */
            id: string;
            /** Name */
            name?: string | null;
            /** Sport Type */
            sport_type?: string | null;
            /** Planned Date */
            planned_date?: string | null;
            /**
             * Duration Min
             * @default 0
             */
            duration_min: number;
        };
        /** ResetPasswordRequest */
        ResetPasswordRequest: {
            /** Token */
            token: string;
            /**
             * New Password
             * @description Password must be 8-128 characters
             */
            new_password: string;
        };
        /** SportBreakdownItem */
        SportBreakdownItem: {
            /** Sport */
            sport: string;
            /** Hours */
            hours: number;
            /** Distance Km */
            distance_km: number;
            /** Sessions */
            sessions: number;
        };
        /** StravaWebhookEvent */
        StravaWebhookEvent: {
            /**
             * Object Type
             * @enum {string}
             */
            object_type: "activity" | "athlete";
            /**
             * Aspect Type
             * @enum {string}
             */
            aspect_type: "create" | "update" | "delete";
            /** Object Id */
            object_id: number;
            /** Owner Id */
            owner_id: number;
            /** Subscription Id */
            subscription_id?: number | null;
            /** Event Time */
            event_time?: number | null;
        };
        /** TokenResponse */
        TokenResponse: {
            /** Access Token */
            access_token: string;
            /**
             * Token Type
             * @default bearer
             */
            token_type: string;
            /**
             * Expires In
             * @description Access token expiration in seconds
             */
            expires_in: number;
            athlete: components["schemas"]["AthleteRead"];
        };
        /** TrainingLoadResponse */
        TrainingLoadResponse: {
            /** Athlete Id */
            athlete_id: string;
            /**
             * Days Analyzed
             * @default 28
             */
            days_analyzed: number;
            /**
             * Total Activities
             * @default 0
             */
            total_activities: number;
            /**
             * Total Duration Hours
             * @default 0
             */
            total_duration_hours: number;
            /**
             * Total Distance Km
             * @default 0
             */
            total_distance_km: number;
            /**
             * Average Weekly Hours
             * @default 0
             */
            average_weekly_hours: number;
            /** Weekly Duration Hours */
            weekly_duration_hours?: {
                [key: string]: number;
            };
            /** Sport Distribution */
            sport_distribution?: {
                [key: string]: number;
            };
            /** Recent Sports */
            recent_sports?: string[];
            /**
             * Ctl
             * @default 0
             */
            ctl: number;
            /**
             * Atl
             * @default 0
             */
            atl: number;
            /**
             * Tsb
             * @default 0
             */
            tsb: number;
            /**
             * Form Status
             * @default Optimal
             */
            form_status: string;
            /** Weekly Series */
            weekly_series?: components["schemas"]["WeeklySeriesPoint"][];
            /** Pmc Series */
            pmc_series?: components["schemas"]["PmcSeriesPoint"][];
            /** Sport Breakdown */
            sport_breakdown?: components["schemas"]["SportBreakdownItem"][];
            milestones?: components["schemas"]["MilestonesRead"];
        };
        /** TrainingPreferenceRead */
        TrainingPreferenceRead: {
            /**
             * Max Days Per Week
             * @default 7
             */
            max_days_per_week: number;
            /** Sport Targets */
            sport_targets?: {
                [key: string]: unknown;
            };
            /** Split Notes */
            split_notes?: string | null;
            /** Rest Day Preference */
            rest_day_preference?: string[] | null;
            /**
             * Athlete Id
             * Format: uuid
             */
            athlete_id: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
        };
        /** TrainingPreferenceUpdate */
        TrainingPreferenceUpdate: {
            /** Max Days Per Week */
            max_days_per_week?: number | null;
            /** Sport Targets */
            sport_targets?: {
                [key: string]: unknown;
            } | null;
            /** Split Notes */
            split_notes?: string | null;
            /** Rest Day Preference */
            rest_day_preference?: string[] | null;
        };
        /** ValidationError */
        ValidationError: {
            /** Location */
            loc: (string | number)[];
            /** Message */
            msg: string;
            /** Error Type */
            type: string;
            /** Input */
            input?: unknown;
            /** Context */
            ctx?: Record<string, never>;
        };
        /** WeeklyRecapResponse */
        WeeklyRecapResponse: {
            /** Athlete Id */
            athlete_id: string;
            /** Start Date */
            start_date?: string | null;
            /** End Date */
            end_date?: string | null;
            /** Week Start */
            week_start?: string | null;
            /** Week End */
            week_end?: string | null;
            /**
             * Duration Days
             * @default 7
             */
            duration_days: number;
            /**
             * Planned Sessions
             * @default 0
             */
            planned_sessions: number;
            /**
             * Completed Sessions
             * @default 0
             */
            completed_sessions: number;
            /**
             * Compliance Rate
             * @default 100
             */
            compliance_rate: number;
            /**
             * Total Completed Hours
             * @default 0
             */
            total_completed_hours: number;
            /**
             * Summary
             * @default
             */
            summary: string;
            /** Coach Feedback */
            coach_feedback?: string | null;
        };
        /** WeeklySeriesPoint */
        WeeklySeriesPoint: {
            /** Week Start */
            week_start: string;
            /** Label */
            label: string;
            /** Week Number */
            week_number: number;
            /** Range Label */
            range_label: string;
            /** Hours */
            hours: number;
            /** Distance Km */
            distance_km: number;
            /** Sessions */
            sessions: number;
        };
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
}
export type $defs = Record<string, never>;
export interface operations {
    register_endpoint_myactivities_auth_register_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["RegisterRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TokenResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    login_endpoint_myactivities_auth_login_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["LoginRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TokenResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    forgot_password_endpoint_myactivities_auth_forgot_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ForgotPasswordRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MessageResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    reset_password_endpoint_myactivities_auth_reset_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ResetPasswordRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MessageResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    get_current_user_profile_myactivities_user_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteRead"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    update_current_user_profile_myactivities_user_put: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AthleteUpdate"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteRead"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    delete_current_user_account_myactivities_user_delete: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    disconnect_user_strava_myactivities_user_strava_delete: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    get_user_training_preferences_myactivities_user_preferences_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPreferenceRead"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    update_user_training_preferences_myactivities_user_preferences_put: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TrainingPreferenceUpdate"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPreferenceRead"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    get_current_user_activities_myactivities_user_activities_get: {
        parameters: {
            query: {
                /** @description Start of date range */
                start_date: string;
                /** @description End of date range */
                end_date: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ActivitiesResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    create_activity_endpoint_myactivities_activities__post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ActivityCreate"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ActivityRead"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    get_activity_detail_endpoint_myactivities_activities_detail__activity_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                activity_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ActivityRead"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    update_activity_endpoint_myactivities_activities__activity_id__put: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                activity_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ActivityUpdate"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ActivityRead"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    delete_activity_endpoint_myactivities_activities__activity_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                activity_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    get_strava_auth_url_myactivities_strava_auth_url_get: {
        parameters: {
            query: {
                /** @description OAuth redirect URI */
                redirect_uri: string;
                /** @description Client CSRF nonce */
                nonce?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    strava_oauth_callback_myactivities_strava_oauth_callback_post: {
        parameters: {
            query: {
                /** @description Authorization code from Strava */
                code: string;
                /** @description Signed OAuth state token */
                state?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    sync_strava_activities_myactivities_strava_sync_post: {
        parameters: {
            query?: {
                /** @description Force full sync ignoring last sync time */
                force?: boolean;
                /** @description Maximum number of activities to sync */
                limit?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    strava_webhook_subscription_myactivities_strava_webhook_get: {
        parameters: {
            query: {
                "hub.mode": string;
                "hub.challenge": string;
                "hub.verify_token": string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    strava_webhook_event_myactivities_strava_webhook_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["StravaWebhookEvent"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    get_training_load_myactivities_ai_training_load_get: {
        parameters: {
            query?: {
                /** @description Number of days to analyze */
                days_back?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingLoadResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    generate_plan_preview_myactivities_ai_generate_plan_post: {
        parameters: {
            query: {
                /** @description Start date of the training plan */
                start_date: string;
                /** @description Plan duration in days (1 to 60) */
                duration_days?: number;
                /** @description Custom coaching request */
                user_prompt?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["GeneratePlanRequest"] | null;
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GeneratePlanResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    confirm_plan_endpoint_myactivities_ai_confirm_plan_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ConfirmPlanRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ConfirmPlanResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
    get_weekly_recap_endpoint_myactivities_ai_weekly_recap_get: {
        parameters: {
            query: {
                /** @description Start date of the week to recap */
                week_start: string;
                /** @description Duration in days to recap */
                duration_days?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["WeeklyRecapResponse"];
                };
            };
            /** @description Bad Request */
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Unauthorized */
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Forbidden */
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Not Found */
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
            /** @description Internal Server Error */
            500: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorResponse"];
                };
            };
        };
    };
}
