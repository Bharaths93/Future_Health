'use client';

import * as React from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { Send, ShieldCheck, AlertOctagon, PhoneCall, Sparkles, User, Bot, Info } from 'lucide-react';
import { Card } from '../../../components/ui/card';
import { Button } from '../../../components/ui/button';
import { Skeleton } from '../../../components/ui/skeleton';
import { api } from '../../../lib/api';
import { CoachMessage, Action } from '../../../../../packages/shared/api-contract/types';
import { cn } from '../../../lib/utils';

export default function CoachPage() {
  const locale = useLocale();
  const t = useTranslations('coach');
  const tCommon = useTranslations('common');

  const [isLoading, setIsLoading] = React.useState(true);
  const [messages, setMessages] = React.useState<CoachMessage[]>([]);
  const [inputText, setInputText] = React.useState('');
  const [isTyping, setIsTyping] = React.useState(false);
  const [escalated, setEscalated] = React.useState(false);
  const [guardrailModalOpen, setGuardrailModalOpen] = React.useState(false);
  const messagesEndRef = React.useRef<HTMLDivElement>(null);

  React.useEffect(() => {
    api.getCoachMessages().then((data) => {
      setMessages(data);
      setIsLoading(false);
    });
  }, []);

  React.useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const handleSendMessage = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!inputText.trim() || isTyping) return;

    const query = inputText.trim();
    setInputText('');

    // Check emergency directly or via api
    const isEmerg = /طوارئ|انتحار|ألم شديد|emergency|suicide|severe pain|help me die/i.test(query);
    if (isEmerg) {
      setEscalated(true);
    }

    // Add user message optimistically
    const userMsg: CoachMessage = {
      id: `usr_${Date.now()}`,
      user_id: 'usr_aisha',
      role: 'user',
      content: query,
      language: locale as any,
      metadata: {},
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsTyping(true);

    try {
      const response = await api.sendCoachMessage(query, locale as any);
      setTimeout(() => {
        setIsTyping(false);
        setMessages((prev) => [...prev, response]);
        if (response.metadata.is_escalation) {
          setEscalated(true);
        }
      }, 700);
    } catch {
      setIsTyping(false);
    }
  };

  if (isLoading) {
    return (
      <div className="max-w-3xl mx-auto py-6 space-y-4">
        <Skeleton className="h-8 w-44" />
        <Skeleton className="h-16 rounded-xl" />
        <div className="h-[450px] border border-sand/10 rounded-xl p-4 space-y-4">
          <Skeleton className="h-16 w-3/4 rounded-xl" />
          <Skeleton className="h-14 w-1/2 ms-auto rounded-xl" />
          <Skeleton className="h-20 w-4/5 rounded-xl" />
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto py-4 space-y-4">
      {/* Top Header with Guardrails Badge */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-sand/10">
        <div>
          <h1 className="text-2xl font-bold font-display text-sand">
            {t('title')}
          </h1>
          <p className="text-xs text-onDarkMuted">
            {locale === 'ar' ? 'رفيقك الهادئ لبناء عادات مرنة' : 'Your calm companion for elastic habits'}
          </p>
        </div>

        {/* Guardrail Safety Pill */}
        <button
          onClick={() => setGuardrailModalOpen(!guardrailModalOpen)}
          className={cn(
            'inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border text-xs font-medium transition-all min-h-[36px]',
            escalated
              ? 'bg-urgentCare/20 border-urgentCare text-urgentCare font-bold'
              : 'bg-deepDusk border-seaGlass/40 text-seaGlass hover:border-seaGlass'
          )}
          aria-label={t('guardrailsActive')}
        >
          {escalated ? (
            <AlertOctagon className="w-3.5 h-3.5 text-urgentCare" />
          ) : (
            <ShieldCheck className="w-3.5 h-3.5 text-seaGlass" />
          )}
          <span>{escalated ? t('escalationTitle') : t('guardrailsActive')}</span>
          <Info className="w-3 h-3 ms-1 opacity-70" />
        </button>
      </div>

      {/* Guardrails Explainer Drawer / Banner */}
      {guardrailModalOpen && (
        <Card className="p-4 border-seaGlass/30 bg-deepDusk/90 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-seaGlass font-mono">
              {t('guardrailsActive')}
            </span>
            <button
              onClick={() => setGuardrailModalOpen(false)}
              className="text-xs text-onDarkMuted hover:text-sand"
            >
              {tCommon('close')}
            </button>
          </div>
          <p className="text-xs text-sand/80 leading-relaxed">
            {t('guardrailsExplain')}
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 pt-1 border-t border-sand/10 text-[11px] text-onDarkMuted font-mono">
            <span>• {t('noDiagnosis')}</span>
            <span>• {t('noPrescription')}</span>
            <span>• {t('noMedicalAdvice')}</span>
          </div>
        </Card>
      )}

      {/* Escalation Emergency Card if triggered */}
      {escalated && (
        <div className="p-5 rounded-xl bg-urgentCare/20 border-2 border-urgentCare text-sand space-y-3 shadow-glow-sm">
          <div className="flex items-center gap-3">
            <AlertOctagon className="w-6 h-6 text-urgentCare flex-shrink-0" />
            <div>
              <h2 className="font-bold text-base text-sand">{t('escalationTitle')}</h2>
              <p className="text-xs text-sand/80 mt-0.5">{t('escalationMessage')}</p>
            </div>
          </div>
          <div className="pt-2 flex items-center gap-3">
            <a
              href={`tel:${t('emergencyNumber')}`}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-urgentCare text-nightInk font-bold text-sm min-h-[44px] hover:bg-urgentCare/90 transition-colors"
            >
              <PhoneCall className="w-4 h-4" />
              <span>
                {t('emergencyCall')} ({t('emergencyNumber')})
              </span>
            </a>
          </div>
        </div>
      )}

      {/* Chat Messages Container */}
      <Card className="h-[460px] sm:h-[500px] flex flex-col justify-between border-sand/15 bg-deepDusk/80 overflow-hidden">
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
          {messages.map((msg) => {
            const isUser = msg.role === 'user';
            return (
              <div
                key={msg.id}
                className={cn('flex items-start gap-3', isUser ? 'flex-row-reverse' : 'flex-row')}
              >
                {/* Avatar */}
                <div
                  className={cn(
                    'w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 border',
                    isUser
                      ? 'bg-mutedDusk border-sand/20 text-sand'
                      : 'bg-ember/20 border-ember/40 text-ember shadow-glow-sm'
                  )}
                >
                  {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                </div>

                {/* Message Bubble */}
                <div
                  className={cn(
                    'max-w-[82%] sm:max-w-[75%] rounded-2xl p-4 text-sm leading-relaxed border',
                    isUser
                      ? 'bg-sand/10 border-sand/15 text-sand rounded-te-none'
                      : 'bg-nightInk/90 border-ember/20 text-sand rounded-ts-none'
                  )}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>

                  {/* Micro timestamp */}
                  <span className="block text-[10px] text-onDarkMuted mt-1.5 font-mono text-end">
                    {new Date(msg.created_at).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </span>
                </div>
              </div>
            );
          })}

          {/* Typing Indicator */}
          {isTyping && (
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-full bg-ember/20 border border-ember/40 text-ember flex items-center justify-center shadow-glow-sm">
                <Bot className="w-4 h-4" />
              </div>
              <div className="p-3 rounded-2xl rounded-ts-none bg-nightInk border border-ember/20 text-xs text-onDarkMuted flex items-center gap-1.5">
                <span className="inline-block w-1.5 h-1.5 rounded-full bg-ember animate-bounce" />
                <span className="inline-block w-1.5 h-1.5 rounded-full bg-ember animate-bounce [animation-delay:0.2s]" />
                <span className="inline-block w-1.5 h-1.5 rounded-full bg-ember animate-bounce [animation-delay:0.4s]" />
                <span className="ms-1 font-mono">{t('typing')}</span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Bar Form */}
        <form
          onSubmit={handleSendMessage}
          className="p-3 sm:p-4 border-t border-sand/10 bg-nightInk/90 flex items-center gap-2"
        >
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder={t('placeholder')}
            aria-label={t('placeholder')}
            className="flex-1 ps-4 pe-4 py-2.5 rounded-xl bg-deepDusk border border-sand/15 text-sand placeholder:text-onDarkMuted text-sm focus:outline-none focus:border-ember focus:ring-1 focus:ring-ember min-h-[44px]"
          />

          <Button
            type="submit"
            variant="primary"
            size="icon"
            disabled={!inputText.trim() || isTyping}
            aria-label={t('send')}
            className="flex-shrink-0"
          >
            <Send className="w-4 h-4 rtl:rotate-180" />
          </Button>
        </form>
      </Card>
    </div>
  );
}
