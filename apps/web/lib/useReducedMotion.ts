'use client';

import { useState, useEffect } from 'react';

export function useReducedMotion() {
  const [reducedMotion, setReducedMotion] = useState<boolean>(false);

  useEffect(() => {
    // Check local storage or system preference
    const stored = localStorage.getItem('nawayah-reduced-motion');
    if (stored !== null) {
      const isReduced = stored === 'true';
      setReducedMotion(isReduced);
      toggleBodyClass(isReduced);
      return;
    }

    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    setReducedMotion(mediaQuery.matches);
    toggleBodyClass(mediaQuery.matches);

    const listener = (event: MediaQueryListEvent) => {
      setReducedMotion(event.matches);
      toggleBodyClass(event.matches);
    };

    mediaQuery.addEventListener('change', listener);
    return () => mediaQuery.removeEventListener('change', listener);
  }, []);

  const toggle = () => {
    const nextVal = !reducedMotion;
    setReducedMotion(nextVal);
    localStorage.setItem('nawayah-reduced-motion', String(nextVal));
    toggleBodyClass(nextVal);
  };

  const toggleBodyClass = (active: boolean) => {
    if (typeof document !== 'undefined') {
      if (active) {
        document.documentElement.classList.add('reduced-motion');
      } else {
        document.documentElement.classList.remove('reduced-motion');
      }
    }
  };

  return { reducedMotion, toggle };
}
