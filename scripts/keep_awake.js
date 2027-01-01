// Opens the live app like a visitor, so Streamlit does not put it to sleep after hours without visits.
// Wakes it if it is asleep. Fails if the app does not show its title, so a broken app is noticed.
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage();
  const url = process.env.APP_URL || 'https://lca-in-action.streamlit.app/';
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 });
  const wake = page.getByRole('button', { name: /get this app back up/i });
  const title = page.frameLocator('iframe[title="streamlitApp"]').getByRole('heading', { name: 'LCA in Action' }).first();
  // Whichever comes first: the sleep page with its button, or the course.
  await Promise.any([wake.waitFor({ timeout: 120000 }), title.waitFor({ timeout: 120000 })]);
  if (await wake.isVisible()) {
    console.log('The app was asleep. Waking it.');
    await wake.click();
  }
  await title.waitFor({ timeout: 240000 });
  console.log('The app is awake and shows its title.');
  // The lessons are locked files: open one page to see that the key still works.
  await page.goto(new URL('boundary', url).href, { waitUntil: 'domcontentloaded', timeout: 120000 });
  const draw = page.frameLocator('iframe[title="streamlitApp"]').frameLocator('iframe').getByRole('heading', { name: 'Draw the LCA system boundary' });
  await draw.waitFor({ timeout: 120000 });
  console.log('The page Draw a boundary opens.');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
