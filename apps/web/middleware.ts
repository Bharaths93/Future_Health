import createMiddleware from 'next-intl/middleware';
import { locales } from './i18n';

export default createMiddleware({
  locales: [...locales],
  defaultLocale: 'ar',
  localePrefix: 'always',
});

export const config = {
  // Match only internationalized pathnames, skipping internal Next.js assets
  matcher: ['/', '/(ar|en)/:path*', '/((?!api|_next|_vercel|.*\\..*).*)'],
};
