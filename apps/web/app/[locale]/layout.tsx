import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { NextIntlClientProvider } from 'next-intl';
import { getMessages, setRequestLocale } from 'next-intl/server';
import { locales } from '../../i18n';
import '../../styles/globals.css';
import { Header } from '../../components/layout/header';
import { JourneyScrubber } from '../../components/scrubber/journey-scrubber';

export const metadata: Metadata = {
  title: 'نوايا • Nawayah — Intentions as Living Light',
  description: 'Adaptive behavior-change platform honoring your pace. Your intention is a light. It never goes out.',
};

export function generateStaticParams() {
  return locales.map((locale) => ({ locale }));
}

export default async function LocaleLayout({
  children,
  params: { locale },
}: {
  children: React.ReactNode;
  params: { locale: string };
}) {
  if (!locales.includes(locale as any)) {
    notFound();
  }

  // Enable static rendering in next-intl
  setRequestLocale(locale);

  const messages = await getMessages();
  const dir = locale === 'ar' ? 'rtl' : 'ltr';

  return (
    <html lang={locale} dir={dir}>
      <body className="min-h-screen bg-nightInk text-sand flex flex-col font-sans selection:bg-ember selection:text-nightInk pb-28">
        <NextIntlClientProvider locale={locale} messages={messages}>
          <Header />
          <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 py-6 md:py-8">
            {children}
          </main>
          <JourneyScrubber />
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
