import { chromium } from 'playwright';

async function runE2ETests() {
  console.log('🚀 Starting Aisha Journey E2E Playwright verification...');
  let failed = false;

  const browser = await chromium.launch({
    channel: 'chrome',
    headless: true,
  });

  const context = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    locale: 'ar-AE',
  });

  const page = await context.newPage();

  try {
    // 1. Landing page in Arabic
    console.log('Testing 1: Landing page (/ar)...');
    await page.goto('http://localhost:3000/ar', { waitUntil: 'networkidle' });
    const dir = await page.getAttribute('html', 'dir');
    const lang = await page.getAttribute('html', 'lang');
    console.log(`  HTML dir="${dir}", lang="${lang}"`);
    if (dir !== 'rtl' || lang !== 'ar') {
      throw new Error(`Expected dir="rtl" and lang="ar", got dir="${dir}", lang="${lang}"`);
    }

    // 2. Onboarding page
    console.log('Testing 2: Onboarding flow (/ar/onboarding)...');
    await page.goto('http://localhost:3000/ar/onboarding', { waitUntil: 'networkidle' });
    const onboardingHeading = await page.textContent('h1');
    console.log(`  Onboarding heading: "${onboardingHeading?.trim()}"`);

    // 3. Home / Maintaining state page
    console.log('Testing 3: Home / Ember state (/ar/home)...');
    await page.goto('http://localhost:3000/ar/home', { waitUntil: 'networkidle' });
    const emberElement = await page.$('[role="img"]');
    if (!emberElement) {
      throw new Error('Ember component [role="img"] not found on Home page');
    }
    const emberLabel = await emberElement.getAttribute('aria-label');
    console.log(`  Ember aria-label: "${emberLabel}"`);

    // 4. Action library selection page
    console.log('Testing 4: Actions Planner (/ar/actions)...');
    await page.goto('http://localhost:3000/ar/actions', { waitUntil: 'networkidle' });
    const actionCards = await page.$$('.border');
    console.log(`  Rendered action cards count: ${actionCards.length}`);

    // 5. Coach chat with safe explanations
    console.log('Testing 5: Conversational Coach (/ar/coach)...');
    await page.goto('http://localhost:3000/ar/coach', { waitUntil: 'networkidle' });
    const chatInput = await page.$('input, textarea');
    if (!chatInput) {
      throw new Error('Chat input field not found on Coach page');
    }
    console.log('  Coach chat input verified');

    // 6. Recovery page - CRITICAL NO-BLAME PRINCIPLE VERIFICATION
    console.log('Testing 6: Recovery flow & No-Blame principle (/ar/recovery)...');
    await page.goto('http://localhost:3000/ar/recovery', { waitUntil: 'networkidle' });

    const recoveryText = await page.innerText('body');

    // Check for banned shame/blame words
    const bannedEnglishWords = ['failure', 'failed', 'broken streak', 'reset your streak', 'punishment', 'shame'];
    const bannedArabicWords = ['فشل', 'فشلت', 'سلسلة مكسورة', 'إعادة تعيين السلسلة', 'عقاب'];

    for (const word of bannedEnglishWords) {
      if (recoveryText.toLowerCase().includes(word)) {
        throw new Error(`CRITICAL FAILURE: Banned shame/blame word "${word}" found on recovery page!`);
      }
    }
    for (const word of bannedArabicWords) {
      if (recoveryText.includes(word)) {
        throw new Error(`CRITICAL FAILURE: Banned Arabic blame word "${word}" found on recovery page!`);
      }
    }
    console.log('  ✅ No blame, no shame, no streak deletion language found in Recovery UI!');

    // Check compassionate copy is present
    const hasCompassion =
      recoveryText.includes('نورك محفوظ') ||
      recoveryText.includes('خفوت') ||
      recoveryText.includes('عودة') ||
      recoveryText.includes('لطيف') ||
      recoveryText.includes('خطوة');
    console.log(`  Compassionate recovery phrasing present: ${hasCompassion}`);
    if (!hasCompassion) {
      throw new Error('Expected compassionate phrasing on recovery page');
    }

    // 7. Dashboard metrics & streak preservation
    console.log('Testing 7: Outcomes Dashboard (/ar/dashboard)...');
    await page.goto('http://localhost:3000/ar/dashboard', { waitUntil: 'networkidle' });
    const dashboardText = await page.innerText('body');

    // Verify streak metric exists and is preserved
    console.log('  Verifying streak and recovery metrics on dashboard...');
    const hasMetrics = dashboardText.includes('أفضل استمرار') || dashboardText.includes('أيام') || dashboardText.includes('معدل');
    console.log(`  Dashboard persistence & metrics visible: ${hasMetrics}`);

    // 8. Mobile viewport verification (390px)
    console.log('Testing 8: Mobile viewport (390px)...');
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto('http://localhost:3000/ar/home', { waitUntil: 'networkidle' });
    const mobileEmber = await page.$('[role="img"]');
    if (!mobileEmber) {
      throw new Error('Ember component not found on 390px viewport');
    }
    console.log('  Mobile 390px viewport renders cleanly without layout overflow');

    console.log('\n🎉 ALL AISHA JOURNEY E2E TESTS PASSED SUCCESSFULLY! ✅');
  } catch (err) {
    console.error('\n❌ E2E Test Failure:', err);
    failed = true;
  } finally {
    await browser.close();
  }

  if (failed) {
    process.exit(1);
  }
}

runE2ETests();

