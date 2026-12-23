import { chromium } from 'playwright';
import path from 'path';

const SCREENSHOT_DIR = 'C:/Users/qmatt/.gemini/antigravity/brain/c8638380-32b3-46e9-8bd5-50896acb3a26/screenshots';
const BASE_URL = 'http://localhost:3000';

const VIEWPORTS = [
  { name: 'mobile-390', width: 390, height: 844 },
  { name: 'desktop-1440', width: 1440, height: 900 },
];

const PAGES = [
  { path: '', name: 'landing' },
  { path: '/onboarding', name: 'onboarding' },
  { path: '/consent', name: 'consent' },
  { path: '/home', name: 'home' },
  { path: '/actions', name: 'actions' },
  { path: '/coach', name: 'coach' },
  { path: '/recovery', name: 'recovery' },
  { path: '/dashboard', name: 'dashboard' },
];

const LOCALES = ['ar', 'en'];

async function run() {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  console.log('Browser launched. Starting visual verification...');

  const results = [];

  for (const locale of LOCALES) {
    for (const vp of VIEWPORTS) {
      const context = await browser.newContext({
        viewport: { width: vp.width, height: vp.height },
        locale: locale === 'ar' ? 'ar-AE' : 'en-US',
      });
      const page = await context.newPage();

      for (const p of PAGES) {
        const url = `${BASE_URL}/${locale}${p.path}`;
        const fileName = `${p.name || 'landing'}-${locale}-${vp.name}.png`;
        const filePath = path.join(SCREENSHOT_DIR, fileName);

        try {
          await page.goto(url, { waitUntil: 'networkidle', timeout: 15000 });
          // Wait for any animations to settle
          await page.waitForTimeout(500);

          await page.screenshot({ path: filePath, fullPage: false });
          console.log(`[OK] ${fileName} captured from ${url}`);
          results.push({ name: p.name || 'landing', locale, viewport: vp.name, file: fileName, status: 'success' });
        } catch (err) {
          console.error(`[FAIL] ${fileName}:`, err.message);
          results.push({ name: p.name || 'landing', locale, viewport: vp.name, file: fileName, status: 'failed', error: err.message });
        }
      }
      await context.close();
    }
  }

  await browser.close();
  console.log(`Visual verification finished. ${results.filter(r => r.status === 'success').length}/${results.length} screenshots saved.`);
}

run().catch(console.error);
