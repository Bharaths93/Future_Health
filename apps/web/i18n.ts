import { getRequestConfig } from 'next-intl/server';
import arMessages from '../../packages/shared/i18n/ar.json';
import enMessages from '../../packages/shared/i18n/en.json';

export const locales = ['ar', 'en'] as const;
export type Locale = (typeof locales)[number];

const messagesMap: Record<Locale, Record<string, any>> = {
  ar: arMessages,
  en: enMessages,
};

export default getRequestConfig(async ({ requestLocale }) => {
  let locale = await requestLocale;

  if (!locale || !locales.includes(locale as Locale)) {
    locale = 'ar';
  }

  return {
    locale,
    messages: messagesMap[locale as Locale],
  };
});
