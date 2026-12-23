'use client';

import * as React from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { Check, Edit3, X, HelpCircle, Clock, ChevronDown, ChevronUp, Sparkles, SlidersHorizontal } from 'lucide-react';
import { Card, CardContent } from '../../../components/ui/card';
import { Button } from '../../../components/ui/button';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from '../../../components/ui/dialog';
import { Skeleton } from '../../../components/ui/skeleton';
import { api } from '../../../lib/api';
import { Action, Recommendation, UserDecision } from '../../../../../packages/shared/api-contract/types';
import { cn } from '../../../lib/utils';

export default function ActionPlannerPage() {
  const locale = useLocale();
  const t = useTranslations('actionPlanner');
  const tWhy = useTranslations('whyPanel');
  const tCommon = useTranslations('common');

  const [isLoading, setIsLoading] = React.useState(true);
  const [recommendation, setRecommendation] = React.useState<Recommendation | null>(null);
  const [selectedActionId, setSelectedActionId] = React.useState<string | null>(null);
  const [whyModalOpen, setWhyModalOpen] = React.useState(false);
  const [technicalExpanded, setTechnicalExpanded] = React.useState(false);
  const [decisionFeedback, setDecisionFeedback] = React.useState<string | null>(null);
  const [modifyingActionId, setModifyingActionId] = React.useState<string | null>(null);
  const [customDuration, setCustomDuration] = React.useState<number>(10);

  React.useEffect(() => {
    api.getTodayRecommendation().then((rec) => {
      setRecommendation(rec);
      if (rec.actions.length > 0) {
        setSelectedActionId(rec.actions[0].action_id);
      }
      setIsLoading(false);
    });
  }, []);

  const handleDecision = (actionId: string, decision: UserDecision) => {
    api.recordDecision(actionId, decision).then((updated) => {
      setRecommendation(updated);
      setSelectedActionId(actionId);

      if (decision === 'accept') {
        setDecisionFeedback(
          locale === 'ar' ? 'تم اعتماد الخطوة! جذوتك تزداد دفئًا.' : 'Action accepted! Your light grows warmer.'
        );
      } else if (decision === 'modify') {
        setModifyingActionId(actionId);
      } else {
        setDecisionFeedback(t('noGuilt'));
      }
    });
  };

  const handleSaveModification = (actionId: string) => {
    setModifyingActionId(null);
    setDecisionFeedback(
      locale === 'ar'
        ? `تم تكييف الخطوة إلى ${customDuration} دقائق.`
        : `Action adapted to ${customDuration} minutes.`
    );
  };

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto py-8 space-y-6">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-4 w-72" />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-4">
          <Skeleton className="h-80 rounded-xl" />
          <Skeleton className="h-80 rounded-xl" />
          <Skeleton className="h-80 rounded-xl" />
        </div>
      </div>
    );
  }

  const actions = recommendation?.actions || [];

  return (
    <div className="max-w-4xl mx-auto py-6 space-y-8">
      {/* Editorial Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-sand/10">
        <div>
          <h1 className="text-3xl font-bold font-display text-sand">
            {t('title')}
          </h1>
          <p className="text-sm text-onDarkMuted mt-1">
            {t('subtitle')}
          </p>
        </div>

        {/* Why this recommendation button / chip */}
        <Button
          variant="outline"
          size="sm"
          onClick={() => setWhyModalOpen(true)}
          className="gap-2 self-start sm:self-auto border-sand/20 text-xs"
        >
          <HelpCircle className="w-4 h-4 text-ember" />
          <span>{t('whyThis')}</span>
        </Button>
      </div>

      {/* Decision Banner Feedback */}
      {decisionFeedback && (
        <div className="p-4 rounded-xl bg-ember/15 border border-ember/30 text-sand text-sm flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-ember" />
            <span>{decisionFeedback}</span>
          </div>
          <button
            onClick={() => setDecisionFeedback(null)}
            className="text-onDarkMuted hover:text-sand p-1 min-h-[32px] min-w-[32px] flex items-center justify-center"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* 3 Swipeable / Grid Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {actions.map((act, index) => {
          const isSelected = selectedActionId === act.action_id;
          const isModifying = modifyingActionId === act.action_id;

          return (
            <Card
              key={act.action_id}
              glow={isSelected ? 'ember' : 'none'}
              className={cn(
                'flex flex-col justify-between p-6 transition-all duration-300 relative border',
                isSelected
                  ? 'border-ember/40 bg-deepDusk shadow-glow-sm'
                  : 'border-sand/10 bg-deepDusk/70 hover:border-sand/20'
              )}
            >
              <div className="space-y-4">
                {/* Header Tag & Size */}
                <div className="flex items-center justify-between">
                  <span className="px-2.5 py-0.5 rounded-full bg-sand/10 text-[11px] font-mono text-sand/80 uppercase">
                    {locale === 'ar' ? `خيار ${index + 1}` : `Option ${index + 1}`}
                  </span>

                  <span className="flex items-center gap-1 text-xs text-ember font-mono">
                    <Clock className="w-3.5 h-3.5" />
                    <span>{t('duration', { minutes: act.duration_minutes })}</span>
                  </span>
                </div>

                {/* Title & Description */}
                <div className="space-y-2">
                  <h3 className="text-xl font-bold font-display text-sand">
                    {locale === 'ar' ? act.title_ar : act.title_en}
                  </h3>
                  <p className="text-xs text-onDarkMuted leading-relaxed">
                    {locale === 'ar' ? act.description_ar : act.description_en}
                  </p>
                </div>

                {/* Minimum Version Pill */}
                <div className="p-3 rounded-lg bg-nightInk/60 border border-sand/5 text-[11px] text-onDarkMuted">
                  <span className="text-sand/70 font-semibold block mb-0.5">
                    {locale === 'ar' ? 'النسخة المصغرة للراحة:' : 'Minimum fallback:'}
                  </span>
                  <span>
                    {locale === 'ar' ? act.minimum_version.title_ar : act.minimum_version.title_en} (
                    {act.minimum_version.duration_minutes} {locale === 'ar' ? 'د' : 'm'})
                  </span>
                </div>

                {/* Inline Modifier Slider if Modifying */}
                {isModifying && (
                  <div className="p-3 rounded-lg bg-deepDusk border border-ember/30 space-y-2">
                    <div className="flex justify-between text-xs text-sand">
                      <span>{locale === 'ar' ? 'المدة المخصصة' : 'Adjust duration'}</span>
                      <span className="font-mono text-ember">{customDuration} min</span>
                    </div>
                    <input
                      type="range"
                      min={2}
                      max={30}
                      step={1}
                      value={customDuration}
                      onChange={(e) => setCustomDuration(Number(e.target.value))}
                      className="w-full accent-ember"
                    />
                    <div className="flex justify-end gap-2 pt-1">
                      <Button
                        size="sm"
                        variant="primary"
                        onClick={() => handleSaveModification(act.action_id)}
                      >
                        {tCommon('save')}
                      </Button>
                    </div>
                  </div>
                )}
              </div>

              {/* Action Buttons: Accept / Modify / Decline */}
              <div className="space-y-2 pt-6 mt-4 border-t border-sand/10">
                <Button
                  variant={isSelected ? 'primary' : 'outline'}
                  size="md"
                  onClick={() => handleDecision(act.action_id, 'accept')}
                  className="w-full justify-center gap-2"
                >
                  <Check className="w-4 h-4" />
                  <span>{t('acceptAction')}</span>
                </Button>

                <div className="grid grid-cols-2 gap-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDecision(act.action_id, 'modify')}
                    className="gap-1.5 text-xs text-onDarkMuted hover:text-sand"
                  >
                    <SlidersHorizontal className="w-3.5 h-3.5" />
                    <span>{t('modifyAction')}</span>
                  </Button>

                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDecision(act.action_id, 'decline')}
                    className="gap-1.5 text-xs text-onDarkMuted hover:text-dawnRose"
                  >
                    <X className="w-3.5 h-3.5" />
                    <span>{t('declineAction')}</span>
                  </Button>
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Why This Panel Modal / Sheet */}
      <Dialog open={whyModalOpen} onOpenChange={setWhyModalOpen}>
        <DialogContent className="sm:max-w-xl">
          <DialogHeader>
            <div className="flex items-center gap-2 text-ember mb-1">
              <Sparkles className="w-5 h-5" />
              <DialogTitle>{tWhy('title')}</DialogTitle>
            </div>
            <DialogDescription className="text-onDarkMuted">
              {locale === 'ar'
                ? 'نظام نوايا يتبع معايير شفافة تمامًا ومبنية على علوم تغيير السلوك.'
                : 'Nawayah operates on complete transparency grounded in behavioral science.'}
            </DialogDescription>
          </DialogHeader>

          {/* Human Explanation */}
          <div className="p-4 rounded-xl bg-nightInk border border-sand/15 space-y-2">
            <span className="text-xs uppercase font-mono text-ember font-semibold">
              {tWhy('ruleExplanation')}
            </span>
            <p className="text-sm text-sand leading-relaxed">
              {locale === 'ar' ? recommendation?.rationale_ar : recommendation?.rationale_en}
            </p>
          </div>

          {/* Technical Details Accordion */}
          <div className="border border-sand/10 rounded-xl overflow-hidden bg-deepDusk/50">
            <button
              type="button"
              onClick={() => setTechnicalExpanded(!technicalExpanded)}
              className="w-full flex items-center justify-between p-4 text-xs font-mono text-onDarkMuted hover:text-sand transition-colors min-h-[44px]"
            >
              <span>{tWhy('technicalView')}</span>
              {technicalExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </button>

            {technicalExpanded && (
              <div className="p-4 pt-0 border-t border-sand/5 space-y-3 font-mono text-xs">
                <div>
                  <span className="text-onDarkMuted block">{tWhy('ruleId')}:</span>
                  <span className="text-ember font-semibold">{recommendation?.rule_id}</span>
                </div>

                <div>
                  <span className="text-onDarkMuted block">{tWhy('inputs')}:</span>
                  <div className="p-2 rounded bg-nightInk text-sand/80 mt-1">
                    <code>
                      {`{ user_context: 'desk_hybrid', energy: 'normal', wearable_sleep_hours: 7.2 }`}
                    </code>
                  </div>
                </div>

                <div>
                  <span className="text-onDarkMuted block">{tWhy('thresholds')}:</span>
                  <div className="p-2 rounded bg-nightInk text-sand/80 mt-1">
                    <code>
                      {`{ min_completion_probability: 0.82, max_friction_score: 0.3 }`}
                    </code>
                  </div>
                </div>
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
