// Nawayah — Shared API Contract Types
// Used by both frontend (TypeScript) and referenced by backend (Pydantic mirrors these)

// ============================================================
// Enums
// ============================================================

export type Language = 'ar' | 'en';

export type Behavior = 'movement' | 'nutrition' | 'sleep' | 'smoking_cessation';

export type ActionSize = 'very_small' | 'small' | 'moderate';

export type CommunicationChannel = 'in_app' | 'push' | 'whatsapp' | 'sms';

export type DataSource = 'self_report' | 'wearable' | 'calendar' | 'health_age';

export type BehaviorState =
  | 'onboarding'
  | 'exploring'
  | 'starting'
  | 'maintaining'
  | 'struggling'
  | 'lapsed'
  | 'recovering'
  | 'maintenance'
  | 'clinical_escalation';

export type UserDecision = 'accept' | 'modify' | 'decline';

export type BarrierType = 'time' | 'energy' | 'mood' | 'travel' | 'family_responsibility' | 'other';

// ============================================================
// Core Models
// ============================================================

export interface User {
  id: string;
  pseudonym_id: string;
  preferred_language: Language;
  display_name: string;
  created_at: string;
  updated_at: string;
}

export interface Consent {
  id: string;
  user_id: string;
  data_source: DataSource;
  granted: boolean;
  purpose: string;
  version: string;
  granted_at: string | null;
  withdrawn_at: string | null;
  withdrawal_reason: string | null;
}

export interface BehaviorProfile {
  id: string;
  user_id: string;
  primary_behavior: Behavior;
  action_size: ActionSize;
  communication_channel: CommunicationChannel;
  communication_tone: string;
  context_fields: ContextFields;
  barriers: string[];
  constraints: string[];
  created_at: string;
  updated_at: string;
}

export interface ContextFields {
  work_shifts?: string;
  caregiving?: boolean;
  mobility_needs?: string;
  travel?: string;
  weather_sensitivity?: boolean;
  access_constraints?: string[];
}

export interface Goal {
  id: string;
  user_id: string;
  behavior: Behavior;
  description_en: string;
  description_ar: string;
  target_metric: string;
  target_value: number;
  created_at: string;
}

export interface Action {
  action_id: string;
  behavior: Behavior;
  title_en: string;
  title_ar: string;
  description_en: string;
  description_ar: string;
  minimum_version: ActionMinimumVersion;
  behavior_change_techniques: string[];
  suitable_contexts: string[];
  suitable_barriers: string[];
  exclusions: string[];
  safety_flags: string[];
  duration_minutes: number;
  size: ActionSize;
}

export interface ActionMinimumVersion {
  title_en: string;
  title_ar: string;
  duration_minutes: number;
}

export interface Recommendation {
  id: string;
  user_id: string;
  actions: Action[];
  rule_id: string;
  rationale_en: string;
  rationale_ar: string;
  user_decision: UserDecision | null;
  created_at: string;
}

export interface BehaviorStateRecord {
  id: string;
  user_id: string;
  current_state: BehaviorState;
  previous_state: BehaviorState | null;
  entered_at: string;
  metadata: Record<string, unknown>;
}

export interface StateTransition {
  id: string;
  user_id: string;
  from_state: BehaviorState;
  to_state: BehaviorState;
  trigger: string;
  rule_id: string;
  rationale_en: string;
  rationale_ar: string;
  inputs: Record<string, unknown>;
  transitioned_at: string;
}

export interface CoachMessage {
  id: string;
  user_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  language: Language;
  metadata: CoachMessageMetadata;
  created_at: string;
}

export interface CoachMessageMetadata {
  model_version?: string;
  action_candidates?: Action[];
  guardrails_active?: boolean;
  is_fallback?: boolean;
  is_escalation?: boolean;
}

export interface RecoveryEvent {
  id: string;
  user_id: string;
  lapse_date: string;
  recovery_date: string | null;
  time_to_recovery_hours: number | null;
  reason: BarrierType | null;
  comeback_action_id: string | null;
  comeback_completed: boolean;
  repeat_lapse_count: number;
  created_at: string;
}

