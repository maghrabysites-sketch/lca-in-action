// LCA Hubs Mechanic: opens every app in apps.json like a visitor and reports what is wrong.
// Quick check (daily): front page answers, app opens, shows its title, no error box. Wakes a sleeping app.
// Deep check (every few days): also every page and tab, several visitors at once, and phone width.
// It changes nothing in any app. It fails when something is broken, so GitHub reports it.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const config = JSON.parse(fs.readFileSync(path.join(__dirname, 'apps.json'), 'utf8'));
const apps = config.apps.filter(a => !process.env.APP || a.name === process.env.APP);
if (!apps.length) { console.error(`No app named ${process.env.APP} in apps.json`); process.exit(1); }
const mode = process.env.MODE || 'auto';
const today = Math.floor(Date.now() / 86400000);
const deep = mode === 'deep' || (mode === 'auto' && today % config.deepEveryDays === 0);
const MIN = 60000;
const MAX_WAKE_GAP_HOURS = 11; // Streamlit puts an app to sleep after 12 hours without visits

const frameOf = page => page.frameLocator('iframe[title="streamlitApp"]');

async function open(context, app, url = app.url) {
  const page = await context.newPage();
  const start = Date.now();
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 2 * MIN });
  const wake = page.getByRole('button', { name: /get this app back up/i });
  const title = frameOf(page).getByText(app.title).filter({ visible: true }).first();
  await Promise.any([wake.waitFor({ timeout: 2 * MIN }), title.waitFor({ timeout: 2 * MIN })])
    .catch(async () => {
      const seen = await frameOf(page).locator('body').innerText({ timeout: 10000 }).catch(() => 'the app frame did not answer');
      throw new Error(`shows neither its title nor the sleep page after 2 minutes; it shows: ${seen.trim().replace(/\s+/g, ' ').slice(0, 120) || 'an empty page'}`);
    });
  const asleep = await wake.isVisible();
  if (asleep) await wake.click();
  await title.waitFor({ timeout: 4 * MIN }).catch(() => { throw new Error('was asleep and did not wake in 4 minutes'); });
  const seconds = Math.round((Date.now() - start) / 1000);
  await settle(page);
  return { page, asleep, seconds };
}

// Waits until Streamlit has finished running, then fails on an error box.
async function settle(page, where = 'first page') {
  const frame = frameOf(page);
  await page.waitForTimeout(1500);
  await frame.locator('[data-testid="stStatusWidget"]').waitFor({ state: 'hidden', timeout: MIN })
    .catch(() => { throw new Error(`${where}: still running after a minute`); });
  const box = frame.locator('[data-testid="stException"]').first();
  if (await box.count()) throw new Error(`${where}: error box: ${(await box.innerText()).split('\n')[0].slice(0, 150)}`);
}

async function quick(browser, app, notes) {
  if (app.frontPage) {
    const front = await fetch(app.frontPage);
    if (!front.ok) throw new Error(`front page answers ${front.status}`);
  }
  const context = await browser.newContext();
  try {
    const { asleep, seconds } = await open(context, app);
    notes.push(`opened in ${seconds} s`);
    if (asleep) notes.push('WAS ASLEEP, woken');
  } finally { await context.close(); }
}

async function wakeJob(browser, app, notes) {
  if (!app.wakeJob) { notes.push('wake-up job is in a private repository, not read here'); return; }
  const headers = process.env.GITHUB_TOKEN ? { authorization: `Bearer ${process.env.GITHUB_TOKEN}` } : {};
  const job = `https://api.github.com/repos/${app.wakeJob}/actions/workflows/keep-awake.yml`;
  const [about, runs] = await Promise.all([fetch(job, { headers }), fetch(`${job}/runs?per_page=30&status=success`, { headers })]);
  if (!about.ok || !runs.ok) { notes.push(`wake-up job not readable (${about.status}, ${runs.status})`); return; }
  const { state, created_at } = await about.json();
  if (state !== 'active') throw new Error(`wake-up job is switched off (${state})`);
  // Visits of the last days, newest first. A new job counts from the day it was made.
  const times = [Date.now(), ...(await runs.json()).workflow_runs.map(r => Date.parse(r.run_started_at)), Date.parse(created_at)]
    .filter((t, i) => i <= 1 || Date.now() - t < config.deepEveryDays * 86400000);
  const longest = Math.max(...times.slice(1).map((t, i) => (times[i] - t) / 3600000));
  notes.push(`longest gap between wake-ups ${longest.toFixed(1)} h`);
  if (longest > MAX_WAKE_GAP_HOURS) throw new Error(`wake-up job left ${longest.toFixed(1)} h without a visit`);
}

