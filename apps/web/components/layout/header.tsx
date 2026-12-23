'use client';

import * as React from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useTranslations, useLocale } from 'next-intl';
import { Sparkles, Globe, Eye, Flame, Compass, MessageSquare, Shield, Activity, RefreshCw, Lock } from 'lucide-react';
import { useReducedMotion } from '../../lib/useReducedMotion';
import { cn } from '../../lib/utils';

export function Header() {
  const t = useTranslations('common');
  const tApp = useTranslations('app');
  const locale = useLocale();
  const pathname = usePathname();
  const router = useRouter();
  const { reducedMotion, toggle: toggleReducedMotion } = useReducedMotion();
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);

  const switchLocale = (newLocale: string) => {
    // Replace current locale prefix with new locale
    const segments = pathname.split('/');
    segments[1] = newLocale;
    const newPath = segments.join('/') || `/${newLocale}`;
    router.push(newPath);
  };

  const navItems = [
    { href: `/${locale}/home`, labelAr: 'اليوم', labelEn: 'Today', icon: Flame },
    { href: `/${locale}/actions`, labelAr: 'الخطة', labelEn: 'Plan', icon: Compass },
    { href: `/${locale}/coach`, labelAr: 'الموجه', labelEn: 'Coach', icon: MessageSquare },
    { href: `/${locale}/recovery`, labelAr: 'العودة', labelEn: 'Recovery', icon: RefreshCw },
    { href: `/${locale}/dashboard`, labelAr: 'الرحلة', labelEn: 'Dashboard', icon: Activity },
    { href: `/${locale}/consent`, labelAr: 'الموافقات', labelEn: 'Consent', icon: Lock },
    { href: `/${locale}/audit`, labelAr: 'سجل الخصوصية', labelEn: 'Audit', icon: Shield },
  ];

  return (
    <header className="sticky top-0 z-40 w-full border-b border-sand/10 bg-nightInk/85 backdrop-blur-md">
      <div className="max-w-7xl mx-auto flex items-center justify-between h-16 ps-4 pe-4 sm:ps-6 sm:pe-6">
        {/* Brand / Logo */}
        <div className="flex items-center gap-4">
          <Link
            href={`/${locale}`}
            className="flex items-center gap-3 group focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ember rounded-md p-1 min-h-[44px]"
          >
            <div className="relative w-8 h-8 rounded-full bg-deepDusk border border-ember/40 flex items-center justify-center shadow-glow-sm group-hover:shadow-glow-md transition-all">
              <div className="w-3.5 h-3.5 rounded-full bg-gradient-to-tr from-ember to-dawnRose animate-pulse" />
            </div>
            <div className="flex flex-col">
              <span className="font-display font-bold text-xl tracking-tight text-sand group-hover:text-ember transition-colors">
                {locale === 'ar' ? 'نوايا' : 'Nawayah'}
              </span>
              <span className="text-[10px] text-onDarkMuted -mt-1 hidden sm:inline-block">
                {locale === 'ar' ? 'نيّتك نور' : 'Intentions as Light'}
              </span>
            </div>
          </Link>
        </div>

        {/* Desktop Navigation Links */}
        <nav className="hidden md:flex items-center gap-1 lg:gap-2">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  'flex items-center gap-2 ps-3 pe-3 py-2 rounded-md text-sm font-medium transition-all min-h-[44px]',
                  isActive
                    ? 'bg-sand/10 text-ember font-semibold'
                    : 'text-onDarkMuted hover:text-sand hover:bg-deepDusk/60'
                )}
              >
                <Icon className="w-4 h-4" />
                <span>{locale === 'ar' ? item.labelAr : item.labelEn}</span>
              </Link>
            );
          })}
        </nav>

        {/* Controls & Actions */}
        <div className="flex items-center gap-2">
          {/* Reduced Motion Toggle */}
          <button
            onClick={toggleReducedMotion}
            aria-label={t('reduceMotion')}
            title={t('reduceMotion')}
            className={cn(
              'p-2 rounded-md border min-h-[44px] min-w-[44px] flex items-center justify-center transition-all',
              reducedMotion
                ? 'border-ember text-ember bg-ember/10'
                : 'border-sand/15 text-onDarkMuted hover:text-sand hover:border-sand/30'
            )}
          >
            <Eye className="w-4 h-4" />
            <span className="sr-only">{t('reduceMotion')}</span>
          </button>

          {/* Language Toggle */}
          <button
            onClick={() => switchLocale(locale === 'ar' ? 'en' : 'ar')}
            aria-label={t('language')}
            title={t('language')}
            className="flex items-center gap-1.5 ps-3 pe-3 py-2 rounded-md border border-sand/15 text-sand hover:border-ember hover:text-ember bg-deepDusk/60 min-h-[44px] text-xs font-medium transition-all"
          >
            <Globe className="w-3.5 h-3.5 text-ember" />
            <span>{locale === 'ar' ? 'EN' : 'العربية'}</span>
          </button>

          {/* Onboarding Quick Jump Link */}
          <Link
            href={`/${locale}/onboarding`}
            className="hidden sm:inline-flex items-center gap-1.5 ps-3 pe-3 py-2 rounded-md border border-sand/20 text-xs text-sand/80 hover:text-sand hover:border-sand/40 min-h-[44px]"
          >
            <span>{locale === 'ar' ? 'البدء' : 'Onboard'}</span>
          </Link>

          {/* Mobile Menu Hamburger */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-2 rounded-md border border-sand/15 text-sand min-h-[44px] min-w-[44px] flex items-center justify-center"
            aria-label="Toggle navigation menu"
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              {mobileMenuOpen ? (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              )}
            </svg>
          </button>
        </div>
      </div>

      {/* Mobile Drawer Menu */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-sand/10 bg-deepDusk/95 p-4 space-y-2">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setMobileMenuOpen(false)}
                className={cn(
                  'flex items-center gap-3 ps-4 pe-4 py-3 rounded-lg text-base font-medium min-h-[44px]',
                  isActive
                    ? 'bg-ember/15 text-ember font-semibold'
                    : 'text-sand/80 hover:bg-sand/5 hover:text-sand'
                )}
              >
                <Icon className="w-5 h-5" />
                <span>{locale === 'ar' ? item.labelAr : item.labelEn}</span>
              </Link>
            );
          })}
          <div className="pt-2 border-t border-sand/10">
            <Link
              href={`/${locale}/onboarding`}
              onClick={() => setMobileMenuOpen(false)}
              className="flex items-center gap-3 ps-4 pe-4 py-3 rounded-lg text-sm text-onDarkMuted hover:text-sand min-h-[44px]"
            >
              <span>{locale === 'ar' ? 'إعادة الإعداد (Onboarding)' : 'Restart Onboarding'}</span>
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
