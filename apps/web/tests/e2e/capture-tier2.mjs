import { chromium } from 'playwright';
import path from 'path';

const SCREENSHOT_DIR = 'C:/Users/qmatt/.gemini/antigravity/brain/c8638380-32b3-46e9-8bd5-50896acb3a26/screenshots';

async function capture() {
  const browser = await chromium.launch({
    channel: 'chrome',
    headless: true,
  });

  const targets = [
    { url: 'http://localhost:3000/ar/audit', name: 'audit-ar-desktop-1440.png', width: 1440, height: 900 },
    { url: 'http://localhost:3000/ar/audit', name: 'audit-ar-mobile-390.png', width: 390, height: 844 },
    { url: 'http://localhost:3000/en/audit', name: 'audit-en-desktop-1440.png', width: 1440, height: 900 },
    { url: 'http://localhost:3000/en/audit', name: 'audit-en-mobile-390.png', width: 390, height: 844 },
    { url: 'http://localhost:3000/ar/dashboard', name: 'dashboard-tier2-ar-desktop-1440.png', width: 1440, height: 1100 },
    { url: 'http://localhost:3000/en/dashboard', name: 'dashboard-tier2-en-desktop-1440.png', width: 1440, height: 1100 },
  ];

  for (const t of targets) {
    const page = await browser.newPage({
      viewport: { width: t.width, height: t.height },
    });
    await page.goto(t.url, { waitUntil: 'networkidle' });
    const fullPath = path.join(SCREENSHOT_DIR, t.name);
    await page.screenshot({ path: fullPath, fullPage: true });
    console.log(`Captured: ${t.name}`);
    await page.close();
  }

  await browser.close();
  console.log('Tier 2 screenshots captured successfully!');
}

capture();

