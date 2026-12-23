'use client';

import * as React from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { Shield, Lock, EyeOff, CheckCircle2, AlertTriangle, FileText, Info } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../../../components/ui/card';
import { Switch } from '../../../components/ui/switch';
import { Button } from '../../../components/ui/button';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from '../../../components/ui/dialog';
import { Skeleton } from '../../../components/ui/skeleton';
import { api } from '../../../lib/api';
import { Consent, DataSource } from '../../../../../packages/shared/api-contract/types';

export default function ConsentPage() {
  const locale = useLocale();
  const t = useTranslations('consent');
  const tCommon = useTranslations('common');

  const [consents, setConsents] = React.useState<Consent[]>([]);
  const [isLoading, setIsLoading] = React.useState(true);
  const [pendingWithdraw, setPendingWithdraw] = React.useState<DataSource | null>(null);
  const [dialogOpen, setDialogOpen] = React.useState(false);

  React.useEffect(() => {
    api.getConsents().then((data) => {
      setConsents(data);
      setIsLoading(false);
    });
  }, []);

  const handleToggle = (source: DataSource, currentGranted: boolean) => {
    if (currentGranted) {
      // Prompt confirmation before withdrawal
      setPendingWithdraw(source);
      setDialogOpen(true);
    } else {
      // Directly grant
      api.updateConsent(source, true).then((updated) => {
        setConsents(updated);
      });
    }
  };

  const confirmWithdraw = () => {
    if (pendingWithdraw) {
      api.updateConsent(pendingWithdraw, false).then((updated) => {
        setConsents(updated);
        setDialogOpen(false);
        setPendingWithdraw(null);
      });
    }
  };

  const sourceDetails: Record<
    DataSource,
    { title: string; purpose: string; icon: React.ElementType }
  > = {
    self_report: {
      title: t('selfReport'),
      purpose: t('selfReportPurpose'),
      icon: FileText,
    },
    wearable: {
      title: t('wearable'),
      purpose: t('wearablePurpose'),
      icon: Shield,
    },
    calendar: {
      title: t('calendar'),
      purpose: t('calendarPurpose'),
      icon: Info,
    },
    health_age: {
      title: t('healthAge'),
      purpose: t('healthAgePurpose'),
      icon: Lock,
    },
  };

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto space-y-6 py-6">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-6 w-96" />
        <div className="space-y-4 pt-4">
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-32 rounded-xl" />
          <Skeleton className="h-32 rounded-xl" />
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto py-6 space-y-8">
      {/* Vault Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-6 border-b border-sand/10">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="p-2 rounded-lg bg-seaGlass/15 text-seaGlass border border-seaGlass/30">
              <Lock className="w-5 h-5" />
            </span>
            <h1 className="text-3xl font-bold font-display text-sand">
              {t('title')}
            </h1>
          </div>
          <p className="text-onDarkMuted text-sm">
            {t('subtitle')}
          </p>
        </div>

        {/* Security Sovereign Badges */}
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-deepDusk border border-sand/15 text-xs text-sand">
            <CheckCircle2 className="w-3.5 h-3.5 text-seaGlass" />
            <span>{t('whoCanSee')}</span>
          </div>
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-deepDusk border border-sand/15 text-xs text-onDarkMuted">
            <EyeOff className="w-3.5 h-3.5 text-dawnRose" />
            <span>{t('neverEmployer')}</span>
          </div>
        </div>
      </div>

      {/* Consent Cards Vault */}
      <div className="grid grid-cols-1 gap-4">
        {consents.map((consent) => {
          const detail = sourceDetails[consent.data_source];
          const Icon = detail ? detail.icon : Lock;
          const isGranted = consent.granted;

          return (
            <Card
              key={consent.id}
              className={`p-6 transition-all border ${
                isGranted ? 'border-sand/20 bg-deepDusk/90' : 'border-sand/10 bg-deepDusk/40 opacity-70'
              }`}
            >
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                <div className="flex items-start gap-4">
                  <div
                    className={`p-3 rounded-xl border mt-0.5 ${
                      isGranted
                        ? 'bg-seaGlass/10 border-seaGlass/30 text-seaGlass'
                        : 'bg-mutedDusk border-sand/10 text-onDarkMuted'
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                  </div>

                  <div className="space-y-1.5">
                    <div className="flex items-center gap-2.5">
                      <h2 className="text-lg font-semibold text-sand">
                        {detail ? detail.title : consent.data_source}
                      </h2>
                      <span
                        className={`px-2 py-0.5 rounded-full text-[11px] font-medium border ${
                          isGranted
                            ? 'bg-seaGlass/15 border-seaGlass/30 text-seaGlass'
                            : 'bg-mutedDusk border-sand/15 text-onDarkMuted'
                        }`}
                      >
                        {isGranted ? t('connected') : t('disconnected')}
                      </span>
                    </div>

                    <p className="text-sm text-onDarkMuted max-w-xl">
                      {detail ? detail.purpose : consent.purpose}
                    </p>

                    <div className="flex flex-wrap items-center gap-4 text-xs text-onDarkMuted pt-2 font-mono">
                      <span>
                        {t('version')}: {consent.version}
                      </span>
                      {consent.granted_at && (
                        <span>
                          {t('grantedAt')}: {new Date(consent.granted_at).toLocaleDateString(locale)}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex sm:flex-col items-center sm:items-end justify-between sm:justify-start gap-2 pt-2 sm:pt-0">
                  <Switch
                    checked={isGranted}
                    onCheckedChange={() => handleToggle(consent.data_source, isGranted)}
                    aria-label={`Toggle ${consent.data_source}`}
                  />
                  {isGranted && (
                    <button
                      type="button"
                      onClick={() => handleToggle(consent.data_source, true)}
                      className="text-xs text-onDarkMuted hover:text-dawnRose underline underline-offset-4 min-h-[32px] inline-flex items-center"
                    >
                      {t('withdraw')}
                    </button>
                  )}
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Confirmation Dialog for Withdrawal */}
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <div className="flex items-center gap-2 text-dawnRose mb-1">
              <AlertTriangle className="w-5 h-5" />
              <DialogTitle>{t('withdraw')}</DialogTitle>
            </div>
            <DialogDescription className="text-sand/80">
              {t('withdrawConfirm')}
            </DialogDescription>
          </DialogHeader>

          <div className="p-3.5 rounded-lg bg-nightInk border border-sand/10 text-xs text-onDarkMuted leading-relaxed">
            {t('withdrawNote')}
          </div>

          <DialogFooter className="gap-2 sm:gap-0">
            <Button
              variant="outline"
              onClick={() => setDialogOpen(false)}
            >
              {tCommon('cancel')}
            </Button>
            <Button
              variant="danger"
              onClick={confirmWithdraw}
            >
              {t('withdraw')}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
