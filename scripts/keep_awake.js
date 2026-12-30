// Opens the live app like a visitor, so Streamlit does not put it to sleep after hours without visits.
// Wakes it if it is asleep. Fails if the app does not show its title, so a broken app is noticed.
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage();
  await page.goto('https://lca-in-action.streamlit.app/', { waitUntil: 'domcontentloaded', timeout: 120000 });
  const wake = page.getByRole('button', { name: /get this app back up/i });
  const title = page.frameLocator('iframe[title="streamlitApp"]').getByRole('heading', { name: 'LCA in Action' }).first();
  await wake.or(title).first().waitFor({ timeout: 120000 }).catch(() => {});
  if (await wake.isVisible()) {
    console.log('The app was asleep. Waking it.');
    await wake.click();
  }
  await title.waitFor({ timeout: 240000 });
  console.log('The app is awake and shows its title.');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
