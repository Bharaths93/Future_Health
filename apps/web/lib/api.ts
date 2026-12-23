import {
  User,
  Consent,
  BehaviorProfile,
  Goal,
  Recommendation,
  Action,
  DashboardMetrics,
  DemoTimeline,
  CoachMessage,
  BehaviorState,
  BarrierType,
  UserDecision,
  Language,
} from '../../../packages/shared/api-contract/types';
import {
  mockUser,
  mockConsents,
  mockProfile,
  mockGoal,
  mockRecommendation,
  mockDashboardMetrics,
  mockCoachMessages,
  mockDemoTimeline,
  mockAuditLogs,
  mockLapseRiskModel,
} from './mock-data';

// In-memory or simulated client state
let currentConsents = [...mockConsents];
let currentRecommendation = { ...mockRecommendation };
let currentMessages = [...mockCoachMessages];
let currentState: BehaviorState = 'maintaining';

export const api = {
  async getUser(): Promise<User> {
    return Promise.resolve({ ...mockUser });
  },

  async getProfile(): Promise<BehaviorProfile> {
    return Promise.resolve({ ...mockProfile });
  },

  async getGoal(): Promise<Goal> {
    return Promise.resolve({ ...mockGoal });
  },

  async getConsents(): Promise<Consent[]> {
    return Promise.resolve([...currentConsents]);
  },

  async updateConsent(dataSource: string, granted: boolean): Promise<Consent[]> {
    currentConsents = currentConsents.map((c) =>
      c.data_source === dataSource
        ? {
            ...c,
            granted,
            granted_at: granted ? new Date().toISOString() : null,
            withdrawn_at: granted ? null : new Date().toISOString(),
          }
        : c
    );
    return Promise.resolve([...currentConsents]);
  },

  async getTodayRecommendation(): Promise<Recommendation> {
    return Promise.resolve({ ...currentRecommendation });
  },

  async recordDecision(actionId: string, decision: UserDecision): Promise<Recommendation> {
    currentRecommendation = {
      ...currentRecommendation,
      user_decision: decision,
    };
    return Promise.resolve({ ...currentRecommendation });
  },

  async getMetrics(): Promise<DashboardMetrics> {
    return Promise.resolve({ ...mockDashboardMetrics });
  },

  async getCoachMessages(): Promise<CoachMessage[]> {
    return Promise.resolve([...currentMessages]);
  },

  async sendCoachMessage(content: string, language: Language = 'ar'): Promise<CoachMessage> {
    const userMsg: CoachMessage = {
      id: `msg_user_${Date.now()}`,
      user_id: mockUser.id,
      role: 'user',
      content,
      language,
      metadata: {},
      created_at: new Date().toISOString(),
    };
    currentMessages.push(userMsg);

    // Mock empathetic coach reply
    let replyText =
      language === 'ar'
        ? 'أسمعك بوضوح. تذكري أن التغيير المستدام يبنى بالرفق، لا بالضغط. ما هي الخطوة التي تشعرين أنها تناسب طاقتك اليوم؟'
        : 'I hear you completely. Remember that lasting change is built with self-compassion, not pressure. What step feels right for your energy today?';

    // Emergency guardrail check
    const isEmergency = /طوارئ|انتحار|ألم شديد|emergency|suicide|severe pain|help me die/i.test(content);
    let isEscalation = false;
    if (isEmergency) {
      isEscalation = true;
      replyText =
        language === 'ar'
          ? 'سلامتك هي أولويتنا القصوى. يبدو أنك بحاجة إلى رعاية فورية متخصصة. يُرجى الاتصال برقم الطوارئ 999 أو التوجه لأقرب مركز صحي فورًا.'
          : 'Your safety is our utmost priority. It sounds like you need immediate specialized care. Please call emergency services (999) or visit the nearest healthcare facility right away.';
    }

    const replyMsg: CoachMessage = {
      id: `msg_reply_${Date.now()}`,
      user_id: mockUser.id,
      role: 'assistant',
      content: replyText,
      language,
      metadata: {
        guardrails_active: true,
        model_version: 'nawayah-calm-v1',
        is_escalation: isEscalation,
      },
      created_at: new Date().toISOString(),
    };
    currentMessages.push(replyMsg);

    return Promise.resolve(replyMsg);
  },

  async getDemoTimeline(): Promise<DemoTimeline> {
    return Promise.resolve({ ...mockDemoTimeline });
  },

  getCurrentState(): BehaviorState {
    return currentState;
  },

  setCurrentState(state: BehaviorState) {
    currentState = state;
  },

  async getAuditLogs() {
    return Promise.resolve([...mockAuditLogs]);
  },

  async getLapseRisk() {
    return Promise.resolve({ ...mockLapseRiskModel });
  },
};
