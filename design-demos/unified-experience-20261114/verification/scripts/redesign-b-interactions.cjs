/* Re-run: node .tmp/redesign-b-interactions.cjs
   Uses only the isolated prototype server :8896; no business API or database.
   Browser binaries, temp files and report are kept under E:/Codex存储. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');

const root = path.resolve(__dirname, '..');
const temp = path.join(root, '.tmp', 'task-temp');
fs.mkdirSync(temp, { recursive: true });
process.env.TEMP = temp;
process.env.TMP = temp;
process.env.PLAYWRIGHT_BROWSERS_PATH = path.join(root, '.cache', 'playwright-browsers');
const { chromium } = require('../frontend/node_modules/@playwright/test');
const prototypeRoot = path.join(root, 'design-demos', 'unified-experience-20261114');
const verificationRoot = path.join(prototypeRoot, 'verification');
fs.mkdirSync(verificationRoot, { recursive: true });
const baseURL = 'http://127.0.0.1:8896/dir-b.html';
const report = {
  role: 'GPT/Codex developer self-check for an isolated design prototype; not GLM/Deepseek or business acceptance',
  client_date: '2026-11-14',
  target: baseURL,
  source_sha256: crypto.createHash('sha256').update(fs.readFileSync(path.join(prototypeRoot, 'dir-b.html'))).digest('hex'),
  checks: [],
  page_errors: [],
  external_requests: [],
  business_api_requests: [],
  non_read_requests: [],
  console_errors: [],
  status: 'running',
};

async function check(name, run) {
  const started = Date.now();
  try {
    const evidence = await run();
    report.checks.push({ name, status: 'passed', elapsed_ms: Date.now() - started, evidence });
  } catch (error) {
    report.checks.push({ name, status: 'failed', elapsed_ms: Date.now() - started, error: String(error.stack || error) });
    throw error;
  }
}

function track(page) {
  page.on('pageerror', error => report.page_errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') report.console_errors.push(message.text()); });
  page.on('request', request => {
    const url = request.url();
    if (!url.startsWith('http://127.0.0.1:8896/') && !url.startsWith('data:') && !url.startsWith('blob:')) report.external_requests.push(url);
    if (/\/api(?:\/|\?|$)/.test(url)) report.business_api_requests.push(url);
    if (!['GET', 'HEAD'].includes(request.method())) report.non_read_requests.push({ method: request.method(), url });
  });
}

async function view(page, name) {
  await page.goto(`${baseURL}#${name}`);
  await page.waitForFunction(expected => document.body.dataset.view === expected, name);
  await page.evaluate(async () => {
    await document.fonts.ready;
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  });
}

async function chartOption(page) {
  await page.waitForFunction(() => window.echarts?.getInstanceByDom(document.querySelector('#trend-chart')));
  return page.evaluate(() => {
    const node = document.querySelector('#trend-chart');
    const option = window.echarts.getInstanceByDom(node).getOption();
    return {
      version: window.echarts.version,
      width: node.clientWidth,
      height: node.clientHeight,
      x: option.xAxis[0].data,
      axis_font_sizes: [option.xAxis[0].axisLabel.fontSize, option.yAxis[0].axisLabel.fontSize],
      animation: option.animation,
      series: option.series.map(series => ({ name: series.name, type: series.type, data: series.data })),
    };
  });
}

(async () => {
  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    report.browser = browser.version();
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, locale: 'zh-CN', timezoneId: 'Asia/Shanghai' });
    context.setDefaultTimeout(8000);
    const page = await context.newPage();
    track(page);

    await check('首页进入 Portal、原型标识与返回首页', async () => {
      await view(page, 'home');
      assert.match(await page.locator('.prototype-label').innerText(), /设计原型 · 示例数据/);
      await page.locator('.home-actions').getByRole('link', { name: '进入 Portal', exact: true }).click();
      await page.waitForFunction(() => document.body.dataset.view === 'portal');
      const option = await chartOption(page);
      assert.equal(option.version, '6.1.0');
      assert.ok(option.width > 0 && option.height > 0);
      assert.deepEqual(option.series[0].data, [6, 9, 8, 14, 11, 16, 12]);
      assert.deepEqual(option.series[1].data, [4, 6, 5, 10, 8, 12, 9]);
      assert.ok(option.axis_font_sizes.every(size => size >= 12));
      await page.getByRole('link', { name: '返回首页', exact: true }).click();
      await page.waitForFunction(() => document.body.dataset.view === 'home');
      return { home_returned: true, chart: option };
    });

    await check('资产搜索命中、空态、清除恢复与类型筛选', async () => {
      await page.getByRole('navigation', { name: '主导航' }).getByRole('link', { name: '资产库', exact: true }).click();
      await page.waitForFunction(() => document.body.dataset.view === 'assets');
      const search = page.getByRole('searchbox', { name: '搜索资产名称' });
      await search.fill('经营');
      assert.equal(await page.locator('[data-assets-body="assets"] tr').count(), 1);
      assert.match(await page.locator('[data-assets-body="assets"]').innerText(), /经营指标.xlsx/);
      await search.fill('不存在的资料名称');
      assert.equal(await page.locator('[data-assets-body="assets"] tr').count(), 0);
      assert.ok(await page.getByRole('heading', { name: '没有符合条件的代表资料' }).isVisible());
      await page.getByRole('button', { name: '清除筛选' }).click();
      assert.equal(await page.locator('[data-assets-body="assets"] tr').count(), 6);
      assert.ok(await search.evaluate(element => element === document.activeElement));
      await page.getByRole('combobox').selectOption('图片标注');
      assert.equal(await page.locator('[data-assets-body="assets"] tr').count(), 2);
      assert.match(await page.locator('[data-assets-body="assets"]').innerText(), /场景检测集.zip/);
      assert.match(await page.locator('[data-assets-body="assets"]').innerText(), /场景照片.jpg/);
      await page.getByRole('combobox').selectOption('文档');
      assert.equal(await page.locator('[data-assets-body="assets"] tr').count(), 2);
      await page.getByRole('combobox').selectOption('all');
      return { search_hits: 1, empty_rows: 0, restored_rows: 6, image_rows: 2, document_rows: 2 };
    });

    await check('资产详情、Escape 退出与回到触发按钮', async () => {
      const trigger = page.locator('[data-assets-body="assets"]').getByRole('button', { name: '行业观察2026Q3.pdf', exact: true });
      await trigger.click();
      const dialog = page.getByRole('dialog', { name: '行业观察2026Q3.pdf' });
      assert.ok(await dialog.isVisible());
      assert.match(await dialog.innerText(), /原创演示资料/);
      assert.match(await dialog.innerText(), /CC0-1.0/);
      assert.match(await dialog.innerText(), /第 1 页与第 2 页/);
      await page.keyboard.press('Escape');
      assert.equal(await dialog.isVisible(), false);
      assert.ok(await trigger.evaluate(element => element === document.activeElement));
      return { source_license_visible: true, pages: [1, 2], escape_closed: true, focus_returned: true };
    });

    await check('规划入口提示与关闭', async () => {
      await page.getByRole('button', { name: '登记资料', exact: true }).click();
      const dialog = page.getByRole('dialog', { name: '规划能力', exact: true });
      assert.match(await dialog.innerText(), /不连接业务服务/);
      await dialog.getByRole('button', { name: '知道了', exact: true }).click();
      assert.equal(await dialog.isVisible(), false);
      return { no_real_operation_message: true };
    });

    await check('PDF 核对必填验证与只空格拒绝', async () => {
      await page.getByRole('navigation', { name: '主导航' }).getByRole('link', { name: '质量核对', exact: true }).click();
      await page.waitForFunction(() => document.body.dataset.view === 'quality');
      await page.locator('.quality-item').filter({ has: page.getByRole('heading', { name: '行业观察2026Q3.pdf', exact: true }) }).getByRole('button', { name: '查看并记录核对', exact: true }).click();
      const dialog = page.getByRole('dialog', { name: '记录核对范围', exact: true });
      await dialog.getByRole('button', { name: '保存示例核对记录', exact: true }).click();
      assert.ok(await dialog.isVisible());
      const invalid = await page.locator('#review-scope').evaluate(element => !element.validity.valid);
      assert.ok(invalid);
      await page.getByLabel('核对位置与范围', { exact: false }).fill('  \n ');
      await page.getByLabel('核对依据与说明', { exact: false }).fill('   ');
      await page.getByLabel('已核对原件、来源与许可', { exact: true }).check();
      await page.getByLabel('已检查本次提取结果与问题', { exact: true }).check();
      await page.getByLabel('已如实说明人工核对范围', { exact: true }).check();
      await dialog.getByRole('button', { name: '保存示例核对记录', exact: true }).click();
      assert.ok(await dialog.isVisible());
      assert.match(await page.locator('#review-feedback').innerText(), /不能只输入空格/);
      return { native_required_rejected: invalid, whitespace_rejected: true, dialog_remains_open: true };
    });

    await check('PDF 保存仅本页示例核对记录并查看记录', async () => {
      const scope = '第 1 页与第 2 页，逐段对照本地原件。';
      const note = '以两页原创演示 PDF 为依据，检查摘要与表格。';
      await page.getByLabel('核对位置与范围', { exact: false }).fill(scope);
      await page.getByLabel('核对依据与说明', { exact: false }).fill(note);
      await page.getByRole('dialog', { name: '记录核对范围', exact: true }).getByRole('button', { name: '保存示例核对记录', exact: true }).click();
      assert.equal(await page.locator('#review-dialog').isVisible(), false);
      assert.match(await page.locator('#toast').innerText(), /未执行真实发布/);
      await page.getByRole('tab', { name: '核对记录', exact: true }).click();
      assert.match(await page.getByRole('tabpanel').innerText(), /行业观察2026Q3.pdf/);
      assert.ok((await page.getByRole('tabpanel').innerText()).includes(scope));
      assert.ok((await page.getByRole('tabpanel').innerText()).includes(note));
      assert.match(await page.getByRole('tabpanel').innerText(), /没有写入正式服务/);
      return { saved_scope: scope, saved_note: note, memory_only_notice: true, no_actual_publish: true };
    });

    await check('COCO 硬失败不可人工放行、旧版本保留', async () => {
      await page.getByRole('tab', { name: '硬失败 4', exact: true }).click();
      const panel = page.getByRole('tabpanel');
      assert.match(await panel.innerText(), /scene-02.jpg/);
      assert.match(await panel.innerText(), /旧版 v1.1 继续保留/);
      assert.ok(await panel.getByRole('button', { name: '不能人工覆盖', exact: true }).isDisabled());
      assert.equal(await panel.getByRole('button', { name: '查看并记录核对', exact: true }).count(), 0);
      return { disabled_override: true, review_action_absent: true, old_release_preserved: 'v1.1' };
    });

    await check('质量 Tabs 支持左右箭头、Home、End 与焦点', async () => {
      const blocked = page.getByRole('tab', { name: '硬失败 4', exact: true });
      await blocked.focus();
      await page.keyboard.press('ArrowRight');
      assert.equal(await page.getByRole('tab', { name: '核对记录', exact: true }).getAttribute('aria-selected'), 'true');
      assert.ok(await page.getByRole('tab', { name: '核对记录', exact: true }).evaluate(element => element === document.activeElement));
      await page.keyboard.press('Home');
      assert.equal(await page.getByRole('tab', { name: '待核对 12', exact: true }).getAttribute('aria-selected'), 'true');
      await page.keyboard.press('End');
      assert.equal(await page.getByRole('tab', { name: '核对记录', exact: true }).getAttribute('aria-selected'), 'true');
      await page.keyboard.press('ArrowLeft');
      assert.equal(await blocked.getAttribute('aria-selected'), 'true');
      return { arrow_right: 'history', home: 'pending', end: 'history', arrow_left: 'blocked', roving_focus: true };
    });

    await check('趋势范围修改实际 ECharts 数据且能恢复整周', async () => {
      await view(page, 'portal');
      await page.getByRole('button', { name: '工作日', exact: true }).click();
      const workdays = await chartOption(page);
      assert.deepEqual(workdays.x, ['周一', '周二', '周三', '周四', '周五']);
      assert.deepEqual(workdays.series[0].data, [6, 9, 8, 14, 11]);
      assert.deepEqual(workdays.series[1].data, [4, 6, 5, 10, 8]);
      await page.getByRole('button', { name: '整周', exact: true }).click();
      const week = await chartOption(page);
      assert.equal(week.x.length, 7);
      return { workdays, restored_week_points: week.x.length };
    });

    await check('动效与透明度开关同步视觉状态', async () => {
      const motion = page.locator('button[data-motion]');
      await motion.click();
      assert.equal(await page.locator('body').getAttribute('data-motion'), 'off');
      assert.equal(await motion.getAttribute('aria-pressed'), 'true');
      assert.equal((await chartOption(page)).animation, false);
      await motion.click();
      assert.equal(await page.locator('body').getAttribute('data-motion'), 'on');
      const transparency = page.locator('button[data-transparency]');
      await transparency.click();
      assert.equal(await page.locator('body').getAttribute('data-transparency'), 'solid');
      const solid = await page.locator('.header-shell').evaluate(element => ({ backdrop: getComputedStyle(element).backdropFilter, background: getComputedStyle(element).backgroundColor }));
      assert.equal(solid.backdrop, 'none');
      await transparency.click();
      assert.equal(await page.locator('body').getAttribute('data-transparency'), 'glass');
      return { motion_toggles: ['off', 'on'], transparency_toggles: ['solid', 'glass'], solid_style: solid };
    });

    await check('390px 四视图无横向溢出，搜索与核对操作可用', async () => {
      await page.setViewportSize({ width: 390, height: 844 });
      const dimensions = [];
      for (const name of ['home', 'portal', 'assets', 'quality']) {
        await view(page, name);
        const sizes = await page.evaluate(() => ({ view: document.body.dataset.view, width: innerWidth, scroll_width: document.documentElement.scrollWidth }));
        assert.ok(sizes.scroll_width <= sizes.width, `${name} horizontal overflow`);
        dimensions.push(sizes);
      }
      await view(page, 'assets');
      await page.getByRole('searchbox', { name: '搜索资产名称' }).fill('经营');
      assert.equal(await page.locator('[data-assets-body="assets"] tr').count(), 1);
      const assetName = page.locator('[data-assets-body="assets"]').getByRole('button', { name: '经营指标.xlsx', exact: true });
      const font = await assetName.evaluate(element => getComputedStyle(element).fontSize);
      assert.equal(font, '16px');
      await assetName.click();
      assert.ok(await page.getByRole('dialog', { name: '经营指标.xlsx', exact: true }).isVisible());
      await page.getByRole('button', { name: '查看质量核对', exact: true }).click();
      await page.waitForFunction(() => document.body.dataset.view === 'quality');
      await page.locator('.quality-item').filter({ has: page.getByRole('heading', { name: '经营指标.xlsx', exact: true }) }).getByRole('button', { name: '查看并记录核对', exact: true }).click();
      assert.ok(await page.getByRole('dialog', { name: '记录核对范围', exact: true }).isVisible());
      assert.equal(await page.locator('#review-scope').evaluate(element => getComputedStyle(element).fontSize), '16px');
      await page.keyboard.press('Escape');
      const targetSizes = await page.locator('.top-nav .nav-link, .header-tools button, .quality-tab').evaluateAll(elements => elements.filter(element => element.getClientRects().length).map(element => ({ text: element.textContent.trim(), width: element.getBoundingClientRect().width, height: element.getBoundingClientRect().height })));
      assert.ok(targetSizes.every(size => size.height >= 44 && size.width >= 44), JSON.stringify(targetSizes));
      return { dimensions, asset_name_font: font, form_text_font: '16px', control_targets: targetSizes };
    });

    await check('减少动画偏好禁用连续动效和图表动画', async () => {
      const reducedContext = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce', locale: 'zh-CN' });
      try {
        const reduced = await reducedContext.newPage();
        track(reduced);
        await view(reduced, 'home');
        assert.equal(await reduced.locator('body').getAttribute('data-motion'), 'off');
        const effects = await reduced.locator('.flow-rail').evaluate(element => ({ animation: getComputedStyle(element, '::after').animationName, display: getComputedStyle(element, '::after').display }));
        assert.equal(effects.animation, 'none');
        await view(reduced, 'portal');
        assert.equal((await chartOption(reduced)).animation, false);
        return { motion_state: 'off', css_continuous_animation: effects, chart_animation: false };
      } finally {
        await reducedContext.close();
      }
    });

    await check('全程无脚本错误、外网、业务 API 或写请求', async () => {
      assert.deepEqual(report.page_errors, []);
      assert.deepEqual(report.console_errors, []);
      assert.deepEqual(report.external_requests, []);
      assert.deepEqual(report.business_api_requests, []);
      assert.deepEqual(report.non_read_requests, []);
      return { page_errors: 0, console_errors: 0, external_requests: 0, business_api_requests: 0, non_read_requests: 0 };
    });
    await context.close();
    report.status = 'passed';
  } catch (error) {
    report.status = 'failed';
    report.error = String(error.stack || error);
    process.exitCode = 1;
  } finally {
    if (browser) await browser.close();
    report.summary = { passed: report.checks.filter(item => item.status === 'passed').length, failed: report.checks.filter(item => item.status === 'failed').length };
    fs.writeFileSync(path.join(verificationRoot, 'b-interactions.json'), JSON.stringify(report, null, 2) + '\n');
    process.stdout.write(JSON.stringify({ status: report.status, ...report.summary, errors: report.page_errors, failed: report.checks.filter(item => item.status === 'failed') }, null, 2) + '\n');
  }
})();
