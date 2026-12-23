import { describe, it, expect } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useJourneyScrubber } from '../lib/useJourneyScrubber';
import { mockDemoTimeline } from '../lib/mock-data';

describe('useJourneyScrubber Hook', () => {
  it('initializes with default step index 3 (maintaining)', () => {
    const { result } = renderHook(() => useJourneyScrubber(mockDemoTimeline));
    expect(result.current.currentStepIndex).toBe(3);
    expect(result.current.currentStep.ember_state).toBe('maintaining');
    expect(result.current.totalSteps).toBe(10);
  });

  it('navigates sequentially with nextStep and prevStep', () => {
    const { result } = renderHook(() => useJourneyScrubber(mockDemoTimeline));

    act(() => {
      result.current.nextStep();
    });
    expect(result.current.currentStepIndex).toBe(4);
    expect(result.current.currentStep.step_number).toBe(5);

    act(() => {
      result.current.prevStep();
    });
    expect(result.current.currentStepIndex).toBe(3);
  });

  it('directly navigates to a valid step via goToStep', () => {
    const { result } = renderHook(() => useJourneyScrubber(mockDemoTimeline));

    act(() => {
      result.current.goToStep(6); // Step 7: Lapsed
    });
    expect(result.current.currentStepIndex).toBe(6);
    expect(result.current.currentStep.ember_state).toBe('lapsed');

    act(() => {
      result.current.goToStep(7); // Step 8: Recovery
    });
    expect(result.current.currentStepIndex).toBe(7);
    expect(result.current.currentStep.ember_state).toBe('recovering');
  });

  it('prevents out-of-bounds navigation', () => {
    const { result } = renderHook(() => useJourneyScrubber(mockDemoTimeline));

    act(() => {
      result.current.goToStep(99);
    });
    expect(result.current.currentStepIndex).toBe(3); // unchanged

    act(() => {
      result.current.goToStep(-5);
    });
    expect(result.current.currentStepIndex).toBe(3); // unchanged
  });

  it('toggles isPlaying state', () => {
    const { result } = renderHook(() => useJourneyScrubber(mockDemoTimeline));
    expect(result.current.isPlaying).toBe(false);

    act(() => {
      result.current.togglePlay();
    });
    expect(result.current.isPlaying).toBe(true);

    act(() => {
      result.current.togglePlay();
    });
    expect(result.current.isPlaying).toBe(false);
  });

  it('contains all 10 demo steps in chronological narrative order', () => {
    const steps = mockDemoTimeline.steps;
    expect(steps).toHaveLength(10);
    expect(steps[0].ember_state).toBe('onboarding');
    expect(steps[6].ember_state).toBe('lapsed');
    expect(steps[7].ember_state).toBe('recovering');
    expect(steps[9].ember_state).toBe('maintenance');
  });
});
