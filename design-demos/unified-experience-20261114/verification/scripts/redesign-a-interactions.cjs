// Developer-only interaction check for the isolated design prototype; no business services.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');

const root = 'E:/Codex存储/KEICurator';
process.env.TEMP = path.join(root, '.tmp/task-temp');
process.env.TMP = process.env.TEMP;
process.env.PLAYWRIGHT_BROWSERS_PATH = path.join(root, '.cache/playwright-browsers');
const { chromium } = require(path.join(root, 'frontend/node_modules/@playwright/test'));
const target = 'http://127.0.0.1:8896/dir-a.html';
const output = path.join(root, 'design-demos/unified-experience-20261114/verification/a-interactions.json');
const previous = fs.existsSync(output) ? JSON.parse(fs.readFileSync(output, 'utf8')) : null;
const result = {
  scope: 'A 独立设计原型开发交互自检；不等于 GLM/DS 独立业务验收',
  target,
  startedAt: new Date().toISOString(),
  sourceSha256: crypto.createHash('sha256').update(fs.readFileSync(path.join(root, 'design-demos/unified-experience-20261114/dir-a.html'))).digest('hex'),
  browser: null,
  checks: [],
  pageErrors: [],
  externalRequests: [],
  apiRequests: [],
  consoleErrors: [],
  previousRuns: previous ? [...(previous.previousRuns || []), { startedAt: previous.startedAt, completedAt: previous.completedAt, status: previous.status, checks: previous.checks, failure: previous.failure }] : [],
};

