'use client';

import * as React from 'react';
import { useRouter } from 'next/navigation';
import { useLocale, useTranslations } from 'next-intl';
import { Activity, Apple, Moon, Wind, Check, ArrowRight, ArrowLeft, Sparkles, MessageCircle, Bell, Smartphone, ShieldCheck } from 'lucide-react';
import { Button } from '../../../components/ui/button';
import { Card, CardContent } from '../../../components/ui/card';
import { Ember } from '../../../components/ember';
import { Skeleton } from '../../../components/ui/skeleton';
import { Behavior, ActionSize, CommunicationChannel } from '../../../../../packages/shared/api-contract/types';
import { cn } from '../../../lib/utils';

export default function OnboardingPage() {
  const locale = useLocale();
  const t = useTranslations('onboarding');
  const tCommon = useTranslations('common');
  const router = useRouter();

  const [isLoading, setIsLoading] = React.useState(true);
  const [step, setStep] = React.useState(1);
  const [selectedLanguage, setSelectedLanguage] = React.useState<string>(locale);
  const [selectedBehavior, setSelectedBehavior] = React.useState<Behavior>('movement');
  const [selectedGoalDesc, setSelectedGoalDesc] = React.useState<string>('Daily gentle movement');
  const [selectedActionSize, setSelectedActionSize] = React.useState<ActionSize>('small');
  const [selectedChannel, setSelectedChannel] = React.useState<CommunicationChannel>('in_app');
  const [isSubmitting, setIsSubmitting] = React.useState(false);

  React.useEffect(() => {
    const timer = setTimeout(() => setIsLoading(false), 300);
    return () => clearTimeout(timer);
  }, []);

  const totalSteps = 5;

  const behaviors = [
    { id: 'movement' as Behavior, title: t('movement'), desc: t('movementDesc'), icon: Activity },
    { id: 'nutrition' as Behavior, title: t('nutrition'), desc: t('nutritionDesc'), icon: Apple },
    { id: 'sleep' as Behavior, title: t('sleep'), desc: t('sleepDesc'), icon: Moon },
    { id: 'smoking_cessation' as Behavior, title: t('smokingCessation'), desc: t('smokingCessationDesc'), icon: Wind },
  ];

  const actionSizes = [
    { id: 'very_small' as ActionSize, title: t('verySmall'), desc: t('verySmallDesc') },
    { id: 'small' as ActionSize, title: t('small'), desc: t('smallDesc') },
    { id: 'moderate' as ActionSize, title: t('moderate'), desc: t('moderateDesc') },
  ];

  const channels = [
    { id: 'in_app' as CommunicationChannel, title: t('inApp'), icon: Smartphone },
    { id: 'push' as CommunicationChannel, title: t('push'), icon: Bell },
    { id: 'whatsapp' as CommunicationChannel, title: t('whatsapp'), icon: MessageCircle },
    { id: 'sms' as CommunicationChannel, title: t('sms'), icon: ShieldCheck },
  ];

  const handleNext = () => {
    if (step < totalSteps) {
      setStep(step + 1);
    } else {
      setIsSubmitting(true);
      setTimeout(() => {
        router.push(`/${locale}/consent`);
      }, 600);
    }
  };

  const handleBack = () => {
    if (step > 1) {
      setStep(step - 1);
    }
  };

  if (isLoading) {
    return (
      <div className="max-w-3xl mx-auto space-y-8 py-8">
        <Skeleton className="h-8 w-48 mx-auto" />
        <Skeleton className="h-4 w-72 mx-auto" />
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-8">
          <Skeleton className="h-36 rounded-lg" />
          <Skeleton className="h-36 rounded-lg" />
          <Skeleton className="h-36 rounded-lg" />
          <Skeleton className="h-36 rounded-lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto py-6 sm:py-10 space-y-8">
      {/* Top Header & Ember Preview */}
      <div className="flex flex-col items-center text-center space-y-4">
        <Ember
          state={step === 1 ? 'onboarding' : step < 4 ? 'exploring' : 'starting'}
          size="sm"
          showHalo={false}
        />
        <div>
          <span className="text-xs uppercase tracking-wider text-ember font-mono">
            {t('progressLabel')}: {step} / {totalSteps}
          </span>
          <h1 className="text-2xl sm:text-4xl font-bold font-display text-sand mt-1">
            {t('welcome')}
          </h1>
        </div>

        {/* Progress Bar */}
        <div className="w-full max-w-xs h-1.5 bg-mutedDusk rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-ember to-dawnRose transition-all duration-300"
            style={{ width: `${(step / totalSteps) * 100}%` }}
          />
        </div>
      </div>

      {/* Step Content */}
      <Card className="p-6 sm:p-8 border-sand/15">
        <CardContent className="p-0 space-y-6">
          {/* Step 1: Language selection */}
          {step === 1 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold text-sand text-start">
                {t('selectLanguage')}
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <button
                  type="button"
                  onClick={() => setSelectedLanguage('ar')}
                  className={cn(
                    'flex items-center justify-between p-5 rounded-lg border text-start transition-all min-h-[56px]',
                    selectedLanguage === 'ar'
                      ? 'border-ember bg-ember/15 text-sand shadow-glow-sm'
                      : 'border-sand/10 bg-deepDusk/60 text-onDarkMuted hover:border-sand/30 hover:text-sand'
                  )}
                >
                  <div className="flex flex-col">
                    <span className="text-lg font-bold">العربية</span>
                    <span className="text-xs opacity-75">Arabic (Default RTL)</span>
                  </div>
                  {selectedLanguage === 'ar' && <Check className="w-5 h-5 text-ember" />}
                </button>

                <button
                  type="button"
                  onClick={() => setSelectedLanguage('en')}
                  className={cn(
                    'flex items-center justify-between p-5 rounded-lg border text-start transition-all min-h-[56px]',
                    selectedLanguage === 'en'
                      ? 'border-ember bg-ember/15 text-sand shadow-glow-sm'
                      : 'border-sand/10 bg-deepDusk/60 text-onDarkMuted hover:border-sand/30 hover:text-sand'
                  )}
                >
                  <div className="flex flex-col">
                    <span className="text-lg font-bold">English</span>
                    <span className="text-xs opacity-75">English (LTR)</span>
                  </div>
                  {selectedLanguage === 'en' && <Check className="w-5 h-5 text-ember" />}
                </button>
              </div>
            </div>
          )}

          {/* Step 2: Behavior Cards */}
          {step === 2 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold text-sand text-start">
                {t('selectBehavior')}
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {behaviors.map((item) => {
                  const Icon = item.icon;
                  const isSelected = selectedBehavior === item.id;
                  return (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => setSelectedBehavior(item.id)}
                      className={cn(
                        'flex flex-col p-5 rounded-lg border text-start transition-all min-h-[56px] relative group',
                        isSelected
                          ? 'border-ember bg-ember/15 text-sand shadow-glow-sm'
                          : 'border-sand/10 bg-deepDusk/60 text-onDarkMuted hover:border-sand/30 hover:text-sand'
                      )}
                    >
                      <div className="flex items-center justify-between w-full mb-2">
                        <div className={cn('p-2.5 rounded-lg', isSelected ? 'bg-ember text-nightInk' : 'bg-mutedDusk text-sand')}>
                          <Icon className="w-5 h-5" />
                        </div>
                        {isSelected && <Check className="w-5 h-5 text-ember" />}
                      </div>
                      <span className="font-semibold text-lg text-sand">{item.title}</span>
                      <p className="text-xs text-onDarkMuted mt-1">{item.desc}</p>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Step 3: Goal Definition */}
          {step === 3 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold text-sand text-start">
                {t('setGoal')}
              </h2>
              <div className="space-y-3">
                <input
                  type="text"
                  value={selectedGoalDesc}
                  onChange={(e) => setSelectedGoalDesc(e.target.value)}
                  placeholder="e.g. Daily gentle walk after dinner"
                  className="w-full ps-4 pe-4 py-3 rounded-lg bg-nightInk border border-sand/20 text-sand placeholder:text-sand/40 focus:outline-none focus:border-ember focus:ring-1 focus:ring-ember min-h-[48px]"
                />
                <div className="p-4 rounded-lg bg-deepDusk/80 border border-sand/10 text-xs text-onDarkMuted space-y-1">
                  <p className="font-medium text-sand">
                    {locale === 'ar' ? 'فلسفة نوايا للهدف:' : 'Nawayah’s Goal Principle:'}
                  </p>
                  <p>
                    {locale === 'ar'
                      ? 'الهدف هنا هو زرع عادة مرنة، لا الوصول لرقم صارم. خطوتك ستتكيف معك دائمًا.'
                      : 'The goal here is to plant an elastic habit, not chase an unforgiving number. Your action will flex with your life.'}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Step 4: Step Size */}
          {step === 4 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold text-sand text-start">
                {t('actionSize')}
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {actionSizes.map((item) => {
                  const isSelected = selectedActionSize === item.id;
                  return (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => setSelectedActionSize(item.id)}
                      className={cn(
                        'flex flex-col p-4 rounded-lg border text-start transition-all min-h-[56px] relative',
                        isSelected
                          ? 'border-ember bg-ember/15 text-sand shadow-glow-sm'
                          : 'border-sand/10 bg-deepDusk/60 text-onDarkMuted hover:border-sand/30 hover:text-sand'
                      )}
                    >
                      <span className="font-bold text-base text-sand">{item.title}</span>
                      <span className="text-xs text-ember font-mono mt-0.5">{item.desc}</span>
                      {isSelected && <Check className="w-4 h-4 text-ember absolute end-3 top-3" />}
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Step 5: Communication Channel */}
          {step === 5 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold text-sand text-start">
                {t('communicationChannel')}
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {channels.map((ch) => {
                  const Icon = ch.icon;
                  const isSelected = selectedChannel === ch.id;
                  return (
                    <button
                      key={ch.id}
                      type="button"
                      onClick={() => setSelectedChannel(ch.id)}
                      className={cn(
                        'flex items-center gap-3 p-4 rounded-lg border text-start transition-all min-h-[56px]',
                        isSelected
                          ? 'border-ember bg-ember/15 text-sand shadow-glow-sm'
                          : 'border-sand/10 bg-deepDusk/60 text-onDarkMuted hover:border-sand/30 hover:text-sand'
                      )}
                    >
                      <div className={cn('p-2.5 rounded-lg', isSelected ? 'bg-ember text-nightInk' : 'bg-mutedDusk text-sand')}>
                        <Icon className="w-5 h-5" />
                      </div>
                      <span className="font-medium text-base text-sand">{ch.title}</span>
                      {isSelected && <Check className="w-5 h-5 text-ember ms-auto" />}
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex items-center justify-between pt-6 border-t border-sand/10">
            {step > 1 ? (
              <Button
                variant="outline"
                onClick={handleBack}
                className="gap-2"
              >
                {locale === 'ar' ? <ArrowRight className="w-4 h-4" /> : <ArrowLeft className="w-4 h-4" />}
                <span>{tCommon('back')}</span>
              </Button>
            ) : (
              <div />
            )}

            <Button
              variant="primary"
              onClick={handleNext}
              loading={isSubmitting}
              className="gap-2"
            >
              <span>{step === totalSteps ? tCommon('continue') : tCommon('continue')}</span>
              {locale === 'ar' ? <ArrowLeft className="w-4 h-4" /> : <ArrowRight className="w-4 h-4" />}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
