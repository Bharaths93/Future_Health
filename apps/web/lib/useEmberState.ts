'use client';

import { useState } from 'react';
import { BehaviorState } from '../../../packages/shared/api-contract/types';
import { api } from './api';

export function useEmberState(initialState: BehaviorState = 'maintaining') {
  const [state, setState] = useState<BehaviorState>(initialState);
  const [intensity, setIntensity] = useState<number>(0.85);

  const updateState = (newState: BehaviorState, newIntensity?: number) => {
    setState(newState);
    api.setCurrentState(newState);
    if (newIntensity !== undefined) {
      setIntensity(newIntensity);
    }
  };

  return {
    state,
    intensity,
    setIntensity,
    updateState,
  };
}