async function main() {
  const browser = await chromium.launch({ headless: true });
  result.browser = browser.version();
  const context = await browser.newContext({
    viewport: { width: 1440, height: 1000 },
    locale: 'zh-CN', timezoneId: 'Asia/Shanghai',
  });
  const page = await context.newPage();
  page.on('pageerror', error => result.pageErrors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') result.consoleErrors.push(message.text()); });
  page.on('request', request => {
    const url = new URL(request.url());
    if (!['127.0.0.1', 'localhost'].includes(url.hostname)) result.externalRequests.push(request.url());
    if (/\/api(?:\/|$)/.test(url.pathname)) result.apiRequests.push(request.url());
  });
  const check = async (name, run) => {
    try {
      const details = await run();
      result.checks.push({ name, status: 'passed', ...(details ? { details } : {}) });
    } catch (error) {
      result.checks.push({ name, status: 'failed', error: error.stack || error.message });
      throw error;
    }
  };
  try {
    await check('直接进入 #home 显示导航、示例标识且页面位于顶部', async () => {
      await page.goto(target + '#home', { waitUntil: 'networkidle' });
      await page.waitForTimeout(120);
      const top = await page.evaluate(() => ({
        hash: location.hash, view: document.body.dataset.view, scrollY,
        marker: document.querySelector('.demo-marker').getBoundingClientRect().top,
        nav: document.querySelector('.topnav').getBoundingClientRect().top,
      }));
      assert.equal(top.hash, '#home'); assert.equal(top.view, 'home');
      assert.equal(top.scrollY, 0); assert.equal(top.marker, 0); assert.ok(top.nav >= 30);
      assert.equal(await page.locator('.demo-marker').isVisible(), true);
      return top;
    });
    await check('首页进入 Portal、真实图表轴标签及返回首页', async () => {
      await page.getByRole('link', { name: '进入 Portal' }).click();
      await page.waitForFunction(() => document.body.dataset.view === 'portal' && window.echarts.getInstanceByDom(document.querySelector('#trend-chart')));
      const chart = await page.evaluate(() => {
        const option = window.echarts.getInstanceByDom(document.querySelector('#trend-chart')).getOption();
        return { version: window.echarts.version, xFont: option.xAxis[0].axisLabel.fontSize, yFont: option.yAxis[0].axisLabel.fontSize, tooltipFont: option.tooltip[0].textStyle.fontSize, values: option.series.map(s => s.data) };
      });
      assert.equal(chart.version, '6.1.0'); assert.ok(chart.xFont >= 12 && chart.yFont >= 12 && chart.tooltipFont >= 12);
      assert.deepEqual(chart.values, [[6,9,8,14,11,16,12], [4,6,5,10,8,12,9]]);
      await page.getByRole('link', { name: '返回首页', exact: true }).click();
      assert.equal(await page.evaluate(() => document.body.dataset.view), 'home');
      assert.equal(await page.evaluate(() => scrollY), 0);
      return chart;
    });
    await check('搜索、空结果恢复及类型过滤使用相同代表样例', async () => {
      await page.goto(target + '#assets', { waitUntil: 'networkidle' });
      assert.equal(await page.locator('#asset-list .asset-row').count(), 6);
      await page.locator('#asset-search').fill('经营指标');
      assert.equal(await page.locator('#asset-list .asset-row').count(), 1);
      assert.match(await page.locator('#asset-list').innerText(), /经营指标.xlsx/);
      await page.locator('#asset-search').fill('不存在的资料');
      assert.equal(await page.locator('#asset-list .asset-row').count(), 0);
      await page.getByRole('button', { name: '清空筛选' }).click();
      assert.equal(await page.locator('#asset-list .asset-row').count(), 6);
      await page.locator('#asset-filter').selectOption('表格');
      assert.equal(await page.locator('#asset-list .asset-row').count(), 2);
      await page.locator('#asset-search').fill('来源清单');
      assert.equal(await page.locator('#asset-list .asset-row').count(), 1);
      await page.locator('#asset-search').fill('');
      await page.locator('#asset-filter').selectOption('all');
      return { representativeAssets: 6, tableFilter: 2, searchMatch: 1 };
    });
    await check('资料原生 dialog 打开、Escape 关闭并恢复焦点', async () => {
      const trigger = page.getByRole('button', { name: '查看行业观察2026Q3.pdf详情', exact: true });
      await trigger.click();
      assert.equal(await page.locator('#asset-dialog').evaluate(el => el.open), true);
      assert.match(await page.locator('#asset-dialog').innerText(), /CC0-1.0/);
      assert.match(await page.locator('#asset-dialog').innerText(), /第 1—2 页/);
      await page.keyboard.press('Escape');
      await page.waitForFunction(() => !document.querySelector('#asset-dialog').open);
      await page.waitForFunction(() => document.activeElement?.getAttribute('data-asset') === 'pdf');
      return { focusReturned: true, nativeDialog: true };
    });
    await check('PDF 核对表单必填、勾选与保存本页示例', async () => {
      await page.goto(target + '#quality', { waitUntil: 'networkidle' });
      assert.match(await page.locator('#quality-evidence').innerText(), /第 1—2 页/);
      await page.locator('[data-open-review]').click();
      assert.equal(await page.locator('#review-form').evaluate(el => el.checkValidity()), false);
      await page.getByRole('button', { name: '保存核对示例' }).click();
      assert.equal(await page.locator('#review-dialog').evaluate(el => el.open), true);
      await page.locator('#review-range').fill('第 1—2 页，正文与表格');
      await page.locator('#review-note').fill('对照原创演示原件，已核对标题与表格列；未核对其他范围。');
      assert.equal(await page.locator('#review-form').evaluate(el => el.checkValidity()), false);
      await page.locator('input[name=original]').check();
      await page.locator('input[name=boundary]').check();
      assert.equal(await page.locator('#review-form').evaluate(el => el.checkValidity()), true);
      await page.getByRole('button', { name: '保存核对示例' }).click();
      assert.equal(await page.locator('#review-dialog').evaluate(el => el.open), false);
      assert.match(await page.locator('#quality-evidence').innerText(), /核对示例已记录，尚未发布/);
      assert.match(await page.locator('#quality-evidence').innerText(), /第 1—2 页，正文与表格/);
      assert.match(await page.locator('#toast').innerText(), /未执行发布/);
      await page.reload({ waitUntil: 'networkidle' });
      assert.doesNotMatch(await page.locator('#quality-evidence').innerText(), /核对示例已记录，尚未发布/);
      return { requiredFields: ['range', 'note', 'original', 'boundary'], recordSurvivesReload: false, businessPublish: false };
    });
    await check('COCO 硬失败不可放行，旧 v1.4 发布仍保留', async () => {
      await page.locator('[data-tab=coco]').click();
      assert.equal(await page.getByRole('button', { name: '硬失败 · 不可放行', exact: true }).isDisabled(), true);
      const text = await page.locator('#quality-evidence').innerText();
      assert.match(text, /images\/scene_004.jpg/); assert.match(text, /旧可用发布 v1.4 仍保留/);
      assert.equal(await page.locator('[data-open-review]').count(), 0);
      return { hardFailureOverride: false, oldRelease: 'v1.4' };
    });
    await check('质量 tabs 支持方向键、Home 与可见焦点', async () => {
      await page.locator('[data-tab=pdf]').click();
      await page.locator('[data-tab=pdf]').focus();
      await page.keyboard.press('ArrowDown');
      assert.equal(await page.locator('[data-tab=xlsx]').getAttribute('aria-selected'), 'true');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'tab-xlsx');
      await page.keyboard.press('ArrowDown');
      assert.equal(await page.locator('[data-tab=coco]').getAttribute('aria-selected'), 'true');
      await page.keyboard.press('Home');
      assert.equal(await page.locator('[data-tab=pdf]').getAttribute('aria-selected'), 'true');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'tab-pdf');
      return { keys: ['ArrowDown', 'Home'], rovingTabIndex: true };
    });
    await check('减动效与减透明两个开关实际生效', async () => {
      await page.locator('button[data-motion]').click();
      assert.equal(await page.locator('body').getAttribute('data-motion'), 'off');
      assert.equal(await page.locator('button[data-motion]').getAttribute('aria-pressed'), 'true');
      await page.locator('button[data-transparency]').click();
      assert.equal(await page.locator('body').getAttribute('data-transparency'), 'off');
      const bg = await page.locator('.topnav').evaluate(el => ({ color: getComputedStyle(el).backgroundColor, image: getComputedStyle(el).backgroundImage, blur: getComputedStyle(el).backdropFilter }));
      assert.equal(bg.color, 'rgb(255, 255, 255)'); assert.equal(bg.image, 'none'); assert.equal(bg.blur, 'none');
      await page.locator('button[data-motion]').click();
      await page.locator('button[data-transparency]').click();
      assert.equal(await page.locator('body').getAttribute('data-motion'), 'on');
      assert.equal(await page.locator('body').getAttribute('data-transparency'), 'on');
      return bg;
    });
    await check('390 手机核对表单可操作、无页面横向溢出', async () => {
      await page.setViewportSize({ width: 390, height: 844 });
      await page.locator('[data-open-review]').click();
      await page.locator('#review-range').fill('第 1—2 页');
      await page.locator('#review-note').fill('手机端对照范围示例；其余内容未覆盖。');
      await page.locator('input[name=original]').check();
      await page.locator('input[name=boundary]').check();
      const size = await page.evaluate(() => ({
        viewport: innerWidth, document: document.documentElement.scrollWidth,
        dialog: document.querySelector('#review-dialog').getBoundingClientRect().toJSON(),
        inputFont: getComputedStyle(document.querySelector('#review-range')).fontSize,
        noteFont: getComputedStyle(document.querySelector('#review-note')).fontSize,
      }));
      assert.ok(size.document <= size.viewport); assert.ok(size.dialog.left >= 0 && size.dialog.right <= size.viewport);
      assert.ok(parseFloat(size.inputFont) >= 16 && parseFloat(size.noteFont) >= 16);
      await page.getByRole('button', { name: '保存核对示例' }).click();
      assert.equal(await page.locator('#review-dialog').evaluate(el => el.open), false);
      assert.match(await page.locator('#quality-evidence').innerText(), /手机端对照范围示例/);
      return size;
    });
    await check('系统减少动画时没有连续运行动画', async () => {
      await page.emulateMedia({ reducedMotion: 'reduce' });
      await page.goto(target + '#home', { waitUntil: 'networkidle' });
      const state = await page.evaluate(() => ({
        reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
        running: document.getAnimations().filter(a => a.playState === 'running').length,
        flowAnimation: getComputedStyle(document.querySelector('.stage-flow .stream')).animationName,
      }));
      assert.equal(state.reducedMotion, true); assert.equal(state.running, 0); assert.equal(state.flowAnimation, 'none');
      return state;
    });
    await check('没有页面错误、外网或业务 API 请求', async () => {
      assert.deepEqual(result.pageErrors, []); assert.deepEqual(result.consoleErrors, []);
      assert.deepEqual(result.externalRequests, []); assert.deepEqual(result.apiRequests, []);
      return { pageErrors: 0, consoleErrors: 0, externalRequests: 0, apiRequests: 0 };
    });
    const html = fs.readFileSync(path.join(root, 'design-demos/unified-experience-20261114/dir-a.html'), 'utf8');
    const vendorTag = html.indexOf('<script data-vendor=');
    const vendorStart = html.indexOf('>', vendorTag) + 1;
    const vendor = html.slice(vendorStart + 1, html.indexOf('</script>', vendorStart) - 1);
    result.vendor = { bytes: Buffer.byteLength(vendor), sha256: crypto.createHash('sha256').update(vendor).digest('hex') };
    assert.equal(result.vendor.sha256, 'b66b25aeb4df84e33199dc21694014d336d222cbd9deb0e5a7c14bd6aa0d0fd0');
    result.status = 'passed';
  } catch (error) {
    result.status = 'failed'; result.failure = error.stack || error.message; process.exitCode = 1;
  } finally {
    result.completedAt = new Date().toISOString();
    result.passed = result.checks.filter(c => c.status === 'passed').length;
    result.failed = result.checks.filter(c => c.status === 'failed').length;
    fs.writeFileSync(output, JSON.stringify(result, null, 2) + '\n', 'utf8');
    await context.close(); await browser.close();
  }
  console.log(JSON.stringify({ status: result.status, passed: result.passed, failed: result.failed, output }));
}
main().catch(error => { console.error(error); process.exitCode = 1; });
