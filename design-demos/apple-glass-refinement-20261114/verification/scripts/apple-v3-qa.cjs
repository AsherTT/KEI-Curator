const { chromium } = require('../frontend/node_modules/@playwright/test');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const root = path.resolve(__dirname, '..');
process.env.TEMP = process.env.TMP = path.join(root, '.tmp/task-temp');
process.env.PLAYWRIGHT_BROWSERS_PATH = path.join(root, '.cache/playwright-browsers');
fs.mkdirSync(process.env.TEMP, { recursive: true });
const output = path.join(root, 'design-demos/apple-glass-refinement-20261114');
const previews = path.join(output, 'previews');
const reportPath = path.join(output, 'verification/render-round-1.json');
fs.mkdirSync(previews, { recursive: true });
fs.mkdirSync(path.dirname(reportPath), { recursive: true });
const report = { role: 'GPT 原型开发自检，非 GLM / Deepseek 独立验收', startedAt: new Date().toISOString(), url: 'http://127.0.0.1:8898/', matrix: [], checks: [], errors: [], externalRequests: [], screenshots: [] };
function save() { fs.writeFileSync(reportPath, JSON.stringify(report, null, 2)); }
function check(name, pass, evidence) { report.checks.push({ name, pass: !!pass, evidence }); console.log(JSON.stringify({ name, pass: !!pass, evidence })); save(); }
async function shot(page, name, fullPage = false) { const file = path.join(previews, name + '.png'); await page.screenshot({ path: file, fullPage }); report.screenshots.push(path.relative(root, file).replaceAll('\\', '/')); }
async function step(name, action) { try { await action(); } catch (e) { check(name, false, { exception: e.message }); } }
async function settled(page, ms = 160) { await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(ms); }
function instrument(page) { page.on('pageerror', e => report.errors.push({ url: page.url(), message: e.message })); page.on('request', r => { if (!r.url().startsWith(report.url) && !r.url().startsWith('data:') && !r.url().startsWith('blob:')) report.externalRequests.push(r.url()); }); }
(async () => {
  report.sourceSha256Start = crypto.createHash('sha256').update(fs.readFileSync(path.join(output, 'index.html'))).digest('hex');
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  instrument(page);
  for (const palette of ['blue', 'jade', 'graphite']) for (const viewport of [{ width: 1440, height: 1000 }, { width: 768, height: 1024 }, { width: 390, height: 844 }]) for (const route of ['home', 'portal', 'assets', 'quality']) {
    await page.setViewportSize(viewport);
    await page.goto(report.url + '?palette=' + palette + '#' + route);
    await settled(page, route === 'portal' ? 550 : 100);
    const result = await page.evaluate(() => {
      const w = document.documentElement.clientWidth;
      const overflow = [...document.querySelectorAll('body *')].filter(el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width && r.height && s.position !== 'fixed' && r.right > w + 1 && !el.closest('.table-wrap') && !el.closest('[hidden]'); }).slice(0, 12).map(el => ({ tag: el.tagName, id: el.id, class: el.className?.baseVal ?? el.className, right: Math.round(el.getBoundingClientRect().right) }));
      const el = document.querySelector('#processing-chart'), instance = window.echarts?.getInstanceByDom(el), o = instance?.getOption();
      const normalize = c => { const span = document.createElement('span'); span.style.color = c; document.body.append(span); const result = getComputedStyle(span).color; span.remove(); return result; };
      const expectedColors = [getComputedStyle(document.documentElement).getPropertyValue('--accent-strong').trim(), getComputedStyle(document.documentElement).getPropertyValue('--chart-secondary').trim()];
      const svgStrokes = [...new Set([...el.querySelectorAll('svg path')].map(p => getComputedStyle(p).stroke))];
      return { view: document.body.dataset.view, palette: document.documentElement.dataset.palette, width: w, scrollWidth: document.documentElement.scrollWidth, overflow, chart: document.body.dataset.view === 'portal' ? { svg: !!el.querySelector('svg'), canvasCount: el.querySelectorAll('canvas').length, series: o?.series.map(s => ({ name: s.name, type: s.type, data: s.data })), colors: o?.color, expectedColors, svgStrokes, svgHasBothPaletteStrokes: expectedColors.every(c => svgStrokes.includes(normalize(c))) } : null };
    });
    result.pass = result.view === route && result.palette === palette && result.scrollWidth <= result.width + 1 && (!result.chart || result.chart.svg && result.chart.canvasCount === 0 && result.chart.series.length === 2 && JSON.stringify(result.chart.series.map(s => s.data)) === JSON.stringify([[6,9,8,14,11,16,12],[4,6,5,10,8,12,9]]) && result.chart.series.every(s => s.type === 'line') && result.chart.svgHasBothPaletteStrokes && JSON.stringify(result.chart.colors) === JSON.stringify(result.chart.expectedColors));
    report.matrix.push({ palette, viewport, route, ...result });
    console.log(JSON.stringify({ matrix: report.matrix.length, palette, viewport, route, pass: result.pass, overflow: result.scrollWidth - result.width }));
    if (viewport.width === 1440 && ['home', 'portal'].includes(route)) await shot(page, `qa-${palette}-desktop-${route}`);
    if (palette === 'blue' && viewport.width === 1440 && ['home', 'portal'].includes(route)) await shot(page, `qa-blue-desktop-${route}-full`, true);
    if (palette === 'blue' && viewport.width === 390 && ['home', 'portal'].includes(route)) await shot(page, `qa-blue-mobile-${route}`);
    save();
  }
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(report.url + '?palette=blue#home'); await settled(page);
  await step('navigation', async () => {
    await page.locator('.top-actions [data-route="portal"]').click(); await page.waitForFunction(() => document.body.dataset.view === 'portal');
    await page.locator('.sidebar [data-route="assets"]').click(); await page.waitForFunction(() => document.body.dataset.view === 'assets');
    await page.locator('.sidebar [data-route="quality"]').click(); await page.waitForFunction(() => document.body.dataset.view === 'quality');
    await page.locator('.sidebar [data-route="home"]').click(); await page.waitForFunction(() => document.body.dataset.view === 'home');
    check('navigation', true, '首页→工作台→资产库→质量→首页');
  });
  await page.goto(report.url + '#assets'); await settled(page);
  await step('asset search, empty, filter', async () => {
    const rows = page.locator('[data-assets-table="library"] tr');
    await page.locator('#asset-search').fill('no-such-asset-qa');
    check('asset search empty', await rows.count() === 0 && await page.locator('#assets-empty').isVisible(), { rows: await rows.count(), empty: await page.locator('#assets-empty').isVisible() });
    await page.locator('#asset-search').fill('经营'); check('asset search matching', await rows.count() === 1, { rows: await rows.count() });
    await page.locator('#asset-search').fill(''); await page.locator('#type-filter').selectOption('image');
    check('asset type filter', await rows.count() === 2, { rows: await rows.count(), text: await rows.allTextContents() });
    await page.locator('#type-filter').selectOption('all');
    const trigger = page.locator('[data-assets-table="library"] [data-detail="pdf"]');
    await trigger.click(); const open = await page.locator('#detail-dialog').isVisible(); await page.keyboard.press('Escape');
    const focus = await trigger.evaluate(el => el === document.activeElement);
    check('detail Escape restores focus', open && !(await page.locator('#detail-dialog').isVisible()) && focus, { open, focus });
  });
  await page.goto(report.url + '#quality'); await settled(page);
  await step('quality hard failure and review', async () => {
    await page.locator('[data-quality="coco"]').click();
    check('COCO hard failure disables review', await page.locator('[data-review="coco"]').isDisabled(), await page.locator('#quality-evidence').innerText());
    await page.locator('[data-quality="pdf"]').click(); await page.locator('[data-review="pdf"]').click(); await page.locator('#save-review').click();
    const required = await page.locator('#review-range').evaluate(el => ({ required: el.required, valid: el.validity.valid, missing: el.validity.valueMissing }));
    check('review required fields reject empty', required.required && required.missing && await page.locator('#review-dialog').isVisible(), required);
    await page.locator('#review-range').fill('   '); await page.locator('#review-note').fill('   '); await page.locator('#review-form input[type="checkbox"]').check(); await page.locator('#save-review').click();
    const blank = await page.locator('#review-range').evaluate(el => ({ valid: el.validity.valid, message: el.validationMessage }));
    check('review rejects whitespace', !blank.valid && await page.locator('#review-dialog').isVisible(), blank);
    await page.locator('#review-range').fill('第1–2页正文与表格'); await page.locator('#review-note').fill('已对照原件检查表头与范围，记录于本次演示。'); await page.locator('#save-review').click();
    check('review saves valid evidence', !(await page.locator('#review-dialog').isVisible()) && await page.locator('[data-review="pdf"]').isDisabled(), { evidence: await page.locator('#quality-evidence').innerText(), toast: await page.locator('#toast').innerText() });
  });
  await step('Portal layout and controls', async () => {
    await page.setViewportSize({ width: 1440, height: 1000 }); await page.goto(report.url + '?palette=blue#portal'); await settled(page, 450);
    const layout = await page.evaluate(() => {
      const table = document.querySelector('[data-assets-table="overview"]').closest('table');
      const rect = el => { const r = el.getBoundingClientRect(); return { top: r.top, bottom: r.bottom, height: r.height }; };
      return { globalTopbarVisible: !!document.querySelector('.topbar').getClientRects().length, workspaceHeaderCount: [...document.querySelectorAll('.workspace-header')].filter(el => el.getClientRects().length).length, tableHead: rect(table.querySelector('thead')), fullRows: [...table.querySelectorAll('tbody tr')].map(rect).filter(r => r.top >= 0 && r.bottom <= innerHeight).length, stats: [...document.querySelectorAll('.stat-card')].map(el => ({ ...rect(el), minHeight: getComputedStyle(el).minHeight })) };
    });
    check('Portal single toolbar and first-screen table density', !layout.globalTopbarVisible && layout.workspaceHeaderCount === 1 && layout.tableHead.top <= 660 && layout.fullRows >= 4 && layout.stats.length === 4 && layout.stats.every(s => parseFloat(s.minHeight) <= 120), { oldTableHeadTop: 958, ...layout });
    await page.locator('#workspace-settings').click();
    const palettes = await page.locator('#info-dialog [data-palette]').count();
    await page.locator('#info-dialog [data-palette="jade"]').click();
    check('Portal settings palette and effects', palettes === 3 && await page.locator('#info-dialog [data-effect]').count() === 2 && await page.evaluate(() => document.documentElement.dataset.palette === 'jade'), { palettes, effects: await page.locator('#info-dialog [data-effect]').count() });
    await page.locator('#info-dialog [data-palette="blue"]').click(); await page.keyboard.press('Escape');
    await page.locator('#workspace-search-action').click(); await page.waitForFunction(() => document.activeElement?.id === 'asset-search');
    check('workspace search opens assets and focuses search', await page.evaluate(() => document.body.dataset.view === 'assets' && document.activeElement.id === 'asset-search'), await page.evaluate(() => ({ view: document.body.dataset.view, active: document.activeElement.id })));
  });
  await step('mobile drawer focus and Escape', async () => {
    const threshold = [];
    for (const width of [760, 761]) { await page.setViewportSize({ width, height: 1024 }); await page.goto(report.url + '#portal'); await settled(page); threshold.push(await page.evaluate(() => ({ width: innerWidth, visible: !!document.querySelector('.sidebar').getClientRects().length }))); }
    check('sidebar drawer threshold is <=760', threshold[0].visible === false && threshold[1].visible === true, threshold);
    await page.setViewportSize({ width: 390, height: 844 }); await page.goto(report.url + '#portal'); await settled(page);
    const trigger = page.locator('#sidebar-toggle'); await trigger.click(); await settled(page);
    const open = await page.evaluate(() => ({ visible: !!document.querySelector('.sidebar').getClientRects().length, expanded: document.querySelector('#sidebar-toggle').getAttribute('aria-expanded'), modal: document.querySelector('.sidebar').getAttribute('aria-modal'), focusInside: document.querySelector('.sidebar').contains(document.activeElement) }));
    const buttons = page.locator('.sidebar button'); await buttons.last().focus(); await page.keyboard.press('Tab');
    const wraps = await buttons.first().evaluate(el => el === document.activeElement); await page.keyboard.press('Shift+Tab');
    const wrapsBack = await buttons.last().evaluate(el => el === document.activeElement); await page.keyboard.press('Escape');
    const closed = await page.evaluate(() => ({ hidden: !document.querySelector('.sidebar').getClientRects().length, focus: document.activeElement.id, expanded: document.querySelector('#sidebar-toggle').getAttribute('aria-expanded') }));
    check('mobile drawer focus trap and Escape return', open.visible && open.expanded === 'true' && open.modal === 'true' && open.focusInside && wraps && wrapsBack && closed.hidden && closed.focus === 'sidebar-toggle' && closed.expanded === 'false', { open, wraps, wrapsBack, closed });
  });
  await step('appearance <=1100', async () => {
    await page.setViewportSize({ width: 768, height: 1024 }); await page.goto(report.url + '#home'); await settled(page);
    await page.locator('#appearance-toggle').click(); await page.locator('#info-dialog [data-effect="motion"]').click(); await page.locator('#info-dialog [data-effect="transparency"]').click();
    const state = await page.evaluate(() => ({ noMotion: document.body.classList.contains('no-motion'), noTransparency: document.body.classList.contains('no-transparency'), controls: [...document.querySelectorAll('#info-dialog [data-effect]')].map(e => ({ effect: e.dataset.effect, pressed: e.getAttribute('aria-pressed') })), homeNatural: document.querySelector('#view-home').classList.contains('ph-natural') }));
    await page.keyboard.press('Escape'); check('appearance mobile motion and transparency', state.noMotion && state.noTransparency && state.homeNatural && state.controls.every(x => x.pressed === 'true'), state);
  });
  await page.setViewportSize({ width: 1440, height: 1000 }); await page.goto(report.url + '?palette=blue#home'); await settled(page, 250);
  await step('home real scroll forward and backward', async () => {
    const geometry = await page.evaluate(() => { const seq = document.querySelector('#ph-sequence'), stage = document.querySelector('#ph-sticky-stage'); return { start: scrollY + seq.getBoundingClientRect().top - 92, travel: seq.offsetHeight - stage.offsetHeight, seqHeight: seq.offsetHeight, stageHeight: stage.offsetHeight }; });
    const evidence = [];
    for (const [index, expected] of [0, 1, 2, 1, 0].entries()) {
      await page.evaluate(y => scrollTo({ top: y, behavior: 'instant' }), geometry.start + geometry.travel * (expected / 3 + .15)); await settled(page, 700);
      const state = await page.evaluate(() => ({ scrollY, step: document.querySelector('#ph-sequence').dataset.homeStep, stageTop: document.querySelector('#ph-sticky-stage').getBoundingClientRect().top, visibleScenes: [...document.querySelectorAll('[data-home-scene]')].filter(s => !s.hidden).map(s => s.dataset.homeScene) }));
      evidence.push({ expected, ...state });
      if (index < 3) await shot(page, 'qa-home-scroll-stage-' + expected);
    }
    check('home scroll forward 0→1→2 and backward 2→1→0', geometry.travel > 0 && evidence.every(s => s.step === String(s.expected) && s.visibleScenes.length === 1 && s.visibleScenes[0] === String(s.expected)), { geometry, states: evidence });
  });
  await step('reduced motion natural scenes', async () => {
    await page.emulateMedia({ reducedMotion: 'reduce' }); await settled(page, 200);
    const state = await page.evaluate(() => { const home = document.querySelector('#view-home'), stage = document.querySelector('#ph-sticky-stage'); return { natural: home.classList.contains('ph-natural'), reduced: home.classList.contains('ph-reduced'), stagePosition: getComputedStyle(stage).position, scenes: [...document.querySelectorAll('[data-home-scene]')].map(s => ({ scene: s.dataset.homeScene, hidden: s.hidden, display: getComputedStyle(s).display, position: getComputedStyle(s).position, top: s.getBoundingClientRect().top, height: s.getBoundingClientRect().height })) }; });
    check('prefers-reduced-motion renders all three scenes in natural flow', state.natural && state.reduced && state.stagePosition !== 'sticky' && state.scenes.length === 3 && state.scenes.every(s => !s.hidden && s.display !== 'none' && s.height > 0 && s.position !== 'absolute') && state.scenes.every((s,i,a) => !i || s.top >= a[i-1].top + a[i-1].height - 1), state);
    await shot(page, 'qa-home-reduced-full', true);
  });
  check('matrix 36 combinations', report.matrix.length === 36 && report.matrix.every(r => r.pass), { total: report.matrix.length, failures: report.matrix.filter(r => !r.pass) });
  check('no JS errors', report.errors.length === 0, report.errors);
  check('no external requests', report.externalRequests.length === 0, [...new Set(report.externalRequests)]);
  report.sourceSha256End = crypto.createHash('sha256').update(fs.readFileSync(path.join(output, 'index.html'))).digest('hex');
  report.finishedAt = new Date().toISOString(); report.pass = report.checks.every(c => c.pass); save();
  await browser.close(); console.log(JSON.stringify({ reportPath, pass: report.pass }));
})().catch(e => { report.fatal = e.stack; report.finishedAt = new Date().toISOString(); save(); console.error(e); process.exitCode = 1; });


