import { test, expect } from '@playwright/test'

test('观察器不可用时静态切片、减少动态与真实Portal入口仍可用', async ({ page }) => {
  await page.addInitScript(() => {
    const original = window.ResizeObserver
    window.ResizeObserver = class { constructor() { throw new Error('测试注入：观察器不可用') } } as unknown as typeof ResizeObserver
    Object.defineProperty(window, 'restoreHomeObserver', { value: () => { window.ResizeObserver = original } })
  })
  const api: string[] = []
  const errors: string[] = []
  page.on('request', request => { if (new URL(request.url()).pathname.startsWith('/api/')) api.push(request.url()) })
  page.on('pageerror', error => errors.push(error.message))
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/')
  await expect(page.getByRole('heading', { level: 1 })).toContainText('在同一个空间里展开。')
  await expect(page.locator('.ph-slice')).toHaveCount(3)
  await expect(page.locator('[data-home-scene]:visible')).toHaveCount(3)
  await page.locator('.ph-material-tabs [data-home-kind=xlsx]').click()
  await expect(page.locator('#ph-material-content')).toContainText('单位“万元”')
  expect(api).toEqual([])
  expect(errors).toEqual([])
  await page.evaluate(() => (window as unknown as { restoreHomeObserver: () => void }).restoreHomeObserver())
  await page.locator('.topbar [data-route=portal]').click()
  await expect(page).toHaveURL(/\/portal$/)
})

test('首页往返后滚动监听正常恢复并在离开时清理', async ({ page }) => {
  await page.addInitScript(() => {
    const active = new Map<string, EventListenerOrEventListenerObject>()
    const add = window.addEventListener
    const remove = window.removeEventListener
    window.addEventListener = function (this: Window, type: string, listener: EventListenerOrEventListenerObject, options?: boolean | AddEventListenerOptions) {
      if (typeof listener === 'function' && listener.name === 'homeScroll') active.set(type, listener)
      return add.call(this, type, listener, options)
    } as typeof add
    window.removeEventListener = function (this: Window, type: string, listener: EventListenerOrEventListenerObject, options?: boolean | EventListenerOptions) {
      if (active.get(type) === listener) active.delete(type)
      return remove.call(this, type, listener, options)
    } as typeof remove
    Object.defineProperty(window, 'homeScrollProbe', { get: () => [...active.keys()] })
  })
  const probe = () => page.evaluate(() => (window as unknown as { homeScrollProbe: string[] }).homeScrollProbe)
  for (let index = 0; index < 2; index++) {
    if (index === 0) await page.goto('/')
    else await page.getByRole('link', { name: '返回首页', exact: true }).click()
    await expect(page.locator('.exact-home')).toBeVisible()
    await expect.poll(probe).toEqual(['scroll', 'resize'])
    await page.locator('.ph-stage-navigation [data-home-step-button="2"]').click()
    await expect(page.locator('#ph-sequence')).toHaveAttribute('data-home-step', '2')
    await page.locator('.topbar [data-route=portal]').click()
    await expect(page).toHaveURL(/\/portal$/)
    await expect.poll(probe).toEqual([])
  }
})
