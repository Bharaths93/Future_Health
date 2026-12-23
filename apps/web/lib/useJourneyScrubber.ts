'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import { DemoTimeline, DemoTimelineStep } from '../../../packages/shared/api-contract/types';
import { mockDemoTimeline } from './mock-data';

export function useJourneyScrubber(timeline: DemoTimeline = mockDemoTimeline) {
  const [currentStepIndex, setCurrentStepIndex] = useState<number>(3); // Default to Step 4 (maintaining)
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  const stepsCount = timeline.steps.length;
  const currentStep: DemoTimelineStep = timeline.steps[currentStepIndex] || timeline.steps[0];

  const goToStep = useCallback((index: number) => {
    if (index >= 0 && index < stepsCount) {
      setCurrentStepIndex(index);
    }
  }, [stepsCount]);

  const nextStep = useCallback(() => {
    setCurrentStepIndex((prev) => {
      if (prev < stepsCount - 1) {
        return prev + 1;
      } else {
        setIsPlaying(false);
        return prev;
      }
    });
  }, [stepsCount]);

  const prevStep = useCallback(() => {
    setCurrentStepIndex((prev) => (prev > 0 ? prev - 1 : prev));
  }, []);

  const togglePlay = useCallback(() => {
    setIsPlaying((prev) => !prev);
  }, []);

  // Auto-play interval
  useEffect(() => {
    if (isPlaying) {
      timerRef.current = setInterval(() => {
        setCurrentStepIndex((prev) => {
          if (prev < stepsCount - 1) {
            return prev + 1;
          } else {
            setIsPlaying(false);
            return 0; // Loop or stop
          }
        });
      }, 5000); // 5 seconds per step
    } else if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }

    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, [isPlaying, stepsCount]);

  // Keyboard navigation
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Don't trigger if user is typing in an input or textarea
      if (
        document.activeElement?.tagName === 'INPUT' ||
        document.activeElement?.tagName === 'TEXTAREA'
      ) {
        return;
      }

      if (e.key === ' ' || e.code === 'Space') {
        e.preventDefault();
        togglePlay();
      } else if (e.key === 'ArrowRight') {
        // In RTL, right is previous, left is next, but let's check dir
        const isRtl = document.documentElement.dir === 'rtl';
        if (isRtl) {
          prevStep();
        } else {
          nextStep();
        }
      } else if (e.key === 'ArrowLeft') {
        const isRtl = document.documentElement.dir === 'rtl';
        if (isRtl) {
          nextStep();
        } else {
          prevStep();
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [togglePlay, nextStep, prevStep]);

  return {
    currentStepIndex,
    currentStep,
    totalSteps: stepsCount,
    isPlaying,
    goToStep,
    nextStep,
    prevStep,
    togglePlay,
    steps: timeline.steps,
  };
}
