import { describe, it, expect, vi } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useState } from 'react';
import { Consent, DataSource } from '../../../packages/shared/api-contract/types';

describe('Consent Vault State Logic', () => {
  const initialConsents: Consent[] = [
    {
      id: 'c1',
      user_id: 'u1',
      data_source: 'self_report',
      granted: true,
      purpose: 'Self-reported daily check-ins',
      version: '1.0',
      granted_at: '2026-10-01T08:00:00Z',
    },
    {
      id: 'c2',
      user_id: 'u1',
      data_source: 'wearable',
      granted: true,
      purpose: 'Continuous activity and sleep tracking',
      version: '1.0',
      granted_at: '2026-10-01T08:00:00Z',
    },
    {
      id: 'c3',
      user_id: 'u1',
      data_source: 'calendar',
      granted: false,
      purpose: 'Context-aware intervention timing',
      version: '1.0',
    },
    {
      id: 'c4',
      user_id: 'u1',
      data_source: 'health_age',
      granted: false,
      purpose: 'Health metrics assessment',
      version: '1.0',
    },
  ];

  it('allows independent opt-in and revocability for each data source', () => {
    const { result } = renderHook(() => {
      const [consents, setConsents] = useState<Consent[]>(initialConsents);
      const updateConsent = (source: DataSource, granted: boolean) => {
        setConsents((prev) =>
          prev.map((c) =>
            c.data_source === source
              ? {
                  ...c,
                  granted,
                  granted_at: granted ? new Date().toISOString() : undefined,
                  withdrawn_at: !granted ? new Date().toISOString() : undefined,
                }
              : c
          )
        );
      };
      return { consents, updateConsent };
    });

    // Initial check: wearable is granted, calendar is not
    const wearable = result.current.consents.find((c) => c.data_source === 'wearable');
    const calendar = result.current.consents.find((c) => c.data_source === 'calendar');
    expect(wearable?.granted).toBe(true);
    expect(calendar?.granted).toBe(false);

    // Revoke wearable consent independently
    act(() => {
      result.current.updateConsent('wearable', false);
    });

    const updatedWearable = result.current.consents.find((c) => c.data_source === 'wearable');
    expect(updatedWearable?.granted).toBe(false);
    expect(updatedWearable?.withdrawn_at).toBeDefined();

    // Grant calendar consent independently
    act(() => {
      result.current.updateConsent('calendar', true);
    });

    const updatedCalendar = result.current.consents.find((c) => c.data_source === 'calendar');
    expect(updatedCalendar?.granted).toBe(true);
    expect(updatedCalendar?.granted_at).toBeDefined();

    // Verify self_report was unaffected
    const selfReport = result.current.consents.find((c) => c.data_source === 'self_report');
    expect(selfReport?.granted).toBe(true);
  });
});

