'use client';

import * as React from 'react';
import { cn } from '../../lib/utils';
import { BehaviorState, EmberProps } from '../../../../packages/shared/api-contract/types';

interface StateStyleConfig {
  coreGradient: string;
  glowColor: string;
  outerRing?: string;
  opacity: number;
  animationClass: string;
  scale: string;
  label: { ar: string; en: string };
}

const stateConfigs: Record<BehaviorState, StateStyleConfig> = {
  onboarding: {
    coreGradient: 'radial-gradient(circle, rgba(242,161,84,0.45) 0%, rgba(242,161,84,0.15) 55%, transparent 75%)',
    glowColor: 'rgba(242, 161, 84, 0.2)',
    opacity: 0.35,
    animationClass: 'animate-pulse',
    scale: 'scale-90',
    label: { ar: 'بذرة النية', en: 'Faint seed' },
  },
  exploring: {
    coreGradient: 'radial-gradient(circle, rgba(242,161,84,0.6) 0%, rgba(242,161,84,0.25) 50%, transparent 75%)',
    glowColor: 'rgba(242, 161, 84, 0.3)',
    opacity: 0.45,
    animationClass: 'animate-ember-pulse-slow',
    scale: 'scale-95',
    label: { ar: 'استكشاف', en: 'Growing glow' },
  },
  starting: {
    coreGradient: 'radial-gradient(circle, rgba(242,161,84,0.8) 0%, rgba(233,130,111,0.4) 45%, transparent 75%)',
    glowColor: 'rgba(242, 161, 84, 0.45)',
    opacity: 0.65,
    animationClass: 'animate-ember-breathe',
    scale: 'scale-100',
    label: { ar: 'تدفئة وبدء', en: 'Warming' },
  },
  maintaining: {
    coreGradient: 'radial-gradient(circle, rgba(242,161,84,0.95) 0%, rgba(242,161,84,0.5) 45%, rgba(127,200,181,0.25) 70%, transparent 85%)',
    glowColor: 'rgba(242, 161, 84, 0.55)',
    outerRing: 'border-2 border-seaGlass/60 shadow-glow-seaglass',
    opacity: 0.88,
    animationClass: 'animate-ember-breathe',
    scale: 'scale-105',
    label: { ar: 'استقرار مستمر', en: 'Steady breathing' },
  },
  struggling: {
    coreGradient: 'radial-gradient(circle, rgba(139,107,61,0.7) 0%, rgba(70,55,35,0.4) 55%, transparent 75%)',
    glowColor: 'rgba(139, 107, 61, 0.25)',
    opacity: 0.48,
    animationClass: 'animate-ember-pulse-slow',
    scale: 'scale-85',
    label: { ar: 'تحدٍ وهدوء', en: 'Contracted' },
  },
  lapsed: {
    // Crucial: No red! Dimmed, soft warm presence, with best-streak ring preserved
    coreGradient: 'radial-gradient(circle, rgba(242,161,84,0.3) 0%, rgba(139,107,61,0.15) 55%, transparent 80%)',
    glowColor: 'rgba(242, 161, 84, 0.15)',
    outerRing: 'border border-dashed border-sand/30',
    opacity: 0.28,
    animationClass: '',
    scale: 'scale-80',
    label: { ar: 'خفوت مؤقت', en: 'Dimmed presence' },
  },
  recovering: {
    coreGradient: 'radial-gradient(circle, rgba(233,130,111,0.9) 0%, rgba(242,161,84,0.6) 40%, rgba(239,227,207,0.2) 70%, transparent 85%)',
    glowColor: 'rgba(233, 130, 111, 0.55)',
    outerRing: 'border border-dawnRose/50 shadow-glow-rose',
    opacity: 0.78,
    animationClass: 'animate-ember-shimmer',
    scale: 'scale-100',
    label: { ar: 'عودة وانبعاث', en: 'Dawn rose bloom' },
  },
  maintenance: {
    coreGradient: 'radial-gradient(circle, rgba(242,161,84,1) 0%, rgba(239,227,207,0.6) 35%, rgba(127,200,181,0.35) 65%, transparent 85%)',
    glowColor: 'rgba(242, 161, 84, 0.7)',
    outerRing: 'border-2 border-sand/50 shadow-glow-lg',
    opacity: 0.95,
    animationClass: 'animate-ember-breathe',
    scale: 'scale-110',
    label: { ar: 'رسوخ وسكينة', en: 'Serene richness' },
  },
  clinical_escalation: {
    coreGradient: 'radial-gradient(circle, rgba(212,165,116,0.9) 0%, rgba(26,31,43,0.8) 60%, transparent 80%)',
    glowColor: 'rgba(212, 165, 116, 0.4)',
    outerRing: 'border-2 border-urgentCare',
    opacity: 0.85,
    animationClass: '',
    scale: 'scale-95',
    label: { ar: 'رعاية فائقة', en: 'Clinical care focus' },
  },
};

