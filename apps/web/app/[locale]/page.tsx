'use client';

import * as React from 'react';
import Link from 'next/link';
import { useLocale, useTranslations } from 'next-intl';
import { ArrowRight, ArrowLeft, Sparkles, Compass, Shield, Heart } from 'lucide-react';
import { Ember } from '../../components/ember';
import { Button } from '../../components/ui/button';
import { Card } from '../../components/ui/card';

export default function LandingPage() {
  const locale = useLocale();
  const t = useTranslations('landing');
  const tApp = useTranslations('app');
  const tCommon = useTranslations('common');

  const ArrowIcon = locale === 'ar' ? ArrowLeft : ArrowRight;

  return (
    <div className="py-8 sm:py-16 space-y-20 md:space-y-32">
      {/* Hero Section */}
      <section className="relative flex flex-col items-center text-center space-y-8 max-w-4xl mx-auto">
        {/* Living Light Centerpiece */}
        <div className="relative py-4 flex items-center justify-center">
          <Ember
            state="maintenance"
            size="lg"
            showHalo={true}
            interactive={true}
          />
        </div>

        {/* Cinematic Headline & Subline */}
        <div className="space-y-4 max-w-3xl">
          <h1 className="font-display font-bold text-4xl sm:text-6xl md:text-7xl text-sand tracking-tight leading-tight">
            {t('heroHeadline')}
          </h1>
          <p className="font-display italic text-2xl sm:text-4xl text-ember font-light">
            {t('heroSubline')}
          </p>
          <p className="text-base sm:text-lg text-onDarkMuted max-w-xl mx-auto pt-2 leading-relaxed">
            {tApp('taglineExpanded')}
          </p>
        </div>

        {/* CTA Buttons */}
        <div className="flex flex-col sm:flex-row items-center gap-4 pt-4">
          <Link href={`/${locale}/onboarding`}>
            <Button
              variant="primary"
              size="lg"
              className="gap-3 shadow-glow-md text-base sm:text-lg"
            >
              <span>{t('getStarted')}</span>
              <ArrowIcon className="w-5 h-5" />
            </Button>
          </Link>

          <Link href={`/${locale}/home`}>
            <Button
              variant="ghost"
              size="lg"
              className="text-sand/80 hover:text-sand text-sm sm:text-base"
            >
              <span>{t('skipIntro')}</span>
            </Button>
          </Link>
        </div>
      </section>

      {/* Narrative 3 Beats: Start small, Bend don't break, Come back stronger */}
      <section className="max-w-5xl mx-auto space-y-8">
        <div className="text-center space-y-2">
          <span className="text-xs uppercase font-mono tracking-widest text-ember">
            {locale === 'ar' ? 'فلسفة نوايا' : 'The Nawayah Principle'}
          </span>
          <h2 className="text-2xl sm:text-4xl font-bold font-display text-sand">
            {locale === 'ar' ? 'ثلاث قواعد تحمي جذوتك' : 'Three Laws of Sustainable Change'}
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-4">
          {/* Beat 1 */}
          <Card className="p-8 border-sand/15 bg-deepDusk/80 relative overflow-hidden group hover:border-ember/40 transition-all">
            <div className="w-12 h-12 rounded-2xl bg-ember/15 border border-ember/30 text-ember flex items-center justify-center mb-6 shadow-glow-sm">
              <Sparkles className="w-6 h-6" />
            </div>
            <span className="text-xs font-mono text-ember block mb-1">01</span>
            <h3 className="text-2xl font-bold font-display text-sand mb-3">
              {t('beat1')}
            </h3>
            <p className="text-sm text-onDarkMuted leading-relaxed">
              {t('beat1Detail')}
            </p>
          </Card>

          {/* Beat 2 */}
          <Card className="p-8 border-sand/15 bg-deepDusk/80 relative overflow-hidden group hover:border-seaGlass/40 transition-all">
            <div className="w-12 h-12 rounded-2xl bg-seaGlass/15 border border-seaGlass/30 text-seaGlass flex items-center justify-center mb-6 shadow-glow-seaglass">
              <Compass className="w-6 h-6" />
            </div>
            <span className="text-xs font-mono text-seaGlass block mb-1">02</span>
            <h3 className="text-2xl font-bold font-display text-sand mb-3">
              {t('beat2')}
            </h3>
            <p className="text-sm text-onDarkMuted leading-relaxed">
              {t('beat2Detail')}
            </p>
          </Card>

          {/* Beat 3 */}
          <Card className="p-8 border-sand/15 bg-deepDusk/80 relative overflow-hidden group hover:border-dawnRose/40 transition-all">
            <div className="w-12 h-12 rounded-2xl bg-dawnRose/15 border border-dawnRose/30 text-dawnRose flex items-center justify-center mb-6 shadow-glow-rose">
              <Heart className="w-6 h-6" />
            </div>
            <span className="text-xs font-mono text-dawnRose block mb-1">03</span>
            <h3 className="text-2xl font-bold font-display text-sand mb-3">
              {t('beat3')}
            </h3>
            <p className="text-sm text-onDarkMuted leading-relaxed">
              {t('beat3Detail')}
            </p>
          </Card>
        </div>
      </section>

      {/* Sovereign Privacy & Dignity Guarantee Banner */}
      <section className="max-w-4xl mx-auto">
        <div className="p-8 rounded-2xl bg-deepDusk/50 border border-sand/10 flex flex-col sm:flex-row items-center gap-6 text-center sm:text-start">
          <div className="p-4 rounded-2xl bg-nightInk border border-sand/15 text-sand flex-shrink-0">
            <Shield className="w-8 h-8 text-seaGlass" />
          </div>
          <div className="space-y-1 flex-1">
            <h3 className="text-lg font-bold font-display text-sand">
              {locale === 'ar' ? 'سيادة البيانات وكرامة الإنسان' : 'Sovereign Privacy & Human Dignity'}
            </h3>
            <p className="text-xs text-onDarkMuted leading-relaxed">
              {locale === 'ar'
                ? 'بياناتك ملكك وحدك. لا تشارك أبدًا مع صاحب العمل أو التأمين. لا عقوبات، ولا ألوان حمراء محبطة عند التعثر.'
                : 'Your data is yours alone. Never shared with employers or insurers. Zero punitive red alerts upon pauses.'}
            </p>
          </div>
          <Link href={`/${locale}/consent`}>
            <Button variant="outline" size="sm" className="whitespace-nowrap text-xs">
              {locale === 'ar' ? 'مركز الموافقات' : 'Consent Vault'}
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