export interface OutcomeSnapshot {
  id: string;
  user_id: string;
  snapshot_type: 'user' | 'cohort';
  metrics: DashboardMetrics;
  period_start: string;
  period_end: string;
  is_synthetic: boolean;
  created_at: string;
}

export interface DashboardMetrics {
  persistence_4w: number;
  persistence_8w: number;
  persistence_12w: number;
  completion_adjusted_adherence: number;
  lapse_count: number;
  lapse_recovery_rate: number;
  median_time_to_recovery_hours: number;
  behavior_trend: BehaviorTrendPoint[];
  retention: number;
  notification_acceptance_rate: number;
  best_streak_days: number;
  current_streak_days: number;
  total_completions: number;
}

export interface BehaviorTrendPoint {
  date: string;
  steps?: number;
  active_minutes?: number;
  sleep_hours?: number;
  sleep_regularity?: number;
  smoke_free?: boolean;
}

export interface AuditLogEntry {
  id: string;
  user_id: string;
  actor: string;
  action: string;
  resource: string;
  details: Record<string, unknown>;
  created_at: string;
}

// ============================================================
// API Request/Response Types
// ============================================================

export interface CreateUserRequest {
  preferred_language: Language;
  display_name: string;
}

export interface SetConsentRequest {
  data_source: DataSource;
  granted: boolean;
}

export interface CreateProfileRequest {
  primary_behavior: Behavior;
  action_size: ActionSize;
  communication_channel: CommunicationChannel;
  communication_tone?: string;
  context_fields?: ContextFields;
  barriers?: string[];
  constraints?: string[];
}

export interface CreateGoalRequest {
  behavior: Behavior;
  description_en: string;
  description_ar: string;
  target_metric: string;
  target_value: number;
}

export interface RecommendationDecisionRequest {
  decision: UserDecision;
  selected_action_id?: string;
  modification_notes?: string;
}

export interface IngestEventRequest {
  event_type: string;
  source: string;
  payload: Record<string, unknown>;
  occurred_at?: string;
}

export interface LogCompletionRequest {
  planned_action_id: string;
  completed: boolean;
  duration_minutes?: number;
  user_feedback?: string;
}

export interface ReportBarrierRequest {
  barrier_type: BarrierType;
  description?: string;
}

export interface RecoveryCheckinRequest {
  reason: BarrierType;
}

export interface ComebackActionRequest {
  action_id: string;
  completed: boolean;
  duration_minutes?: number;
}

export interface CoachMessageRequest {
  content: string;
  language: Language;
}

// ============================================================
// Demo / Journey Scrubber Types
// ============================================================

export interface DemoTimelineStep {
  step_number: number;
  week: string;
  day: number;
  title_en: string;
  title_ar: string;
  description_en: string;
  description_ar: string;
  ember_state: BehaviorState;
  metrics: DashboardMetrics;
  coach_message: CoachMessage | null;
  state_transitions: StateTransition[];
  why_content: WhyPanelContent | null;
  behavior_trend: BehaviorTrendPoint[];
}

export interface WhyPanelContent {
  summary_en: string;
  summary_ar: string;
  rule_id: string;
  rule_name_en: string;
  rule_name_ar: string;
  inputs: Record<string, unknown>;
  thresholds: Record<string, unknown>;
  technical_detail: string;
}

export interface DemoTimeline {
  user: User;
  steps: DemoTimelineStep[];
  total_duration_seconds: number;
}

// ============================================================
// Ember Component Props
// ============================================================

export interface EmberProps {
  state: BehaviorState;
  intensity?: number;        // 0-1 override
  size?: 'sm' | 'md' | 'lg';
  showHalo?: boolean;        // best-streak halo
  interactive?: boolean;     // respond to hover/touch
  reducedMotion?: boolean;   // force static mode
  className?: string;
}

