'use client';

import * as React from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { Shield, Lock, FileText, CheckCircle2, AlertOctagon, User, Server, Cpu, Filter } from 'lucide-react';
import { Card } from '../../../components/ui/card';
import { Skeleton } from '../../../components/ui/skeleton';
import { api } from '../../../lib/api';
import { cn } from '../../../lib/utils';

export default function AuditPage() {
  const locale = useLocale();
  const t = useTranslations('audit');
  const tCommon = useTranslations('common');

  const [logs, setLogs] = React.useState<any[]>([]);
  const [isLoading, setIsLoading] = React.useState(true);
  const [filterType, setFilterType] = React.useState<'ALL' | 'CONSENT' | 'ACCESS' | 'BLOCKED'>('ALL');

  React.useEffect(() => {
    api.getAuditLogs().then((data) => {
      setLogs(data);
      setIsLoading(false);
    });
  }, []);

  const filteredLogs = logs.filter((log) => {
    if (filterType === 'CONSENT') return log.action.includes('CONSENT');
    if (filterType === 'ACCESS') return log.action.includes('READ') || log.action.includes('ADAPT') || log.action.includes('STATE');
    if (filterType === 'BLOCKED') return log.action.includes('BLOCKED');
    return true;
  });

  const getActorIcon = (actor: string) => {
    if (actor.startsWith('usr_')) return <User className="w-4 h-4 text-seaGlass" />;
    if (actor.includes('engine')) return <Cpu className="w-4 h-4 text-ember" />;
    if (actor.includes('guard')) return <AlertOctagon className="w-4 h-4 text-dawnRose" />;
    return <Server className="w-4 h-4 text-sand" />;
  };

  const getActionBadge = (action: string) => {
    if (action.includes('BLOCKED')) {
      return (
        <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-dawnRose/20 border border-dawnRose/30 text-dawnRose">
          {locale === 'ar' ? 'محظور أمنيًا' : 'Access Denied'}
        </span>
      );
    }
    if (action.includes('CONSENT')) {
      return (
        <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-seaGlass/15 border border-seaGlass/30 text-seaGlass">
          {locale === 'ar' ? 'تحديث موافقة' : 'Consent Recorded'}
        </span>
      );
    }
    return (
      <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-sand/10 border border-sand/15 text-sand/80">
        {locale === 'ar' ? 'إجراء نظام' : 'System Event'}
      </span>
    );
  };

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto py-8 space-y-6">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-6 w-96" />
        <div className="space-y-4 pt-4">
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
          <Skeleton className="h-24 rounded-xl" />
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto py-6 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-6 border-b border-sand/10">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="p-2 rounded-lg bg-seaGlass/15 text-seaGlass border border-seaGlass/30">
              <Shield className="w-5 h-5" />
            </span>
            <h1 className="text-3xl font-bold font-display text-sand">
              {t('title')}
            </h1>
            <span className="px-2.5 py-0.5 rounded-full bg-sand/10 border border-sand/15 text-[11px] font-mono text-sand/70 uppercase">
              {tCommon('mockLabel')}
            </span>
          </div>
          <p className="text-onDarkMuted text-sm">
            {locale === 'ar'
              ? 'سجل غير قابل للتعديل يوثق جميع عمليات الوصول إلى بياناتك وحالات الموافقة السيادية'
              : 'Immutable audit trail of all data access, system adaptations, and sovereign consent decisions'}
          </p>
        </div>

        {/* Security Sovereign Banner */}
        <div className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-deepDusk border border-seaGlass/30 text-xs text-sand">
          <CheckCircle2 className="w-4 h-4 text-seaGlass shrink-0" />
          <span>{locale === 'ar' ? 'صفر محاولات وصول غير مصرح بها' : 'Zero unauthorized external access'}</span>
        </div>
      </div>

      {/* Filter Chips */}
      <div className="flex items-center gap-2 overflow-x-auto pb-2">
        <span className="text-xs text-onDarkMuted flex items-center gap-1 me-2">
          <Filter className="w-3.5 h-3.5" />
          {locale === 'ar' ? 'تصفية:' : 'Filter:'}
        </span>
        {(['ALL', 'CONSENT', 'ACCESS', 'BLOCKED'] as const).map((type) => (
          <button
            key={type}
            onClick={() => setFilterType(type)}
            className={cn(
              'px-3 py-1.5 rounded-lg text-xs font-medium transition-all min-h-[32px] border',
              filterType === type
                ? 'bg-ember text-nightInk border-ember font-bold'
                : 'bg-deepDusk border-sand/15 text-onDarkMuted hover:text-sand'
            )}
          >
            {type === 'ALL' && (locale === 'ar' ? 'الكل' : 'All Events')}
            {type === 'CONSENT' && (locale === 'ar' ? 'الموافقات' : 'Consents')}
            {type === 'ACCESS' && (locale === 'ar' ? 'قراءة البيانات' : 'Data Access')}
            {type === 'BLOCKED' && (locale === 'ar' ? 'المحاولات المحظورة' : 'Blocked Probes')}
          </button>
        ))}
      </div>

      {/* Audit Log Timeline Entries */}
      <div className="space-y-3">
        {filteredLogs.map((log) => (
          <Card
            key={log.id}
            className={cn(
              'p-4 sm:p-5 border transition-all',
              log.action.includes('BLOCKED')
                ? 'border-dawnRose/30 bg-dawnRose/5'
                : 'border-sand/15 bg-deepDusk/80 hover:bg-deepDusk'
            )}
          >
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
              <div className="flex items-start gap-3">
                <div className="p-2 rounded-lg bg-nightInk border border-sand/10 mt-0.5 shrink-0">
                  {getActorIcon(log.actor)}
                </div>

                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-semibold text-sm text-sand">
                      {log.action}
                    </span>
                    {getActionBadge(log.action)}
                  </div>

                  <p className="text-xs text-onDarkMuted font-mono">
                    <span className="text-sand/60">{locale === 'ar' ? 'المورد:' : 'Resource:'}</span>{' '}
                    {log.resource}
                  </p>

                  {log.details && (
                    <div className="pt-1.5 text-xs text-sand/80">
                      {Object.entries(log.details).map(([k, v]) => (
                        <div key={k} className="text-[11px] text-onDarkMuted">
                          <span className="text-sand/70">{k}:</span> {String(v)}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* Timestamp & Actor */}
              <div className="flex sm:flex-col items-end justify-between sm:justify-start gap-1 text-[11px] text-onDarkMuted font-mono pt-2 sm:pt-0 border-t sm:border-t-0 border-sand/10">
                <span>{new Date(log.created_at).toLocaleString(locale)}</span>
                <span className="text-sand/60">actor: {log.actor}</span>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

