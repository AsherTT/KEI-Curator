import { test, expect } from '@playwright/test'
import { mkdir } from 'node:fs/promises'
import path from 'node:path'

const evidence = path.resolve('../.tmp/m3-ui-browser/evidence')
test.beforeAll(async () => { await mkdir(evidence, { recursive: true }) })

test('首页三尺寸、模块示例隔离、真实Portal入口和路由往返', async ({ page }) => {
  const errors: string[] = []
  const apiRequests: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  page.on('request', request => { if (new URL(request.url()).pathname.startsWith('/api/')) apiRequests.push(request.url()) })
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 900 })
    await page.goto('/')
    await expect(page.locator('.kei-home')).toBeVisible()
    await expect(page.getByRole('heading', { level: 1 })).toContainText('管理你收集的数据')
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    await page.getByTestId('module-explorer').scrollIntoViewIfNeeded()
    for (const module of ['sources', 'acquisition', 'quality', 'assets', 'knowledge', 'curator', 'operations']) {
      await page.getByTestId(`module-tab-${module}`).click()
      await expect(page.getByTestId(`module-panel-${module}`)).toBeVisible()
    }
    await page.screenshot({ path: path.join(evidence, `home-modules-${width}.png`) })
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  }
  expect(apiRequests).toEqual([])
  await page.goto('/portal/assets')
  await expect(page.getByRole('heading', { name: '资产库', exact: true })).toBeVisible()
  await page.reload()
  await expect(page.getByRole('searchbox', { name: '搜索资料名称' })).toBeVisible()
  await page.goto('/portal/curator')
  await expect(page.getByText('Curator正在规划', { exact: true })).toBeVisible()
  await page.goBack()
  await expect(page.getByRole('searchbox', { name: '搜索资料名称' })).toBeVisible()
  await page.goForward()
  await expect(page.getByText('Curator正在规划', { exact: true })).toBeVisible()
  expect(errors).toEqual([])
})

test('滚动文字渐变可逆，暂停及重新进入首页可恢复', async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  await page.goto('/')
  const reading = page.locator('#reading')
  await expect(reading).toHaveAttribute('data-progress', /\d/)
  // Wait for the lazy ScrollTrigger setup, then drive the actual scroll range.
  await expect(page.locator('.kei-home')).toHaveAttribute('data-motion', /./)
  await page.waitForTimeout(800)
  const range = await reading.evaluate(element => {
    const rect = element.getBoundingClientRect()
    return { start: rect.top + window.scrollY - innerHeight * .65, end: rect.bottom + window.scrollY - innerHeight * .78 }
  })
  const values: number[] = []
  for (const progress of [.18, .82, .18]) {
    await page.evaluate(y => window.scrollTo(0, y), range.start + (range.end - range.start) * progress)
    await page.waitForTimeout(650)
    values.push(Number(await reading.getAttribute('data-progress')))
  }
  expect(values[1]).toBeGreaterThan(values[0] + .25)
  expect(values[1]).toBeGreaterThan(values[2] + .25)
  await page.screenshot({ path: path.join(evidence, 'home-reading-reversible.png') })
  await page.getByTestId('home-pause').click()
  await expect(reading).toHaveAttribute('data-progress', '1.000')
  await page.getByTestId('home-pause').click()
  for (let index = 0; index < 2; index++) {
    await page.goto('/portal')
    await expect(page.getByRole('heading', { name: '工作台', exact: true })).toBeVisible()
    await page.goto('/')
    await expect(page.locator('.kei-home')).toBeVisible()
  }
  expect(errors).toEqual([])
})

