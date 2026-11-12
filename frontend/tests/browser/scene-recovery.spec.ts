import { test, expect } from '@playwright/test'

test('Three分块加载失败仍可浏览首页和进入Portal', async ({ page }) => {
  await page.route(/\/(?:src\/features\/home\/scene\.ts|assets\/scene-[^/]+\.js)(?:\?|$)/, route => route.abort())
  await page.goto('/')
  await expect(page.getByRole('img', { name: '数据分层模型的文字说明' })).toBeVisible()
  await expect(page.getByRole('heading', { level: 1 })).toContainText('管理你收集的数据')
  await page.getByRole('link', { name: '进入 Portal', exact: true }).first().click()
  await expect(page.getByRole('heading', { name: '工作台', exact: true })).toBeVisible()
})

test('Three初始化中途失败立即清理，重新进入可恢复并释放上下文', async ({ page }) => {
  await page.addInitScript(() => {
    const listeners: { target: EventTarget; type: string; listener: EventListenerOrEventListenerObject | null }[] = []
    const contexts = new Set<WebGLRenderingContext | WebGL2RenderingContext>()
    let disconnects = 0
    let injected = false
    const interested = (target: EventTarget, type: string) => target instanceof HTMLElement
      && (target.dataset.testid === 'home-scene' || target.tagName === 'CANVAS')
      && ['pointermove', 'pointerleave', 'webglcontextlost', 'webglcontextrestored'].includes(type)
    const add = EventTarget.prototype.addEventListener
    const remove = EventTarget.prototype.removeEventListener
    EventTarget.prototype.addEventListener = function (type, listener, options) {
      if (interested(this, type)) listeners.push({ target: this, type, listener })
      add.call(this, type, listener, options)
    }
    EventTarget.prototype.removeEventListener = function (type, listener, options) {
      const index = listeners.findIndex(item => item.target === this && item.type === type && item.listener === listener)
      if (index >= 0) listeners.splice(index, 1)
      remove.call(this, type, listener, options)
    }
    const getContext = HTMLCanvasElement.prototype.getContext
    HTMLCanvasElement.prototype.getContext = function (this: HTMLCanvasElement, ...args: Parameters<typeof getContext>) {
      const context = getContext.apply(this, args)
      if (String(args[0]).includes('webgl') && context) contexts.add(context as unknown as WebGLRenderingContext)
      return context
    } as typeof getContext
    const OriginalResizeObserver = ResizeObserver
    window.ResizeObserver = class extends OriginalResizeObserver {
      override observe(target: Element, options?: ResizeObserverOptions) {
        if (target instanceof HTMLElement && target.dataset.testid === 'home-scene' && !injected) {
          injected = true
          throw new Error('测试注入：监听已挂载后初始化失败')
        }
        super.observe(target, options)
      }
      override disconnect() { disconnects++; super.disconnect() }
    }
    Object.defineProperty(window, 'keiSceneProbe', { get: () => ({
      listeners: listeners.length, contexts: contexts.size,
      lost: [...contexts].filter(context => context.isContextLost()).length,
      disconnects, injected,
    }) })
  })
  const probe = () => page.evaluate(() => (window as unknown as { keiSceneProbe: {
    listeners: number; contexts: number; lost: number; disconnects: number; injected: boolean
  } }).keiSceneProbe)
  await page.goto('/')
  await expect(page.getByTestId('home-scene')).toContainText('本设备暂不显示 3D 效果')
  await expect.poll(async () => (await probe()).listeners).toBe(0)
  expect((await probe()).disconnects).toBeGreaterThan(0)
  expect((await probe()).injected).toBe(true)
  expect((await probe()).contexts).toBeGreaterThan(0)
  await expect.poll(async () => { const state = await probe(); return state.lost === state.contexts }).toBe(true)
  for (let index = 0; index < 2; index++) {
    await page.getByRole('link', { name: '进入 Portal', exact: true }).first().click()
    await expect(page.getByRole('heading', { name: '工作台', exact: true })).toBeVisible()
    await page.getByRole('link', { name: '返回首页', exact: true }).click()
    await expect(page.getByTestId('home-scene')).toHaveAttribute('data-scene-ready', 'true')
    await page.getByRole('link', { name: '进入 Portal', exact: true }).first().click()
    await expect.poll(async () => (await probe()).listeners).toBe(0)
    await expect.poll(async () => { const state = await probe(); return state.lost === state.contexts }).toBe(true)
    if (index === 0) await page.getByRole('link', { name: '返回首页', exact: true }).click()
  }
})
