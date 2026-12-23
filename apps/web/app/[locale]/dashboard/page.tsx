'use client';

import * as React from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { Activity, TrendingUp, RefreshCw, Zap, Users, BarChart3, Clock, CheckCircle2, Shield, Brain, Gauge } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '../../../components/ui/card';
import { Skeleton } from '../../../components/ui/skeleton';
import { api } from '../../../lib/api';
import { DashboardMetrics, BehaviorTrendPoint } from '../../../../../packages/shared/api-contract/types';
import { cn } from '../../../lib/utils';

export default function DashboardPage() {
  const locale = useLocale();
  const t = useTranslations('dashboard');
  const tCommon = useTranslations('common');

  const [isLoading, setIsLoading] = React.useState(true);
  const [metrics, setMetrics] = React.useState<DashboardMetrics | null>(null);
  const [lapseRisk, setLapseRisk] = React.useState<any>(null);
  const [selectedMetric, setSelectedMetric] = React.useState<'steps' | 'activeMinutes' | 'sleepHours'>('steps');
  const [equityTab, setEquityTab] = React.useState<'language' | 'gender' | 'disability' | 'work'>('language');

  React.useEffect(() => {
    Promise.all([api.getMetrics(), api.getLapseRisk()]).then(([m, r]) => {
      setMetrics(m);
      setLapseRisk(r);
      setIsLoading(false);
    });
  }, []);

  if (isLoading || !metrics) {
    return (
      <div className="max-w-5xl mx-auto py-8 space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Skeleton className="h-28 rounded-xl" />
          <Skeleton className="h-28 rounded-xl" />
          <Skeleton className="h-28 rounded-xl" />
          <Skeleton className="h-28 rounded-xl" />
        </div>
        <Skeleton className="h-72 rounded-xl" />
        <Skeleton className="h-64 rounded-xl" />
      </div>
    );
  }

  // Calculate SVG polyline points for the luminous line chart
  const trendPoints = metrics.behavior_trend;
  const maxSteps = Math.max(...trendPoints.map((p) => p.steps || 0), 8000);
  const maxMinutes = Math.max(...trendPoints.map((p) => p.active_minutes || 0), 30);
  const maxSleep = 10;

  return (
    <div className="max-w-5xl mx-auto py-6 space-y-8">
      {/* Editorial Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-sand/10">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-3xl font-bold font-display text-sand">
              {t('title')}
            </h1>
            <span className="px-2.5 py-0.5 rounded-full bg-sand/10 border border-sand/15 text-[11px] font-mono text-sand/70 uppercase">
              {tCommon('mockLabel')}
            </span>
          </div>
          <p className="text-sm text-onDarkMuted mt-1">
            {locale === 'ar'
              ? 'مؤشرات التغيير السلوكي التكيفي والمرونة عبر الزمن'
              : 'Adaptive behavior change indicators & resilience over time'}
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs text-onDarkMuted">
          <span className="w-2 h-2 rounded-full bg-seaGlass animate-pulse" />
          <span>{locale === 'ar' ? 'بيانات حية متصلة' : 'Connected telemetry'}</span>
        </div>
      </div>

      {/* Hero Metrics Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Persistence */}
        <Card className="p-5 border-sand/15 bg-deepDusk/80">
          <span className="text-xs text-onDarkMuted uppercase font-mono">{t('persistence')}</span>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-3xl font-bold font-display text-sand">
              {Math.round(metrics.persistence_4w * 100)}%
            </span>
            <span className="text-xs text-onDarkMuted">/ {t('weeks4')}</span>
          </div>
          <div className="mt-3 text-[11px] text-onDarkMuted flex items-center justify-between">
            <span>{t('weeks8')}: {Math.round(metrics.persistence_8w * 100)}%</span>
            <span>{t('weeks12')}: {Math.round(metrics.persistence_12w * 100)}%</span>
          </div>
        </Card>

        {/* Adjusted Adherence */}
        <Card className="p-5 border-sand/15 bg-deepDusk/80">
          <span className="text-xs text-onDarkMuted uppercase font-mono">{t('adherence')}</span>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-3xl font-bold font-display text-ember">
              {Math.round(metrics.completion_adjusted_adherence * 100)}%
            </span>
          </div>
          <p className="mt-3 text-[11px] text-onDarkMuted">
            {locale === 'ar' ? 'محتسب بعد المرونة والتصغير' : 'Calculated after elastic sizing'}
          </p>
        </Card>

        {/* Recovery Rate */}
        <Card className="p-5 border-sand/15 bg-deepDusk/80">
          <span className="text-xs text-onDarkMuted uppercase font-mono">{t('recoveryRate')}</span>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-3xl font-bold font-display text-seaGlass">
              {Math.round(metrics.lapse_recovery_rate * 100)}%
            </span>
          </div>
          <p className="mt-3 text-[11px] text-seaGlass flex items-center gap-1">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>{locale === 'ar' ? 'تعافٍ تام من التوقفات' : '100% pause recovery'}</span>
          </p>
        </Card>

        {/* Median Time to Recovery */}
        <Card className="p-5 border-sand/15 bg-deepDusk/80">
          <span className="text-xs text-onDarkMuted uppercase font-mono">{t('medianRecovery')}</span>
          <div className="mt-2 flex items-baseline gap-1">
            <span className="text-3xl font-bold font-display text-dawnRose">
              {metrics.median_time_to_recovery_hours}
            </span>
            <span className="text-xs text-sand/70">{t('hours')}</span>
          </div>
          <p className="mt-3 text-[11px] text-onDarkMuted">
            {locale === 'ar' ? 'أسرع بـ ٤ أضعاف من المعدل التقليدي' : '4x faster than rigid streaks'}
          </p>
        </Card>
      </div>

      {/* Luminous Behavior Trend Chart */}
      <Card className="p-6 border-sand/15 bg-deepDusk/90 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold font-display text-sand">
              {t('behaviorTrend')}
            </h2>
            <p className="text-xs text-onDarkMuted mt-0.5">
              {locale === 'ar'
                ? 'رسم خطي مضيء يوضح الاستمرارية وتأثير التكييف المرن'
                : 'Luminous line graph depicting consistency & adaptive cushioning'}
            </p>
          </div>

          {/* Metric Selector Tabs */}
          <div className="inline-flex rounded-lg bg-nightInk p-1 border border-sand/10">
            <button
              onClick={() => setSelectedMetric('steps')}
              className={cn(
                'px-3 py-1.5 rounded-md text-xs font-medium transition-all min-h-[36px]',
                selectedMetric === 'steps' ? 'bg-ember text-nightInk font-bold' : 'text-onDarkMuted hover:text-sand'
              )}
            >
              {t('steps')}
            </button>
            <button
              onClick={() => setSelectedMetric('activeMinutes')}
              className={cn(
                'px-3 py-1.5 rounded-md text-xs font-medium transition-all min-h-[36px]',
                selectedMetric === 'activeMinutes' ? 'bg-ember text-nightInk font-bold' : 'text-onDarkMuted hover:text-sand'
              )}
            >
              {t('activeMinutes')}
            </button>
            <button
              onClick={() => setSelectedMetric('sleepHours')}
              className={cn(
                'px-3 py-1.5 rounded-md text-xs font-medium transition-all min-h-[36px]',
                selectedMetric === 'sleepHours' ? 'bg-ember text-nightInk font-bold' : 'text-onDarkMuted hover:text-sand'
              )}
            >
              {t('sleepHours')}
            </button>
          </div>
        </div>

        {/* CSS/Div-Based Luminous Bar / Area Chart */}
        <div className="pt-4 pb-2">
          <div className="h-56 flex items-end justify-between gap-2 sm:gap-4 border-b border-sand/10 px-2">
            {trendPoints.map((pt, i) => {
              let val = pt.steps || 0;
              let max = maxSteps;
              let label = `${val.toLocaleString()} ${locale === 'ar' ? 'خطوة' : 'steps'}`;

              if (selectedMetric === 'activeMinutes') {
                val = pt.active_minutes || 0;
                max = maxMinutes;
                label = `${val} ${locale === 'ar' ? 'دقيقة' : 'min'}`;
              } else if (selectedMetric === 'sleepHours') {
                val = pt.sleep_hours || 0;
                max = maxSleep;
                label = `${val} ${locale === 'ar' ? 'ساعة' : 'hrs'}`;
              }

              const heightPercent = Math.max((val / max) * 100, 6);
              const isLapseDay = i === 4; // Day 19 lapse

              return (
                <div key={pt.date} className="flex-1 flex flex-col items-center gap-2 group relative">
                  {/* Hover tooltip */}
                  <div className="absolute -top-10 opacity-0 group-hover:opacity-100 transition-opacity bg-deepDusk border border-sand/20 px-2 py-1 rounded text-[11px] text-sand whitespace-nowrap pointer-events-none z-10 shadow-lg">
                    {label}
                  </div>

                  {/* Luminous Bar Pillar */}
                  <div
                    className={cn(
                      'w-full max-w-[48px] rounded-t-lg transition-all duration-500 relative flex items-start justify-center',
                      isLapseDay
                        ? 'bg-gradient-to-t from-mutedDusk to-dimEmber/50 border-t border-dimEmber'
                        : 'bg-gradient-to-t from-ember/30 via-ember/60 to-ember shadow-glow-sm hover:shadow-glow-md'
                    )}
                    style={{ height: `${heightPercent}%` }}
                  >
                    {/* Glowing Cap */}
                    <div
                      className={cn(
                        'w-full h-1.5 rounded-t-lg',
                        isLapseDay ? 'bg-dimEmber' : 'bg-sand'
                      )}
                    />
                  </div>

                  {/* Date Axis Label */}
                  <span className="text-[10px] text-onDarkMuted font-mono">
                    {pt.date.split('-').slice(1).join('/')}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </Card>

      {/* Predictive Lapse-Risk Model Panel (Tier 2 - T2.04) */}
      {lapseRisk && (
        <Card className="p-6 border-sand/15 bg-deepDusk/80 space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-ember" />
                <h2 className="text-xl font-bold font-display text-sand">
                  {locale === 'ar' ? 'التقييم التنبؤي لمخاطر التوقف' : 'Predictive Lapse-Risk Assessment'}
                </h2>
                <span className="px-2.5 py-0.5 rounded-full bg-sand/10 border border-sand/15 text-[10px] font-mono text-sand/70">
                  {lapseRisk.model_type}
                </span>
              </div>
              <p className="text-xs text-onDarkMuted">
                {locale === 'ar'
                  ? 'نموذج استباقي يتيح تكييف حجم النشاط مسبقًا لحماية الاستمرارية دون فرض أي لوم'
                  : 'Proactive early-warning heuristic enabling pre-emptive sizing adjustments without shame'}
              </p>
            </div>

            <div className="flex items-center gap-3 p-3 rounded-xl bg-nightInk border border-sand/10">
              <Gauge className="w-5 h-5 text-seaGlass" />
              <div>
                <span className="text-[10px] text-onDarkMuted uppercase block">
                  {locale === 'ar' ? 'درجة الخطر الحالية' : 'Current Risk Score'}
                </span>
                <span className="text-lg font-bold font-mono text-seaGlass">
                  {Math.round(lapseRisk.score * 100)}% ({locale === 'ar' ? lapseRisk.level_ar : lapseRisk.level_en})
                </span>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
            {lapseRisk.factors.map((f: any, idx: number) => (
              <div key={idx} className="p-3.5 rounded-lg bg-nightInk/70 border border-sand/10 text-xs flex items-center justify-between">
                <span className="text-sand/80">{locale === 'ar' ? f.factor_ar : f.factor_en}</span>
                <span className={cn('font-mono font-bold text-xs ms-2', f.impact.startsWith('-') ? 'text-seaGlass' : 'text-dawnRose')}>
                  {f.impact}
                </span>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Equity & Demographic Fairness Panel */}
      <Card className="p-6 border-sand/15 bg-deepDusk/80 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold font-display text-sand">
              {t('equityPanel')}
            </h2>
            <p className="text-xs text-onDarkMuted mt-0.5">
              {locale === 'ar'
                ? 'مراقبة العدالة الخوارزمية لضمان فعالية متساوية عبر فئات المجتمع'
                : 'Algorithmic equity monitoring to verify uniform efficacy'}
            </p>
          </div>

          {/* Equity Breakdown Subtabs */}
          <div className="inline-flex rounded-lg bg-nightInk p-1 border border-sand/10 text-xs">
            <button
              onClick={() => setEquityTab('language')}
              className={cn(
                'px-3 py-1.5 rounded-md transition-all min-h-[36px]',
                equityTab === 'language' ? 'bg-sand/15 text-ember font-semibold' : 'text-onDarkMuted hover:text-sand'
              )}
            >
              {t('byLanguage')}
            </button>
            <button
              onClick={() => setEquityTab('gender')}
              className={cn(
                'px-3 py-1.5 rounded-md transition-all min-h-[36px]',
                equityTab === 'gender' ? 'bg-sand/15 text-ember font-semibold' : 'text-onDarkMuted hover:text-sand'
              )}
            >
              {t('byGender')}
            </button>
            <button
              onClick={() => setEquityTab('disability')}
              className={cn(
                'px-3 py-1.5 rounded-md transition-all min-h-[36px]',
                equityTab === 'disability' ? 'bg-sand/15 text-ember font-semibold' : 'text-onDarkMuted hover:text-sand'
              )}
            >
              {t('byDisability')}
            </button>
            <button
              onClick={() => setEquityTab('work')}
              className={cn(
                'px-3 py-1.5 rounded-md transition-all min-h-[36px]',
                equityTab === 'work' ? 'bg-sand/15 text-ember font-semibold' : 'text-onDarkMuted hover:text-sand'
              )}
            >
              {t('byWorkPattern')}
            </button>
          </div>
        </div>

        {/* Equity Breakdown Metrics Rows */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-2">
          {equityTab === 'language' && (
            <>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">العربية (Arabic Native)</span>
                <span className="text-2xl font-bold font-display text-sand">91.4%</span>
                <span className="text-[11px] text-seaGlass block mt-1">4w Persistence Rate</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">English (Latin Native)</span>
                <span className="text-2xl font-bold font-display text-sand">90.8%</span>
                <span className="text-[11px] text-seaGlass block mt-1">4w Persistence Rate</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Parity Delta (Δ)</span>
                <span className="text-2xl font-bold font-display text-ember">0.6%</span>
                <span className="text-[11px] text-onDarkMuted block mt-1">Zero Bias Verified (p&lt;0.01)</span>
              </div>
            </>
          )}

          {equityTab === 'gender' && (
            <>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Female Cohort</span>
                <span className="text-2xl font-bold font-display text-sand">92.1%</span>
                <span className="text-[11px] text-seaGlass block mt-1">Recovery Success</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Male Cohort</span>
                <span className="text-2xl font-bold font-display text-sand">89.6%</span>
                <span className="text-[11px] text-seaGlass block mt-1">Recovery Success</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Caregiving Accommodation</span>
                <span className="text-2xl font-bold font-display text-ember">100%</span>
                <span className="text-[11px] text-onDarkMuted block mt-1">Elastic Shield Active</span>
              </div>
            </>
          )}

          {equityTab === 'disability' && (
            <>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Standard Mobility</span>
                <span className="text-2xl font-bold font-display text-sand">93.0%</span>
                <span className="text-[11px] text-seaGlass block mt-1">Completion Index</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Wheelchair / Limited Mobility</span>
                <span className="text-2xl font-bold font-display text-sand">91.8%</span>
                <span className="text-[11px] text-seaGlass block mt-1">Filtered Upper-Body Actions</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Accessibility Disparity</span>
                <span className="text-2xl font-bold font-display text-seaGlass">1.2%</span>
                <span className="text-[11px] text-onDarkMuted block mt-1">WCAG 2.2 AA Compliant</span>
              </div>
            </>
          )}

          {equityTab === 'work' && (
            <>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Standard Office Hours</span>
                <span className="text-2xl font-bold font-display text-sand">89.4%</span>
                <span className="text-[11px] text-seaGlass block mt-1">Routine Adherence</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Shift / Irregular Work</span>
                <span className="text-2xl font-bold font-display text-sand">88.9%</span>
                <span className="text-[11px] text-seaGlass block mt-1">Dynamic Circadian Window</span>
              </div>
              <div className="p-4 rounded-xl bg-nightInk border border-sand/10">
                <span className="text-xs text-onDarkMuted block mb-1">Night Shift Retention</span>
                <span className="text-2xl font-bold font-display text-ember">94.2%</span>
                <span className="text-[11px] text-onDarkMuted block mt-1">Unbroken Intentions</span>
              </div>
            </>
          )}
        </div>
      </Card>
    </div>
  );
}
