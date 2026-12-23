'use client';

import * as React from 'react';
import Link from 'next/link';
import { useLocale, useTranslations } from 'next-intl';
import { Flame, Trophy, CheckCircle2, ChevronRight, ChevronLeft, ArrowDownRight, ArrowDownLeft, Clock, Sparkles } from 'lucide-react';
import { Ember } from '../../../components/ember';
import { Card, CardContent } from '../../../components/ui/card';
import { Button } from '../../../components/ui/button';
import { Skeleton } from '../../../components/ui/skeleton';
import { api } from '../../../lib/api';
import { User, Recommendation, DashboardMetrics, BehaviorState, Action } from '../../../../../packages/shared/api-contract/types';

export default function HomePage() {
  const locale = useLocale();
  const t = useTranslations('home');
  const tCommon = useTranslations('common');

  const [isLoading, setIsLoading] = React.useState(true);
  const [user, setUser] = React.useState<User | null>(null);
  const [recommendation, setRecommendation] = React.useState<Recommendation | null>(null);
  const [metrics, setMetrics] = React.useState<DashboardMetrics | null>(null);
  const [activeAction, setActiveAction] = React.useState<Action | null>(null);
  const [isSmallerActive, setIsSmallerActive] = React.useState(false);
  const [completedToday, setCompletedToday] = React.useState(false);
  const [emberState, setEmberState] = React.useState<BehaviorState>('maintaining');

  React.useEffect(() => {
    Promise.all([
      api.getUser(),
      api.getTodayRecommendation(),
      api.getMetrics(),
    ]).then(([userData, recData, metricsData]) => {
      setUser(userData);
      setRecommendation(recData);
      setMetrics(metricsData);
      if (recData.actions && recData.actions.length > 0) {
        setActiveAction(recData.actions[0]);
      }
      setEmberState(api.getCurrentState());
      setIsLoading(false);
    });
  }, []);

  const handleComplete = () => {
    setCompletedToday(true);
    setEmberState('maintenance');
    if (activeAction) {
      api.recordDecision(activeAction.action_id, 'accept');
    }
  };

  const toggleSmaller = () => {
    setIsSmallerActive(!isSmallerActive);
  };

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto py-8 space-y-8">
        <Skeleton className="h-10 w-48 mx-auto" />
        <Skeleton className="w-56 h-56 rounded-full mx-auto" />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Skeleton className="h-28 rounded-xl" />
          <Skeleton className="h-28 rounded-xl" />
          <Skeleton className="h-28 rounded-xl" />
        </div>
        <Skeleton className="h-44 rounded-xl" />
      </div>
    );
  }

  const ArrowIcon = locale === 'ar' ? ChevronLeft : ChevronRight;
  const SmallerArrow = locale === 'ar' ? ArrowDownLeft : ArrowDownRight;

  return (
    <div className="max-w-4xl mx-auto py-6 sm:py-10 space-y-8">
      {/* Centered Ember & Editorial Greeting */}
      <div className="flex flex-col items-center text-center space-y-4">
        <div className="relative py-2">
          <Ember
            state={emberState}
            size="lg"
            showHalo={true}
            interactive={true}
          />
        </div>

        <div className="space-y-1">
          <h1 className="text-3xl sm:text-4xl font-bold font-display text-sand">
            {t('greeting', { name: user?.display_name || 'عائشة' })}
          </h1>
          <p className="text-sm text-onDarkMuted max-w-md mx-auto">
            {locale === 'ar'
              ? 'نيّتك متقدة اليوم. خطوتك المعتدلة تحفظ هالتك وزخمك.'
              : 'Your intention burns warm today. A right-sized step preserves your streak.'}
          </p>
        </div>
      </div>

      {/* Streaks & Progress Hero Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {/* Current Streak */}
        <Card className="p-5 border-sand/15 bg-deepDusk/80 relative overflow-hidden">
          <div className="flex items-center justify-between">
            <span className="text-xs text-onDarkMuted uppercase font-mono tracking-wider">
              {t('currentStreak')}
            </span>
            <Flame className="w-5 h-5 text-ember" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl sm:text-4xl font-bold font-display text-ember">
              {metrics?.current_streak_days || 4}
            </span>
            <span className="text-sm text-sand/70">{t('days')}</span>
          </div>
          <div className="mt-2 text-xs text-seaGlass flex items-center gap-1">
            <span className="inline-block w-1.5 h-1.5 rounded-full bg-seaGlass" />
            <span>{locale === 'ar' ? 'مستمر بثبات' : 'Steady streak'}</span>
          </div>
        </Card>

        {/* Best Streak */}
        <Card className="p-5 border-sand/15 bg-deepDusk/80">
          <div className="flex items-center justify-between">
            <span className="text-xs text-onDarkMuted uppercase font-mono tracking-wider">
              {t('bestStreak')}
            </span>
            <Trophy className="w-5 h-5 text-sand/60" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl sm:text-4xl font-bold font-display text-sand">
              {metrics?.best_streak_days || 14}
            </span>
            <span className="text-sm text-sand/70">{t('days')}</span>
          </div>
          <div className="mt-2 text-xs text-onDarkMuted">
            {locale === 'ar' ? 'سلسلتك القياسية محفوظة' : 'Record preserved'}
          </div>
        </Card>

        {/* Total Progress */}
        <Card className="p-5 border-sand/15 bg-deepDusk/80">
          <div className="flex items-center justify-between">
            <span className="text-xs text-onDarkMuted uppercase font-mono tracking-wider">
              {t('totalProgress')}
            </span>
            <Sparkles className="w-5 h-5 text-seaGlass" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-3xl sm:text-4xl font-bold font-display text-seaGlass">
              {metrics?.total_completions || 38}
            </span>
            <span className="text-sm text-sand/70">{t('completions')}</span>
          </div>
          <div className="mt-2 text-xs text-onDarkMuted">
            {locale === 'ar' ? 'خطوات متراكمة بنجاح' : 'Cumulative achievements'}
          </div>
        </Card>
      </div>

      {/* Today's Action Card */}
      {activeAction && (
        <Card
          glow={completedToday ? 'seaglass' : 'ember'}
          className="p-6 sm:p-8 border-sand/20"
        >
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
            <div className="space-y-3 flex-1">
              <div className="flex items-center gap-3">
                <span className="px-3 py-1 rounded-full bg-ember/20 text-ember text-xs font-semibold uppercase tracking-wider border border-ember/30">
                  {t('todayAction')}
                </span>
                <span className="flex items-center gap-1.5 text-xs text-onDarkMuted font-mono">
                  <Clock className="w-3.5 h-3.5" />
                  <span>
                    {isSmallerActive
                      ? activeAction.minimum_version.duration_minutes
                      : activeAction.duration_minutes}{' '}
                    {locale === 'ar' ? 'دقيقة' : 'min'}
                  </span>
                </span>
              </div>

              <h2 className="text-2xl font-bold font-display text-sand">
                {isSmallerActive
                  ? locale === 'ar'
                    ? activeAction.minimum_version.title_ar
                    : activeAction.minimum_version.title_en
                  : locale === 'ar'
                  ? activeAction.title_ar
                  : activeAction.title_en}
              </h2>

              <p className="text-sm text-onDarkMuted leading-relaxed max-w-xl">
                {locale === 'ar' ? activeAction.description_ar : activeAction.description_en}
              </p>

              {/* Downscale to smaller version trigger */}
              <button
                type="button"
                onClick={toggleSmaller}
                className="inline-flex items-center gap-1.5 text-xs text-ember hover:text-ember/80 font-medium pt-1 underline underline-offset-4 min-h-[36px]"
              >
                <SmallerArrow className="w-3.5 h-3.5" />
                <span>
                  {isSmallerActive
                    ? locale === 'ar'
                      ? 'العودة للخيار الأصلي'
                      : 'Back to full version'
                    : t('smallerVersion')}
                </span>
              </button>
            </div>

            {/* Action Decision buttons */}
            <div className="flex flex-col sm:flex-row md:flex-col gap-3 min-w-[200px]">
              {completedToday ? (
                <div className="flex items-center justify-center gap-2 p-3.5 rounded-lg bg-seaGlass/20 border border-seaGlass/40 text-seaGlass font-semibold">
                  <CheckCircle2 className="w-5 h-5" />
                  <span>{locale === 'ar' ? 'تم الإنجاز بنجاح!' : 'Completed!'}</span>
                </div>
              ) : (
                <Button
                  variant="primary"
                  size="lg"
                  onClick={handleComplete}
                  className="w-full gap-2"
                >
                  <CheckCircle2 className="w-5 h-5" />
                  <span>{tCommon('accept')}</span>
                </Button>
              )}

              <Link
                href={`/${locale}/actions`}
                className="inline-flex items-center justify-center gap-2 p-2.5 rounded-md border border-sand/20 text-xs text-sand hover:bg-deepDusk min-h-[44px] transition-colors"
              >
                <span>{locale === 'ar' ? 'استعراض البدائل الثلاثة' : 'View 3 Alternatives'}</span>
                <ArrowIcon className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>
        </Card>
      )}

      {/* Quick Access Grid to Coach and Recovery */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Link
          href={`/${locale}/coach`}
          className="group block p-5 rounded-lg border border-sand/10 bg-deepDusk/60 hover:bg-deepDusk hover:border-sand/25 transition-all"
        >
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-sand group-hover:text-ember transition-colors">
              {locale === 'ar' ? 'تحدث مع الموجه الهادئ' : 'Talk with Coach'}
            </h3>
            <ArrowIcon className="w-4 h-4 text-onDarkMuted group-hover:text-sand transition-transform group-hover:translate-x-1" />
          </div>
          <p className="text-xs text-onDarkMuted mt-1">
            {locale === 'ar'
              ? 'توجيه داعم ومتعاطف محمي بضوابط السلامة الصارمة.'
              : 'Empathetic guidance protected by clinical guardrails.'}
          </p>
        </Link>

        <Link
          href={`/${locale}/recovery`}
          className="group block p-5 rounded-lg border border-sand/10 bg-deepDusk/60 hover:bg-deepDusk hover:border-sand/25 transition-all"
        >
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-sand group-hover:text-dawnRose transition-colors">
              {locale === 'ar' ? 'محطة الاستراحة والعودة' : 'Recovery Check-in'}
            </h3>
            <ArrowIcon className="w-4 h-4 text-onDarkMuted group-hover:text-sand transition-transform group-hover:translate-x-1" />
          </div>
          <p className="text-xs text-onDarkMuted mt-1">
            {locale === 'ar'
              ? 'توقفت مؤخرًا؟ التوقف ليس فشلًا. عُد بخطوة لطيفة.'
              : 'Paused recently? A pause is not failure. Return gently.'}
          </p>
        </Link>
      </div>
    </div>
  );
}
