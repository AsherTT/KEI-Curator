/*
 * Codex same-model prototype self-check; not independent business acceptance.
 * Only the static design demo at 127.0.0.1:8896. No business API, DB, download,
 * dependency installation, user profile, or real semantic approval.
 */
'use strict';
const path = require('node:path');
const fs = require('node:fs/promises');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const vm = require('node:vm');
const ROOT = 'E:/Codex存储/KEICurator';
process.env.TEMP = path.join(ROOT, '.tmp/task-temp');
process.env.TMP = process.env.TEMP;
process.env.PYTHONDONTWRITEBYTECODE = '1';
process.env.PLAYWRIGHT_BROWSERS_PATH = path.join(ROOT, '.cache/playwright-browsers');
const { chromium } = require(path.join(ROOT, 'frontend/node_modules/@playwright/test'));
const target = 'http://127.0.0.1:8896/dir-c.html';
const resultPath = path.join(ROOT, 'design-demos/unified-experience-20261114/verification/c-interactions.json');
const report = {
  role: 'GPT/Codex same-model prototype self-check, not independent acceptance',
  target, started_at: new Date().toISOString(), status: 'running',
  assumptions: ['All counts and records are fixed synthetic examples.', 'Automated decisions use known example truth; they do not constitute real human semantic review.'],
  checks: [], pageerrors: [], console_errors: [], external_requests: [], api_requests: [],
};
let browser, page;
async function step(name, action) {
  const started = Date.now();
  try {
    const detail = await action();
    report.checks.push({ name, status: 'passed', elapsed_ms: Date.now() - started, detail });
  } catch (error) {
    report.checks.push({ name, status: 'failed', elapsed_ms: Date.now() - started, error: String(error) });
    throw error;
  }
}
async function nav(view) {
  await page.locator(`[data-nav="${view}"]`).click();
  await page.waitForFunction(value => document.body.dataset.view === value, view);
  assert.equal(new URL(page.url()).hash, `#${view}`);
  assert.equal(await page.locator(`[data-nav="${view}"]`).getAttribute('aria-current'), 'page');
}
async function dimensions() {
  return page.evaluate(() => ({ width: innerWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth }));
}
async function fillReview(scope, note) {
  await page.getByLabel('核对人', { exact: true }).fill('Codex 原型自检（已知示例真值）');
  await page.getByLabel('核对位置与范围', { exact: true }).fill(scope);
  await page.getByLabel('核对说明', { exact: true }).fill(note);
}
(async () => {
  await fs.mkdir(process.env.TEMP, { recursive: true });
  await fs.mkdir(path.dirname(resultPath), { recursive: true });
  try {
    await step('static syntax, fixed PDF range, full product name and preserved vendor', async () => {
      const source = await fs.readFile(path.join(ROOT, 'design-demos/unified-experience-20261114/dir-c.html'), 'utf8');
      const scripts = [...source.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)];
      scripts.forEach((match, index) => new vm.Script(match[1], { filename: `dir-c-inline-${index}.js` }));
      assert.equal(scripts.length, 2);
      const vendorHash = crypto.createHash('sha256').update(scripts[0][1]).digest('hex');
      assert.equal(vendorHash, '5ce58832205606209672aa5bb374d6599ef2fa610b1f82271865260dd35fe5ea');
      assert.equal(/第\s*3[–—-]4\s*页|第\s*3\s*页|第\s*4\s*页/.test(scripts.at(-1)[1]), false);
      assert.equal(/\bfetch\s*\(|XMLHttpRequest|localStorage|sessionStorage/.test(scripts.at(-1)[1]), false);
      return { scripts: scripts.length, vendor_sha256: vendorHash, business_api_or_persistence: false };
    });
    browser = await chromium.launch({
      headless: true,
      executablePath: path.join(ROOT, '.cache/playwright-browsers/chromium_headless_shell-1254/chrome-headless-shell-win64/chrome-headless-shell.exe'),
    });
    report.browser = browser.version();
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, reducedMotion: 'reduce', acceptDownloads: false });
    await context.route('**/*', async route => {
      const request = route.request(), url = new URL(request.url());
      if (url.protocol !== 'http:' || url.hostname !== '127.0.0.1' || url.port !== '8896') {
        report.external_requests.push({ url: request.url(), method: request.method() });
        return route.abort();
      }
      if (['fetch', 'xhr'].includes(request.resourceType()) || /\/api(?:\/|$)/.test(url.pathname) || request.method() !== 'GET') {
        report.api_requests.push({ path: url.pathname, method: request.method(), type: request.resourceType() });
        return route.abort();
      }
      return route.continue();
    });
    page = await context.newPage();
    page.setDefaultTimeout(6500);
    page.on('pageerror', error => report.pageerrors.push(String(error)));
    page.on('console', message => { if (message.type() === 'error') report.console_errors.push(message.text()); });
    await page.goto(`${target}#home`, { waitUntil: 'domcontentloaded', timeout: 12000 });
    await step('four views use real hash navigation and full product name', async () => {
      assert.equal((await page.locator('.brand-name').innerText()).trim(), 'KEI-Curator');
      const views = [];
      for (const view of ['portal', 'assets', 'quality', 'home']) {
        await nav(view);
        assert.equal(await page.locator(`#view-${view}`).isVisible(), true);
        views.push({ view, hash: new URL(page.url()).hash });
      }
      return views;
    });
    await step('768 home fits without body horizontal overflow masking', async () => {
      await page.setViewportSize({ width: 768, height: 1024 });
      await page.evaluate(() => { document.body.style.overflowX = 'visible'; });
      const result = await dimensions();
      assert.equal(result.document, 768);
      const previews = await page.locator('.slice,.orbit-ring').evaluateAll(nodes => nodes.map(node => {
        const r = node.getBoundingClientRect();
        return { class: node.className, left: r.left, right: r.right };
      }));
      for (const preview of previews) {
        assert.ok(preview.left >= 0, `${preview.class} exceeds left edge`);
        assert.ok(preview.right <= 768, `${preview.class} exceeds right edge`);
      }
      await page.evaluate(() => { document.body.style.overflowX = ''; });
      await page.setViewportSize({ width: 1440, height: 1000 });
      return { ...result, body_overflow_override: 'visible', previews };
    });
    await step('asset search hit, empty state, recovery and type filter', async () => {
      await nav('assets');
      assert.equal(await page.locator('.catalog-row').count(), 6);
      await page.getByLabel('搜索资产', { exact: true }).fill('经营指标');
      assert.equal(await page.locator('.catalog-row').count(), 1);
      assert.match(await page.locator('#catalog-list').innerText(), /经营指标.xlsx/);
      await page.getByLabel('搜索资产', { exact: true }).fill('没有这份资料');
      assert.equal(await page.locator('.catalog-row').count(), 0);
      assert.match(await page.locator('#catalog-list').innerText(), /没有匹配的示例资料/);
      await page.getByLabel('搜索资产', { exact: true }).fill('');
      assert.equal(await page.locator('.catalog-row').count(), 6);
      await page.getByLabel('资产类型', { exact: true }).selectOption('image');
      assert.equal(await page.locator('.catalog-row').count(), 2);
      await page.getByLabel('资产类型', { exact: true }).selectOption('all');
      assert.equal(await page.locator('.catalog-row').count(), 6);
      return { hit: 1, empty: 0, restored: 6, image_filter: 2 };
    });
    await step('asset dialog Escape returns focus to its actual trigger', async () => {
      const trigger = page.locator('#catalog-list [data-detail="pdf"]');
      await trigger.click();
      assert.equal(await page.locator('#asset-detail').isVisible(), true);
      assert.match(await page.locator('#asset-detail-body').innerText(), /第 1–2 页/);
      await page.keyboard.press('Escape');
      assert.equal(await page.locator('#asset-detail').isVisible(), false);
      assert.equal(await trigger.evaluate(node => node === document.activeElement), true);
      return { exit: 'Escape', focus_returned: true };
    });
    await step('PDF required/blank validation and explicit known-truth example save', async () => {
      await nav('quality');
      await page.locator('[data-review="pdf"]').click();
      assert.match(await page.locator('#review-scope-info').innerText(), /第1页正文、第2页表格/);
      await page.locator('#approve-button').click();
      assert.equal(await page.locator('#review-dialog').isVisible(), true);
      const missing = await page.locator('#review-form [required]').evaluateAll(nodes => nodes.map(node => ({ name: node.name, value_missing: node.validity.valueMissing })));
      assert.ok(missing.every(field => field.value_missing));
      await fillReview('   ', '   ');
      await page.getByLabel('已核对来源与许可依据', { exact: true }).check();
      await page.getByLabel('已核对当前产物与具体范围', { exact: true }).check();
      await page.locator('#approve-button').click();
      assert.match(await page.locator('#review-error').innerText(), /请填写核对人、具体范围和说明/);
      await fillReview('第1页正文、第2页表格，阅读顺序与表头', '自动化仅对已知原创合成示例检查交互；不是实际用户的语义验收。');
      await page.locator('#approve-button').click();
      assert.equal(await page.locator('#review-dialog').isVisible(), false);
      assert.match(await page.locator('#toast').innerText(), /示例通过已记录/);
      assert.match(await page.locator('#quality-list').innerText(), /本页示例决定：通过 · 第1页正文、第2页表格/);
      return { required_fields: missing, whitespace_rejected: true, saved_in_current_page_only: true, independent_acceptance: false };
    });
    await step('COCO missing image cannot approve and can record rejection', async () => {
      await page.locator('[data-quality-filter="failed"]').click();
      await page.locator('[data-review="coco"]').click();
      assert.equal(await page.locator('#approve-button').isDisabled(), true);
      assert.match(await page.locator('#review-scope-info').innerText(), /硬失败不可人工覆盖/);
      await fillReview('train / image_id=2 / images/image_002.jpg 缺失', '已知合成示例缺少必需图片，应修正输入并重新加工；仅演示驳回。');
      await page.locator('#reject-button').click();
      assert.equal(await page.locator('#review-dialog').isVisible(), false);
      assert.match(await page.locator('#quality-list').innerText(), /质量硬失败/);
      assert.match(await page.locator('#quality-list').innerText(), /本页示例决定：驳回/);
      assert.equal(await page.getByRole('button', { name: 'COCO硬失败不可人工通过', exact: true }).isDisabled(), true);
      return { approve_disabled: true, rejection_recorded: true, automatic_failure_preserved: true };
    });
    await step('published record is read-only and offers no same-attempt approval', async () => {
      await page.locator('[data-quality-filter="published"]').click();
      await page.locator('[data-review="md"]').click();
      assert.equal(await page.locator('#record-dialog').isVisible(), true);
      assert.equal(await page.locator('#review-dialog').isVisible(), false);
      assert.match(await page.locator('#record-dialog-body').innerText(), /仅可查看，不能追加批准/);
      assert.equal(await page.locator('#record-dialog input,#record-dialog textarea,#record-dialog button[type="submit"]').count(), 0);
      await page.keyboard.press('Escape');
      return { record: '政策摘要.md / v1', readonly: true, extra_approval_controls: 0 };
    });
    await step('real workspace selection, internal evidence and published read-only entry', async () => {
      await nav('portal');
      await page.locator('[data-select="pdf"]').click();
      assert.equal(await page.locator('#workspace-title').innerText(), '行业观察2026Q3.pdf');
      assert.match(await page.locator('#workspace-content').innerText(), /第 1–2 页/);
      await page.locator('#toggle-evidence').click();
      assert.equal(await page.locator('#evidence-raw').isVisible(), true);
      assert.match(await page.locator('#evidence-raw').innerText(), /第 1–2 页/);
      await page.locator('#toggle-evidence').click();
      assert.equal(await page.locator('#evidence-raw').isVisible(), false);
      await page.locator('[data-select="md"]').click();
      assert.equal(await page.locator('#workspace-review').innerText(), '查看既有核对记录');
      await page.locator('#workspace-review').click();
      assert.equal(await page.locator('#record-dialog').isVisible(), true);
      await page.keyboard.press('Escape');
      return { selection: true, evidence: 'plain text', published_entry: 'read-only' };
    });
    await step('motion and transparency switches respect reduced-motion context', async () => {
      assert.equal(await page.evaluate(() => matchMedia('(prefers-reduced-motion: reduce)').matches), true);
      assert.equal(await page.locator('[data-motion]').getAttribute('aria-pressed'), 'true');
      const reducedAnimation = await page.locator('.slice-table').evaluate(node => getComputedStyle(node).animationName);
      assert.equal(reducedAnimation, 'none');
      await page.locator('[data-motion]').click();
      assert.equal(await page.locator('[data-motion]').getAttribute('aria-pressed'), 'false');
      await page.locator('[data-motion]').click();
      assert.equal(await page.locator('[data-motion]').getAttribute('aria-pressed'), 'true');
      await page.locator('[data-transparency]').click();
      assert.equal(await page.locator('[data-transparency]').getAttribute('aria-pressed'), 'true');
      assert.equal(await page.locator('.dock').evaluate(node => getComputedStyle(node).backdropFilter), 'none');
      await page.locator('[data-transparency]').click();
      assert.equal(await page.locator('[data-transparency]').getAttribute('aria-pressed'), 'false');
      return { prefers_reduced_motion: true, continuous_animation: reducedAnimation, switches_round_trip: true };
    });
    await step('keyboard navigation, visible focus and native dialog containment', async () => {
      const assetsNav = page.locator('[data-nav="assets"]');
      await assetsNav.focus();
      await page.keyboard.press('Enter');
      await page.waitForFunction(() => document.body.dataset.view === 'assets');
      const focus = await assetsNav.evaluate(node => ({ active: node === document.activeElement, style: getComputedStyle(node).outlineStyle, width: getComputedStyle(node).outlineWidth }));
      assert.equal(focus.active, true);
      assert.notEqual(focus.style, 'none');
      assert.ok(parseFloat(focus.width) >= 2);
      const detail = page.locator('#catalog-list [data-detail="pdf"]');
      await detail.focus();
      await page.keyboard.press('Enter');
      await page.keyboard.press('Tab');
      assert.equal(await page.locator('#asset-detail').evaluate(node => node.contains(document.activeElement)), true);
      await page.keyboard.press('Escape');
      assert.equal(await detail.evaluate(node => node === document.activeElement), true);
      return { keyboard_hash_navigation: true, visible_focus: focus, dialog_tab_contained: true, escape_refocus: true };
    });
    await step('390 form remains editable, contained and escapable', async () => {
      await page.setViewportSize({ width: 390, height: 844 });
      await nav('quality');
      await page.locator('[data-quality-filter="pending"]').click();
      const trigger = page.locator('[data-review="pdf"]');
      await trigger.click();
      await fillReview('第1页正文、第2页表格', '390 宽度原型交互自检，不保存此输入。');
      await page.getByLabel('已核对来源与许可依据', { exact: true }).check();
      await page.getByLabel('已核对当前产物与具体范围', { exact: true }).check();
      const bounds = await page.locator('#review-dialog').evaluate(node => { const r = node.getBoundingClientRect(); return { left: r.left, right: r.right, top: r.top, bottom: r.bottom, width: r.width, clientWidth: node.clientWidth, scrollWidth: node.scrollWidth }; });
      assert.ok(bounds.left >= 0 && bounds.right <= 390 && bounds.top >= 0 && bounds.bottom <= 844);
      assert.equal(bounds.clientWidth, bounds.scrollWidth);
      assert.equal((await dimensions()).document, 390);
      await page.keyboard.press('Escape');
      assert.equal(await trigger.evaluate(node => node === document.activeElement), true);
      return { viewport: { width: 390, height: 844 }, dialog: bounds, editable: true, escape_refocus: true };
    });
    await step('planned entry is an explicit non-functional service notice', async () => {
      await nav('home');
      await page.locator('.planned-links [data-planned="知识服务"]').click();
      assert.equal(await page.locator('#plan-dialog').isVisible(), true);
      assert.match(await page.locator('#planned-description').innerText(), /后续规划/);
      await page.keyboard.press('Escape');
      return { planned_capability: '知识服务', business_action: false };
    });
    await step('no browser error, external network or API call', async () => {
      assert.deepEqual(report.pageerrors, []);
      assert.deepEqual(report.console_errors, []);
      assert.deepEqual(report.external_requests, []);
      assert.deepEqual(report.api_requests, []);
      return { pageerrors: 0, console_errors: 0, external_requests: 0, api_requests: 0 };
    });
    report.status = 'passed';
  } catch (error) {
    report.status = 'failed';
    report.error = String(error);
  } finally {
    if (browser) await browser.close();
    report.completed_at = new Date().toISOString();
    await fs.writeFile(resultPath, JSON.stringify(report, null, 2) + '\n', 'utf8');
    console.log(JSON.stringify({ status: report.status, passed: report.checks.filter(check => check.status === 'passed').length, failed: report.checks.filter(check => check.status === 'failed').length, result: resultPath }));
    process.exitCode = report.status === 'passed' ? 0 : 1;
  }
})();
