'use client';

import * as React from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { Sparkles, CheckCircle2, Clock, ShieldCheck, HeartHandshake, RefreshCw, Trophy, ArrowRight, ArrowLeft } from 'lucide-react';
import { Ember } from '../../../components/ember';
import { Card, CardContent } from '../../../components/ui/card';
import { Button } from '../../../components/ui/button';
import { Skeleton } from '../../../components/ui/skeleton';
import { BarrierType, BehaviorState } from '../../../../../packages/shared/api-contract/types';
import { api } from '../../../lib/api';
import { cn } from '../../../lib/utils';

export default function RecoveryPage() {
  const locale = useLocale();
  const t = useTranslations('recovery');
  const tCommon = useTranslations('common');

  const [isLoading, setIsLoading] = React.useState(true);
  const [selectedReason, setSelectedReason] = React.useState<BarrierType | null>('family_responsibility');
  const [actionChoice, setActionChoice] = React.useState<'5min' | '2min'>('5min');
  const [isCompleted, setIsCompleted] = React.useState(false);
  const [emberState, setEmberState] = React.useState<BehaviorState>('lapsed');

  React.useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 250);
    return () => clearTimeout(timer);
  }, []);

  const reasons: { id: BarrierType; label: string }[] = [
    { id: 'time', label: t('time') },
    { id: 'energy', label: t('energy') },
    { id: 'mood', label: t('mood') },
    { id: 'travel', label: t('travel') },
    { id: 'family_responsibility', label: t('familyResponsibility') },
    { id: 'other', label: t('other') },
  ];

  const handleCompleteComeback = () => {
    setIsCompleted(true);
    setEmberState('recovering');
    api.setCurrentState('recovering');
  };

  if (isLoading) {
    return (
      <div className="max-w-3xl mx-auto py-8 space-y-6">
        <Skeleton className="w-48 h-48 rounded-full mx-auto" />
        <Skeleton className="h-8 w-64 mx-auto" />
        <Skeleton className="h-4 w-96 mx-auto" />
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 pt-4">
          <Skeleton className="h-14 rounded-lg" />
          <Skeleton className="h-14 rounded-lg" />
          <Skeleton className="h-14 rounded-lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto py-6 sm:py-10 space-y-8">
      {/* Top Dimmed/Recovering Ember */}
      <div className="flex flex-col items-center text-center space-y-4">
        <div className="relative py-2">
          <Ember
            state={emberState}
            size="lg"
            showHalo={true}
            interactive={true}
          />
        </div>

        <div className="space-y-2 max-w-xl mx-auto">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-deepDusk border border-sand/15 text-xs text-sand/80">
            <HeartHandshake className="w-3.5 h-3.5 text-dawnRose" />
            <span>{locale === 'ar' ? 'مساحة بلا لوم أو أحكام' : 'Judgment-free sanctuary'}</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-bold font-display text-sand">
            {t('title')}
          </h1>

          <p className="text-sm text-onDarkMuted leading-relaxed">
            {t('message')}
          </p>
        </div>
      </div>

      {/* Preservation Guarantees Card */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="p-4 rounded-xl bg-deepDusk/80 border border-sand/10 flex items-center gap-3">
          <ShieldCheck className="w-5 h-5 text-seaGlass flex-shrink-0" />
          <span className="text-xs text-sand/80">{t('progressPreserved')}</span>
        </div>
        <div className="p-4 rounded-xl bg-deepDusk/80 border border-sand/10 flex items-center gap-3">
          <Trophy className="w-5 h-5 text-ember flex-shrink-0" />
          <span className="text-xs text-sand/80">{t('bestStreakKept')}</span>
        </div>
      </div>

      {/* Step 1: Barrier Reason Chips */}
      {!isCompleted && (
        <Card className="p-6 sm:p-8 border-sand/15 bg-deepDusk/90 space-y-4">
          <div>
            <h2 className="text-lg font-semibold text-sand">
              {t('whyQuestion')}
            </h2>
            <p className="text-xs text-onDarkMuted mt-0.5">
              {locale === 'ar'
                ? 'فهم التحدي يساعدنا على اقتراح خطوة تناسب ظروفك الحالية تمامًا.'
                : 'Understanding the hurdle helps us tailor the easiest return step.'}
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5 pt-2">
            {reasons.map((r) => {
              const isSelected = selectedReason === r.id;
              return (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => setSelectedReason(r.id)}
                  className={cn(
                    'p-3 rounded-lg border text-start text-xs font-medium transition-all min-h-[48px] flex items-center justify-between',
                    isSelected
                      ? 'border-ember bg-ember/15 text-ember shadow-glow-sm'
                      : 'border-sand/10 bg-nightInk/60 text-sand/70 hover:border-sand/20 hover:text-sand'
                  )}
                >
                  <span>{r.label}</span>
                  {isSelected && <CheckCircle2 className="w-4 h-4 text-ember flex-shrink-0 ms-1" />}
                </button>
              );
            })}
          </div>
        </Card>
      )}

      {/* Step 2: Comeback Step Action Card */}
      {!isCompleted ? (
        <Card glow="rose" className="p-6 sm:p-8 border-dawnRose/30 bg-deepDusk">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="px-3 py-1 rounded-full bg-dawnRose/20 text-dawnRose border border-dawnRose/30 text-xs font-semibold uppercase tracking-wider">
                {t('comebackAction')}
              </span>
              <span className="flex items-center gap-1.5 text-xs text-dawnRose font-mono">
                <Clock className="w-3.5 h-3.5" />
                <span>
                  {actionChoice === '5min' ? t('comebackMinutes', { minutes: 5 }) : t('comebackMinutes', { minutes: 2 })}
                </span>
              </span>
            </div>

            <div className="space-y-1">
              <h3 className="text-2xl font-bold font-display text-sand">
                {actionChoice === '5min' ? t('comeback5min') : t('comeback2min')}
              </h3>
              <p className="text-xs text-onDarkMuted">
                {locale === 'ar'
                  ? 'خطوة سهلة وخفيفة لكسر جمود التوقف دون أي إجهاد.'
                  : 'A gentle, frictionless step to dissolve hesitation without exhaustion.'}
              </p>
            </div>

            {/* Toggle to 2-minute version */}
            <div className="pt-1">
              <button
                type="button"
                onClick={() => setActionChoice(actionChoice === '5min' ? '2min' : '5min')}
                className="text-xs text-sand/70 hover:text-sand underline underline-offset-4 min-h-[36px] inline-flex items-center"
              >
                {actionChoice === '5min' ? t('declinedOffer') : locale === 'ar' ? 'العودة لـ ٥ دقائق' : 'Switch back to 5 min'}
              </button>
            </div>

            <div className="pt-4 border-t border-sand/10">
              <Button
                variant="primary"
                size="lg"
                onClick={handleCompleteComeback}
                className="w-full gap-2 shadow-glow-rose bg-dawnRose hover:bg-dawnRose/90 text-nightInk"
              >
                <Sparkles className="w-5 h-5" />
                <span>{locale === 'ar' ? 'إنجاز خطوة العودة وإيقاد الجذوة' : 'Complete Comeback & Relight'}</span>
              </Button>
            </div>
          </div>
        </Card>
      ) : (
        /* Completed Celebratory Relight Card */
        <Card glow="rose" className="p-8 border-dawnRose/40 bg-deepDusk text-center space-y-4">
          <div className="w-12 h-12 rounded-full bg-dawnRose/20 border border-dawnRose/40 text-dawnRose flex items-center justify-center mx-auto shadow-glow-rose">
            <Sparkles className="w-6 h-6 animate-pulse" />
          </div>

          <div className="space-y-1">
            <h2 className="text-2xl sm:text-3xl font-bold font-display text-sand">
              {t('completed')}
            </h2>
            <p className="text-sm text-onDarkMuted max-w-md mx-auto">
              {locale === 'ar'
                ? 'عاد النور لينبض بالدفء. خطواتك الصغيرة تصنع الفارق الحقيقي.'
                : 'The light pulses warmly once again. Small steps create genuine transformation.'}
            </p>
          </div>

          <div className="pt-4 flex justify-center">
            <Button
              variant="outline"
              onClick={() => {
                window.location.href = `/${locale}/home`;
              }}
              className="gap-2 border-sand/30"
            >
              <span>{locale === 'ar' ? 'الذهاب لصفحة اليوم' : 'Go to Today'}</span>
              {locale === 'ar' ? <ArrowLeft className="w-4 h-4" /> : <ArrowRight className="w-4 h-4" />}
            </Button>
          </div>
        </Card>
      )}
    </div>
  );
}