test('阶段、步骤、示例表单和预览弹窗可以操作且不写入业务', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  const businessRequests: string[] = []
  page.on('request', request => { if (new URL(request.url()).pathname.startsWith('/api/')) businessRequests.push(request.method()) })
  await page.goto('/')
  const phaseGroup = page.getByRole('radiogroup', { name: '查看动效阶段' })
  for (const phase of ['收集资料', '核对内容', '发布版本']) {
    await phaseGroup.getByRole('radio', { name: new RegExp(phase) }).click()
    await expect(phaseGroup.getByRole('radio', { name: new RegExp(phase) })).toBeChecked()
  }
  const steps = page.getByRole('tablist', { name: '数据处理过程' })
  for (let step = 0; step < 4; step++) {
    await steps.getByRole('tab').nth(step).click()
    await expect(page.locator('.home-flow-panel')).toHaveAttribute('data-step', String(step))
  }
  await page.getByTestId('module-tab-sources').click()
  await page.getByTestId('source-name').fill('首页固定示例')
  await page.getByTestId('source-submit').click()
  await expect(page.getByTestId('source-result')).toContainText('首页固定示例')
  await page.getByTestId('module-tab-assets').click()
  await page.getByTestId('asset-filters').getByRole('radio', { name: '表格', exact: true }).click()
  await expect(page.getByTestId('asset-filter-result')).toContainText('2 条合成记录')
  await expect(page.getByTestId('module-panel-assets').getByRole('row').filter({ hasText: '字段一致性样表' })).toContainText('v1')
  await page.getByTestId('module-tab-quality').click()
  await page.getByTestId('quality-failure-toggle').click()
  await expect(page.getByTestId('quality-failure-toggle')).toHaveAttribute('aria-expanded', 'true')
  await page.getByTestId('module-tab-curator').click()
  await page.getByTestId('curator-request').click()
  await expect(page.getByTestId('curator-result')).toContainText('预置回答，未接入 Agent')
  await page.getByTestId('module-tab-operations').click()
  await page.getByTestId('operations-retry').click()
  await expect(page.getByTestId('operations-result')).toContainText('没有创建任务')
  await page.getByRole('button', { name: '放大已定版工作台预览' }).click()
  const dialog = page.getByRole('dialog', { name: '工作台预览' })
  await expect(dialog).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(dialog).toHaveCount(0)
  await expect(page.getByRole('button', { name: '放大已定版工作台预览' })).toBeFocused()
  expect(businessRequests).toEqual([])
})

test('减少动态与WebGL不可用时内容和入口可用', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.addInitScript(() => {
    const getContext = HTMLCanvasElement.prototype.getContext
    HTMLCanvasElement.prototype.getContext = function (this: HTMLCanvasElement, ...args: Parameters<typeof getContext>) {
      if (String(args[0]).includes('webgl')) return null
      return getContext.apply(this, args)
    } as typeof getContext
  })
  await page.goto('/')
  await expect(page.locator('#reading')).toHaveAttribute('data-progress', '1.000')
  await expect(page.getByTestId('home-scene')).toContainText(/3D|图形|示意|WebGL/)
  await expect(page.getByRole('link', { name: /进入.*Portal|进入工作台/ }).first()).toBeVisible()
  await page.getByTestId('module-tab-assets').click()
  await expect(page.getByTestId('module-panel-assets')).toBeVisible()
  await page.screenshot({ path: path.join(evidence, 'home-reduced-fallback-1440.png') })
})

test('Three模型实际渲染三阶段，首页锚点可直接刷新', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByTestId('home-scene')).toHaveAttribute('data-scene-ready', 'true')
  await page.getByTestId('home-pause').click()
  const stages = page.getByRole('radiogroup', { name: '查看动效阶段' }).getByRole('radio')
  for (let index = 0; index < 3; index++) {
    await stages.nth(index).click()
    await expect(page.getByTestId('home-scene').locator('canvas')).toHaveAttribute('data-phase', String(index))
    await page.screenshot({ path: path.join(evidence, `home-three-phase-${index}-1440.png`) })
  }
  await page.goto('/#modules')
  await expect(page.getByTestId('module-explorer')).toBeInViewport()
  await page.reload()
  await expect(page.getByTestId('module-explorer')).toBeInViewport()
})

test('Portal七模块可导航，手机菜单选择后关闭', async ({ page }) => {
  const modules = [
    ['来源与订阅', 'sources'], ['获取与更新（规划）', 'acquisition'],
    ['加工与质量', 'quality'], ['运行保障（规划）', 'operations'],
    ['资产库', 'assets'], ['知识与数据服务（规划）', 'knowledge'], ['Curator（规划）', 'curator'],
  ]
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 900 })
    await page.goto('/portal')
    await expect(page.getByRole('heading', { name: '工作台', exact: true })).toBeVisible()
    for (const [name, route] of modules) {
      if (width === 390) await page.getByRole('button', { name: '切换导航', exact: true }).click()
      await page.getByRole('link', { name, exact: true }).click()
      await expect(page).toHaveURL(new RegExp(`/portal/${route}$`))
      await expect(page.getByRole('heading', { level: 1 })).toHaveText(name.replace('（规划）', ''))
      if (width === 390) await expect(page.getByRole('dialog')).toHaveCount(0)
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    }
  }
})