async function everyPage(browser, app, notes) {
  const context = await browser.newContext({ reducedMotion: 'reduce' }); // moving 3D overloads the test machine
  try {
    let seen = 1;
    const { page } = await open(context, app);
    const tabs = frameOf(page).getByRole('tab');
    if (app.tabs) { // a visitor must see exactly this many tabs: none missing, none that should be hidden
      await tabs.nth(app.tabs - 1).waitFor({ timeout: MIN }).catch(() => {});
      if (await tabs.count() !== app.tabs) throw new Error(`shows ${await tabs.count()} tabs, expected ${app.tabs}`);
    }
    for (let i = 0; i < await tabs.count(); i++) {
      if (!await tabs.nth(i).isVisible()) continue;
      const name = (await tabs.nth(i).innerText()).trim().replace(/\s+/g, ' ');
      await tabs.nth(i).click();
      await settle(page, `tab "${name}"`);
      seen++;
    }
    for (const p of app.pages || []) {
      await page.goto(new URL(p, app.url).href, { waitUntil: 'domcontentloaded', timeout: 2 * MIN });
      await frameOf(page).locator('[data-testid="stMainBlockContainer"]').waitFor({ timeout: 2 * MIN })
        .catch(() => { throw new Error(`page "${p}" does not open`); });
      await settle(page, `page "${p}"`);
      if (await frameOf(page).getByText('Page not found').count()) throw new Error(`page "${p}" not found`);
      seen++;
    }
    notes.push(`${seen} pages and tabs without an error`);
  } finally { await context.close(); }
}

async function together(browser, app, notes) {
  const contexts = await Promise.all(Array.from({ length: config.visitorsAtOnce }, () => browser.newContext()));
  try {
    // This step tests the server. Eight 3D drawings on one small machine would only test the machine, so 3D is off here.
    await Promise.all(contexts.map(c => c.addInitScript(() => {
      const original = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, ...rest) {
        return /webgl/i.test(type) ? null : original.call(this, type, ...rest);
      };
    })));
    const results = await Promise.allSettled(contexts.map(c => open(c, app)));
    const bad = results.filter(r => r.status === 'rejected');
    if (bad.length) throw new Error(`${bad.length} of ${results.length} visitors at once failed: ${bad[0].reason.message.split('\n')[0]}`);
    notes.push(`${results.length} visitors at once: all opened`);
  } finally { await Promise.all(contexts.map(c => c.close())); }
}

async function phone(browser, app, notes) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  try {
    const { page } = await open(context, app);
    const extra = await frameOf(page).locator('[data-testid="stMain"]').evaluate(e => e.scrollWidth - e.clientWidth);
    if (extra > 4) throw new Error(`phone: page is ${extra} px wider than the screen`);
    notes.push('fits a phone');
  } finally { await context.close(); }
}

(async () => {
  const browser = await chromium.launch(process.env.CHANNEL ? { channel: process.env.CHANNEL } : {});
  const report = { date: new Date().toISOString(), check: deep ? 'deep' : 'quick', apps: [] };
  for (const app of apps) {
    const row = { name: app.name, notes: [], faults: [] };
    for (const step of deep ? [quick, wakeJob, everyPage, together, phone] : [quick, wakeJob]) {
      const start = Date.now();
      try {
        await step(browser, app, row.notes);
        console.log(`${step.name}: ${Math.round((Date.now() - start) / 1000)} s`);
      } catch (first) {
        console.log(`${step.name}: failed after ${Math.round((Date.now() - start) / 1000)} s: ${first.message.split('\n')[0]}`);
        if (step === wakeJob) { row.faults.push(first.message); continue; }
        // One more try, so a short network problem is not reported as a fault.
        try {
          await step(browser, app, row.notes);
          row.notes.push(`second try needed (${step.name}: ${first.message.split('\n')[0]})`);
        } catch (e) { row.faults.push(`${step.name}: ${e.message.split('\n')[0]}`); }
      }
    }
    report.apps.push(row);
    console.log(`${row.faults.length ? 'FAULT' : 'OK'}  ${row.name}\n   ${[...row.faults, ...row.notes].join('\n   ')}`);
  }
  await browser.close();
  fs.writeFileSync('mechanic-report.json', JSON.stringify(report, null, 2));
  if (process.env.GITHUB_STEP_SUMMARY) {
    fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `## LCA Hubs Mechanic: ${report.check} check\n\n| App | Result | Details |\n|---|---|---|\n`
      + report.apps.map(a => `| ${a.name} | ${a.faults.length ? 'FAULT' : 'OK'} | ${[...a.faults, ...a.notes].join('; ').replace(/\|/g, '/')} |`).join('\n') + '\n');
  }
  process.exit(report.apps.some(a => a.faults.length) ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
