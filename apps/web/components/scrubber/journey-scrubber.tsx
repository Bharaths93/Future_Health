'use client';

import * as React from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { Play, Pause, ChevronLeft, ChevronRight, Minimize2, Maximize2, Sparkles } from 'lucide-react';
import { useJourneyScrubber } from '../../lib/useJourneyScrubber';
import { cn } from '../../lib/utils';
import { Ember } from '../ember';

export function JourneyScrubber() {
  const locale = useLocale();
  const t = useTranslations('scrubber');
  const [isMinimized, setIsMinimized] = React.useState(false);
  const {
    currentStepIndex,
    currentStep,
    totalSteps,
    isPlaying,
    goToStep,
    nextStep,
    prevStep,
    togglePlay,
    steps,
  } = useJourneyScrubber();

  const isRtl = locale === 'ar';

  return (
    <aside
      aria-label={t('title')}
      className={cn(
        'fixed bottom-0 start-0 end-0 z-50 transition-all duration-300 border-t border-sand/20 bg-nightInk/95 backdrop-blur-xl shadow-2xl',
        isMinimized ? 'translate-y-[calc(100%-48px)]' : 'translate-y-0'
      )}
    >
      {/* Header bar / minimize handle */}
      <div className="max-w-7xl mx-auto flex items-center justify-between px-4 py-2 border-b border-sand/10">
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-ember/15 border border-ember/30 text-ember text-xs font-semibold">
            <Sparkles className="w-3 h-3" />
            <span>{locale === 'ar' ? 'عرض تجريبي • رحلة عائشة' : 'Demo • Aisha’s Journey'}</span>
          </span>
          <span className="text-xs text-onDarkMuted hidden sm:inline-block">
            {currentStep.week} • {locale === 'ar' ? `اليوم ${currentStep.day}` : `Day ${currentStep.day}`}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-sand/80 font-medium">
            {locale === 'ar' ? currentStep.title_ar : currentStep.title_en}
          </span>
          <button
            onClick={() => setIsMinimized(!isMinimized)}
            className="p-1 rounded text-onDarkMuted hover:text-sand hover:bg-deepDusk min-h-[36px] min-w-[36px] inline-flex items-center justify-center transition-colors"
            aria-label={isMinimized ? 'Expand scrubber' : 'Minimize scrubber'}
          >
            {isMinimized ? <Maximize2 className="w-4 h-4" /> : <Minimize2 className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Main Scrubber Control Area */}
      <div className="max-w-7xl mx-auto px-4 py-3">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          {/* Controls: Play/Pause, Step navigation, Mini Ember state preview */}
          <div className="flex items-center gap-3">
            {/* Play/Pause Button */}
            <button
              onClick={togglePlay}
              className="p-2.5 rounded-full bg-ember text-nightInk hover:bg-ember/90 transition-all shadow-glow-sm min-h-[44px] min-w-[44px] flex items-center justify-center"
              aria-label={isPlaying ? t('pause') : t('play')}
              title={`${isPlaying ? t('pause') : t('play')} (Space)`}
            >
              {isPlaying ? <Pause className="w-4 h-4 fill-current" /> : <Play className="w-4 h-4 fill-current ms-0.5" />}
            </button>

            {/* Prev Button */}
            <button
              onClick={isRtl ? nextStep : prevStep}
              disabled={isRtl ? currentStepIndex === totalSteps - 1 : currentStepIndex === 0}
              className="p-2 rounded-full border border-sand/20 text-sand hover:bg-deepDusk disabled:opacity-30 disabled:pointer-events-none min-h-[44px] min-w-[44px] flex items-center justify-center"
              aria-label="Previous step"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>

            {/* Next Button */}
            <button
              onClick={isRtl ? prevStep : nextStep}
              disabled={isRtl ? currentStepIndex === 0 : currentStepIndex === totalSteps - 1}
              className="p-2 rounded-full border border-sand/20 text-sand hover:bg-deepDusk disabled:opacity-30 disabled:pointer-events-none min-h-[44px] min-w-[44px] flex items-center justify-center"
              aria-label="Next step"
            >
              <ChevronRight className="w-4 h-4" />
            </button>

            {/* Step Counter Indicator */}
            <div className="flex items-center gap-2 ps-2">
              <Ember state={currentStep.ember_state} size="sm" showHalo={false} className="!w-7 !h-7" />
              <div className="flex flex-col">
                <span className="text-xs font-semibold text-sand">
                  {locale === 'ar' ? `المحطة ${currentStep.step_number} من ${totalSteps}` : `Step ${currentStep.step_number} of ${totalSteps}`}
                </span>
                <span className="text-[11px] text-onDarkMuted capitalize">
                  {currentStep.ember_state.replace('_', ' ')}
                </span>
              </div>
            </div>
          </div>

          {/* 10 Step Interactive Timeline Indicator */}
          <div className="flex-1 max-w-2xl">
            <div className="grid grid-cols-10 gap-1.5 sm:gap-2 items-center">
              {steps.map((s, idx) => {
                const isActive = idx === currentStepIndex;
                const isPassed = idx < currentStepIndex;
                return (
                  <button
                    key={s.step_number}
                    onClick={() => goToStep(idx)}
                    className={cn(
                      'group relative h-9 rounded-md transition-all flex flex-col items-center justify-center border focus:outline-none focus:ring-2 focus:ring-ember min-h-[36px]',
                      isActive
                        ? 'bg-ember/25 border-ember text-ember font-bold shadow-glow-sm scale-105'
                        : isPassed
                        ? 'bg-sand/15 border-sand/20 text-sand/70 hover:bg-sand/25'
                        : 'bg-mutedDusk/50 border-sand/10 text-onDarkMuted hover:bg-mutedDusk'
                    )}
                    aria-label={`Step ${s.step_number}: ${s.title_en}`}
                  >
                    <span className="text-xs">{s.step_number}</span>
                    <span
                      className={cn(
                        'w-1.5 h-1.5 rounded-full mt-0.5',
                        isActive
                          ? 'bg-ember'
                          : s.ember_state === 'lapsed'
                          ? 'bg-dimEmber'
                          : s.ember_state === 'recovering'
                          ? 'bg-dawnRose'
                          : s.ember_state === 'maintaining'
                          ? 'bg-seaGlass'
                          : 'bg-sand/30'
                      )}
                    />
                  </button>
                );
              })}
            </div>
          </div>

          {/* Current Step Description summary */}
          <div className="hidden lg:block max-w-xs text-xs text-onDarkMuted border-s border-sand/10 ps-3">
            <p className="line-clamp-2">
              {locale === 'ar' ? currentStep.description_ar : currentStep.description_en}
            </p>
          </div>
        </div>
      </div>
    </aside>
  );
}
