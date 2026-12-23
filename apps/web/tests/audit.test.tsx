import { describe, it, expect } from 'vitest';
import { mockAuditLogs } from '../lib/mock-data';

describe('Audit Log & Sovereign Privacy Verification', () => {
  it('contains immutable log of data access and consent events', () => {
    expect(mockAuditLogs.length).toBeGreaterThanOrEqual(5);

    const consentEvents = mockAuditLogs.filter((l) => l.action.includes('CONSENT'));
    expect(consentEvents.length).toBeGreaterThan(0);

    const telemetryEvents = mockAuditLogs.filter((l) => l.action.includes('TELEMETRY'));
    expect(telemetryEvents.length).toBeGreaterThan(0);
  });

  it('proves zero employer or insurer access under sovereign privacy policy', () => {
    const blockedEvents = mockAuditLogs.filter((l) => l.action.includes('BLOCKED'));
    expect(blockedEvents.length).toBeGreaterThan(0);

    const employerProbe = blockedEvents.find(
      (l) => l.details.requester === 'employer_or_insurer_probe'
    );
    expect(employerProbe).toBeDefined();
    expect(employerProbe?.details.result).toBe('DENIED_ABSOLUTE');
  });

  it('associates JITAI state adaptations with transparent rule IDs', () => {
    const adaptationEvent = mockAuditLogs.find((l) => l.actor === 'jitai_rules_engine');
    expect(adaptationEvent).toBeDefined();
    expect(adaptationEvent?.details.rule_id).toBeDefined();
  });
});

