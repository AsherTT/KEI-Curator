import { test, expect } from '@playwright/test'
import { mkdir } from 'node:fs/promises'
import path from 'node:path'

const evidence = path.resolve('../.tmp/m3-ui-browser/evidence')
test.beforeAll(async () => { await mkdir(evidence, { recursive: true }) })

test('8898首页三尺寸、类型切换、银墨灰与示例业务隔离', async ({ page }) => {
  const errors: string[] = []
  const requests: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  page.on('request', request => { if (new URL(request.url()).pathname.startsWith('/api/')) requests.push(request.url()) })
  for (const width of [1440, 768, 390]) {
    await page.setViewportSize({ width, height: 1000 })
    await page.goto('/')
    await expect(page.locator('.exact-home')).toHaveAttribute('data-palette', 'graphite')
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('让资料，在同一个空间里展开。')
    await expect(page.locator('.ph-slice')).toHaveCount(3)
    expect(await page.locator('.topbar').evaluate(element => getComputedStyle(element).position)).toBe('fixed')
    expect(await page.locator('.exact-home').evaluate(element => getComputedStyle(element).getPropertyValue('--accent').trim())).toBe('#46566b')
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    await page.locator('.ph-hero .ph-secondary').click()
    await expect(page).toHaveURL(/\/$/)
    await expect(page.locator('#ph-materials')).toBeInViewport()
    const tabs = page.getByRole('tablist', { name: '切换资料类型示例' })
    for (const [kind, filename] of [['pdf', '行业观察2026Q3.pdf'], ['xlsx', '经营指标.xlsx'], ['coco', '场景检测集.zip']]) {
      await tabs.locator(`[data-home-kind=${kind}]`).click()
      await expect(page.locator('#ph-material-name')).toHaveText(filename)
    }
    await page.screenshot({ path: path.join(evidence, `home-exact-material-${width}.png`) })
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  }
  expect(requests).toEqual([])
  expect(errors).toEqual([])
})

test('三章节滚动可逆、章节按钮和真实Portal入口', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 1000 })
  await page.goto('/')
  const range = await page.locator('#ph-sequence').evaluate(element => ({ start: scrollY + element.getBoundingClientRect().top - 92, travel: (element as HTMLElement).offsetHeight - document.querySelector<HTMLElement>('#ph-sticky-stage')!.offsetHeight }))
  expect(range.travel).toBeGreaterThan(500)
  for (const [fraction, chapter] of [[.04, '0'], [.8, '2'], [.04, '0']] as const) {
    await page.evaluate(y => window.scrollTo({ top: y, behavior: 'instant' }), range.start + range.travel * fraction)
    await expect(page.locator('#ph-sequence')).toHaveAttribute('data-home-step', chapter)
  }
  await Promise.all([
    page.evaluate(() => new Promise<void>(resolve => window.addEventListener('scrollend', () => resolve(), { once: true }))),
    page.locator('.ph-stage-navigation [data-home-step-button="1"]').click(),
  ])
  await expect(page.locator('#ph-sequence')).toHaveAttribute('data-home-step', '1')
  await expect(page.locator('[data-home-scene="1"]')).toBeVisible()
  await page.locator('[data-home-locate="2"]').click()
  await expect(page.locator('#ph-locator-selection')).toHaveText('本次范围：第 2 页表格')
  await page.locator('.topbar [data-route=portal]').click()
  await expect(page).toHaveURL(/\/portal$/)
  await expect(page.getByRole('heading', { name: '工作台', exact: true })).toBeVisible()
})

test('窄屏自然展开、键盘类型切换、旧发布与硬失败示例', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await expect(page.locator('[data-home-scene]:visible')).toHaveCount(3)
  const tabs = page.getByRole('tablist', { name: '切换资料类型示例' })
  await tabs.locator('[data-home-kind=pdf]').focus()
  await page.keyboard.press('ArrowRight')
  await expect(tabs.locator('[data-home-kind=xlsx]')).toHaveAttribute('aria-selected', 'true')
  await expect(tabs.locator('[data-home-kind=xlsx]')).toBeFocused()
  await page.keyboard.press('End')
  await expect(page.locator('#ph-material-name')).toHaveText('场景检测集.zip')
  await page.locator('[data-home-version=previous]').click()
  await expect(page.locator('#ph-version-example')).toContainText('旧发布，不被坏结果遮盖。')
  await page.locator('[data-home-version=current]').click()
  await expect(page.locator('#ph-version-example .ph-disabled-control')).toBeDisabled()
})

test('减少动态与透明度保留章节并跨路由保持设置', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/')
  await expect(page.locator('.exact-home')).toHaveAttribute('data-motion', 'off')
  await expect(page.locator('[data-home-scene]:visible')).toHaveCount(3)
  await page.locator('#transparency-toggle').click()
  await expect(page.locator('.exact-home')).toHaveClass(/no-transparency/)
  expect(await page.locator('.ph-slice-workbook').evaluate(element => getComputedStyle(element).backdropFilter)).toBe('none')
  await page.locator('.topbar [data-route=portal]').click()
  await expect(page).toHaveURL(/\/portal$/)
  await page.getByRole('link', { name: '返回首页', exact: true }).click()
  await expect(page.locator('.exact-home')).toHaveClass(/no-transparency/)
  await expect(page.locator('[data-home-scene]:visible')).toHaveCount(3)
})

test('资料章节锚点刷新可用且首页无旧Three画布', async ({ page }) => {
  await page.goto('/#ph-materials')
  await expect(page.locator('#ph-materials')).toBeInViewport()
  await page.reload()
  await expect(page.locator('#ph-materials')).toBeInViewport()
  await expect(page.locator('.exact-home canvas')).toHaveCount(0)
})
test('Portal七模块可导航，手机菜单选择后关闭', async ({ page }) => {
  const modules = [
    ['来源与订阅', 'sources'], ['获取与更新 规划', 'acquisition'],
    ['加工与质量', 'quality'], ['运行保障 规划', 'operations'],
    ['资产库', 'assets'], ['知识与数据服务 规划', 'knowledge'], ['Curator 规划', 'curator'],
  ]
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 900 })
    await page.goto('/portal')
    await expect(page.getByRole('heading', { name: '工作台', exact: true })).toBeVisible()
    for (const [name, route] of modules) {
      if (width === 390) await page.getByRole('button', { name: '切换导航', exact: true }).click()
      await page.getByRole('link', { name, exact: true }).click()
      await expect(page).toHaveURL(new RegExp(`/portal/${route}$`))
      await expect(page.getByRole('heading', { level: 1 })).toHaveText(name.replace(' 规划', ''))
      if (width === 390) await expect(page.getByRole('dialog')).toHaveCount(0)
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    }
  }
})