export function Ember({
  state = 'maintaining',
  intensity,
  size = 'md',
  showHalo = true,
  interactive = false,
  reducedMotion = false,
  className,
}: EmberProps) {
  const config = stateConfigs[state] || stateConfigs.maintaining;

  const sizeClasses = {
    sm: 'w-24 h-24',
    md: 'w-48 h-48 sm:w-56 sm:h-56',
    lg: 'w-64 h-64 sm:w-80 sm:h-80 md:w-96 md:h-96',
  };

  const finalOpacity = intensity !== undefined ? intensity : config.opacity;
  const isLapsed = state === 'lapsed';
  const isMaintaining = state === 'maintaining' || state === 'maintenance';

  return (
    <div
      role="img"
      aria-label={`Intention light: ${config.label.en} (${config.label.ar})`}
      className={cn(
        'relative inline-flex items-center justify-center transition-all duration-700 select-none',
        sizeClasses[size],
        interactive && 'cursor-pointer hover:scale-105 active:scale-95',
        className
      )}
    >
      {/* Best-streak / Continuity halo ring */}
      {(showHalo || isLapsed || isMaintaining) && (
        <div
          className={cn(
            'absolute inset-[-12%] rounded-full transition-all duration-700 pointer-events-none',
            config.outerRing || (isLapsed ? 'border border-dashed border-sand/30' : 'border border-sand/10'),
            !reducedMotion && isMaintaining && 'animate-ember-breathe'
          )}
          style={{
            opacity: isLapsed ? 0.4 : finalOpacity * 0.7,
          }}
        />
      )}

      {/* Atmospheric Ambient Glow Layer */}
      <div
        className={cn(
          'absolute inset-0 rounded-full blur-2xl transition-all duration-700 pointer-events-none',
          !reducedMotion && config.animationClass
        )}
        style={{
          backgroundColor: config.glowColor,
          opacity: finalOpacity * 0.6,
          transform: config.scale,
        }}
      />

      {/* Secondary Soft Depth Layer */}
      <div
        className={cn(
          'absolute inset-[10%] rounded-full blur-md transition-all duration-500 pointer-events-none',
          !reducedMotion && config.animationClass
        )}
        style={{
          background: config.coreGradient,
          opacity: finalOpacity * 0.85,
        }}
      />

      {/* Inner Living Core */}
      <div
        className={cn(
          'relative w-[70%] h-[70%] rounded-full transition-all duration-500 shadow-inner flex items-center justify-center',
          !reducedMotion && config.animationClass
        )}
        style={{
          background: config.coreGradient,
          opacity: finalOpacity,
          boxShadow: `0 0 40px ${config.glowColor}`,
        }}
      >
        {/* Central Pure Radiance Pinpoint */}
        <div
          className="w-3 h-3 rounded-full bg-sand/80 blur-[1px] transition-transform duration-500"
          style={{
            opacity: Math.min(finalOpacity + 0.2, 1),
          }}
        />
      </div>

      {/* Lapsed compassionate badge/hint: Intention remains */}
      {isLapsed && (
        <div className="absolute -bottom-7 px-3 py-1 rounded-full bg-deepDusk/90 border border-sand/20 text-[11px] text-onDarkMuted font-mono whitespace-nowrap">
          <span>نورك محفوظ • Light preserved</span>
        </div>
      )}
    </div>
  );
}
