import { test, expect } from '@playwright/test'
import type { APIRequestContext } from '@playwright/test'
import { createHash } from 'node:crypto'
import { readFile, mkdir } from 'node:fs/promises'
import path from 'node:path'
import { createServer } from 'node:http'

const evidence = path.resolve('../.tmp/m3-ui-browser/evidence')
const runId = crypto.randomUUID()
const mainSourceName = `浏览器合成样本来源${runId}`
const csvName = `浏览器验收CSV${runId}`
const previewSourceName = `预览合成样本来源${runId}`
const textName = `合成文本安全样本${runId}`
test.describe.configure({ mode: 'serial' })

test.beforeAll(async () => {
  if (process.env.KEI_E2E_ISOLATED !== '1') throw new Error('请先按 frontend/README.md 启动隔离测试库服务，并显式设置 KEI_E2E_ISOLATED=1。')
  await mkdir(evidence, { recursive: true })
})

async function createAsset(request: APIRequestContext, sourceId: string, name: string, kind: string, content?: Buffer, filename = '样本.txt') {
  const created = await request.post('/api/v1/assets', { data: { source_id: sourceId, name, kind } })
  expect(created.status()).toBe(201)
  const asset = await created.json()
  if (!content) return { asset, version: null }
  const imported = await request.post(`/api/v1/assets/${asset.id}/versions?filename=${encodeURIComponent(filename)}`, {
    headers: { 'Content-Type': 'application/octet-stream', 'Idempotency-Key': crypto.randomUUID() }, data: content,
  })
  expect(imported.status()).toBe(201)
  return { asset, version: await imported.json() }
}

test('真实来源、CSV导入、发布、表格预览、浏览器下载、新坏版与撤回', async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  await page.goto('/portal/assets?focus=search&status=empty')
  await expect(page.getByRole('searchbox', { name: '搜索资料名称' })).toBeFocused()
  await expect(page).toHaveURL(/\/portal\/assets\?status=empty$/)
  await expect(page.getByRole('combobox', { name: '按最新版本状态筛选' })).toHaveValue('empty')
  await page.getByRole('combobox', { name: '按最新版本状态筛选' }).selectOption('')
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(`无匹配资料${runId}`)
  await expect(page.getByRole('heading', { name: '没有找到匹配的资料' })).toBeVisible()
  await page.screenshot({ path: path.join(evidence, 'empty-desktop-round-1.png'), fullPage: true })
  await page.getByRole('button', { name: '清除筛选', exact: true }).click()

  await page.getByRole('button', { name: '来源与许可', exact: true }).click()
  const sourceDialog = page.getByRole('dialog', { name: '来源与许可' })
  await sourceDialog.getByLabel('来源名称', { exact: true }).fill(mainSourceName)
  await sourceDialog.getByLabel('许可名称（可选）', { exact: true }).fill('CC0-1.0')
  await sourceDialog.getByLabel('已核对许可，允许用于发布和获取').check()
  await sourceDialog.getByRole('button', { name: '登记来源', exact: true }).click()
  await expect(sourceDialog.getByRole('heading', { name: mainSourceName })).toBeVisible()
  await sourceDialog.getByRole('button', { name: '关闭', exact: true }).click()

  await page.getByRole('button', { name: '导入资料', exact: true }).click()
  const importDialog = page.getByRole('dialog', { name: '导入资料', exact: true })
  await importDialog.getByRole('combobox', { name: '来源', exact: true }).selectOption({ label: mainSourceName })
  await importDialog.getByLabel('资料名称', { exact: true }).fill(csvName)
  await importDialog.getByRole('combobox', { name: '资料类型', exact: true }).selectOption('table')
  const content = Buffer.from('字段,说明\r\n温度,"含逗号,多行\n第二行"\r\n', 'utf8')
  await importDialog.getByLabel('选择文件', { exact: true }).setInputFiles({ name: '测量.csv', mimeType: 'text/csv', buffer: content })
  await importDialog.getByRole('button', { name: '导入并检查' }).click()
  await expect(importDialog.getByRole('heading', { name: '已导入 v1' })).toBeVisible()
  await importDialog.getByRole('button', { name: '查看资料' }).click()
  const detail = page.getByRole('complementary', { name: csvName, exact: true })
  await expect(detail).toBeVisible()
  await expect(page.getByRole('dialog')).toHaveCount(0)
  await expect(detail.getByRole('button', { name: '获取 v1', exact: true })).toBeDisabled()
  await detail.getByRole('tab', { name: '质量', exact: true }).click()
  await expect(detail.getByRole('heading', { name: '通过基础完整性检查' })).toBeVisible()
  await detail.getByRole('button', { name: '发布 v1', exact: true }).click()
  await expect(detail.getByRole('button', { name: '获取 v1', exact: true })).toBeEnabled()
  await detail.getByRole('tab', { name: '内容', exact: true }).click()
  await detail.getByRole('button', { name: '预览这个版本' }).click()
  await expect(detail.getByRole('table')).toBeVisible()
  await expect(detail.getByRole('cell', { name: '含逗号,多行 第二行' })).toBeVisible()
  await expect(detail.getByRole('cell', { name: '含逗号,多行 第二行' })).toHaveCSS('white-space', 'pre-wrap')
  const downloadEvent = page.waitForEvent('download')
  await detail.getByRole('button', { name: '获取 v1', exact: true }).click()
  const download = await downloadEvent
  expect(download.suggestedFilename()).toBe('测量.csv')
  const downloadPath = path.join(evidence, 'downloaded-测量.csv')
  await download.saveAs(downloadPath)
  const actual = await readFile(downloadPath)
  expect(actual.equals(content)).toBe(true)
  expect(createHash('sha256').update(actual).digest('hex')).toBe(createHash('sha256').update(content).digest('hex'))
  await detail.evaluate(element => { element.scrollTop = 0 })
  await page.screenshot({ path: path.join(evidence, 'csv-detail-round-1.png'), fullPage: true })

  await detail.getByRole('button', { name: '导入新版本', exact: true }).click()
  const nextImport = page.getByRole('dialog', { name: '导入新版本', exact: true })
  await nextImport.getByLabel('选择文件', { exact: true }).setInputFiles({ name: '损坏.csv', mimeType: 'text/csv', buffer: Buffer.from([0xff, 0xfe, 0x00]) })
  await nextImport.getByRole('button', { name: '导入并检查' }).click()
  await expect(nextImport.getByRole('heading', { name: '已导入 v2' })).toBeVisible()
  await expect(nextImport.getByText('文件未通过基础检查，已保留原件并隔离。请在质量报告中查看原因。')).toBeVisible()
  await nextImport.getByRole('button', { name: '查看资料' }).click()
  await expect(detail.getByText('当前可获取：v1', { exact: true })).toBeVisible()
  await expect(detail.getByRole('heading', { name: '基础完整性检查未通过' })).toBeVisible()
  await detail.getByRole('combobox', { name: '当前查看版本', exact: true }).selectOption({ label: 'v1，已发布，可获取' })
  await detail.getByText('撤回这个版本', { exact: true }).click()
  await detail.getByLabel('撤回原因', { exact: true }).fill('浏览器验收：核对撤回门禁')
  await detail.getByRole('button', { name: '确认撤回 v1', exact: true }).click()
  await expect(detail.getByRole('button', { name: '获取 v1', exact: true })).toBeDisabled()
  await expect(detail.getByText('当前可获取：暂无', { exact: true })).toBeVisible()
  await detail.getByRole('button', { name: '关闭资料详情', exact: true }).click()
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(csvName)
  await expect(page.getByRole('button', { name: `查看${csvName}`, exact: true })).toBeVisible()
  expect(errors).toEqual([])
})

test('窄屏与键盘、真实筛选和服务失败恢复', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 })
  await page.goto('/portal/assets')
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(csvName)
  await expect(page.getByRole('button', { name: `查看${csvName}`, exact: true })).toBeVisible()
  await expect(page.locator('body')).toHaveJSProperty('scrollWidth', 375)
  await page.getByRole('radio', { name: '文本', exact: true }).click()
  await expect(page.getByRole('heading', { name: '没有找到匹配的资料' })).toBeVisible()
  await page.getByRole('button', { name: '清除筛选', exact: true }).click()
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(csvName)
  await page.getByRole('button', { name: `查看${csvName}`, exact: true }).focus()
  await page.keyboard.press('Enter')
  const detail = page.getByRole('complementary', { name: csvName, exact: true })
  await expect(detail).toBeVisible()
  await expect(page.getByRole('dialog')).toHaveCount(0)
  await page.keyboard.press('Escape')
  await expect(detail).toHaveCount(0)
  await expect(page.getByRole('button', { name: `查看${csvName}`, exact: true })).toBeFocused()
  await page.screenshot({ path: path.join(evidence, 'library-mobile-round-1.png'), fullPage: true })
  await page.route('**/api/v1/catalog/assets?**', route => route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ detail: '数据库暂不可用。' }) }))
  await page.reload()
  await expect(page.getByRole('heading', { name: '暂时读不到资料' })).toBeVisible()
  await page.unroute('**/api/v1/catalog/assets?**')
  await page.getByRole('button', { name: '重新读取', exact: true }).click()
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(csvName)
  await expect(page.getByRole('button', { name: `查看${csvName}`, exact: true })).toBeVisible()
})

test('许可批准与撤销、HTML文本安全呈现及PNG/JPEG真实预览', async ({ page, request }) => {
  const created = await request.post('/api/v1/sources', { data: { name: previewSourceName, approved_for_use: false } })
  expect(created.status()).toBe(201)
  const source = await created.json()
  const hostileText = '<img src=x onerror="window.executed=true">\n这是一段文本，不应被当作网页执行。'
  await createAsset(request, source.id, textName, 'text', Buffer.from(hostileText))
  await page.goto('/portal/assets')
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(textName)
  await page.getByRole('button', { name: `查看${textName}`, exact: true }).click()
  let detail = page.getByRole('complementary', { name: textName, exact: true })
  await expect(detail.getByRole('button', { name: '发布 v1' })).toBeDisabled()
  await detail.getByRole('button', { name: '关闭资料详情', exact: true }).click()
  await page.getByRole('button', { name: '来源与许可', exact: true }).click()
  let sources = page.getByRole('dialog', { name: '来源与许可' })
  let editor = sources.getByRole('article').filter({ has: page.getByRole('heading', { name: previewSourceName, exact: true }) })
  await editor.getByLabel('许可名称', { exact: true }).fill('CC0-1.0')
  await editor.getByLabel('允许该来源的资料发布和获取').check()
  await editor.getByRole('button', { name: '保存许可与使用状态' }).click()
  await expect(editor.getByText('来源许可与使用状态已保存。')).toBeVisible()
  await sources.getByRole('button', { name: '关闭', exact: true }).click()
  await page.getByRole('button', { name: `查看${textName}`, exact: true }).click()
  detail = page.getByRole('complementary', { name: textName, exact: true })
  await detail.getByRole('button', { name: '发布 v1', exact: true }).click()
  await expect(detail.getByRole('button', { name: '获取 v1' })).toBeEnabled()
  await detail.getByRole('button', { name: '预览这个版本' }).click()
  await expect(detail.locator('pre')).toHaveText(hostileText)
  expect(await page.evaluate(() => 'executed' in window)).toBe(false)
  const textDownloadEvent = page.waitForEvent('download')
  await detail.getByRole('button', { name: '获取 v1', exact: true }).click()
  const textDownload = await textDownloadEvent
  const textPath = path.join(evidence, 'downloaded-text.txt')
  await textDownload.saveAs(textPath)
  expect(await readFile(textPath, 'utf8')).toBe(hostileText)
  await detail.getByRole('button', { name: '关闭资料详情', exact: true }).click()
  for (const extension of ['png', 'jpg']) {
    const image = await readFile(path.resolve(`tests/fixtures/grid.${extension}`))
    const imageName = `合成图片${extension}${runId}`
    const result = await createAsset(request, source.id, imageName, 'image', image, `网格.${extension}`)
    expect(result.version.quality.passed).toBe(true)
    expect((await request.post(`/api/v1/versions/${result.version.id}/publish`)).status()).toBe(200)
    await page.reload()
    await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(imageName)
    await page.getByRole('button', { name: `查看${imageName}`, exact: true }).click()
    const imageDetail = page.getByRole('complementary', { name: imageName, exact: true })
    await imageDetail.getByRole('button', { name: '预览这个版本' }).click()
    await expect(imageDetail.getByRole('img')).toBeVisible()
    expect(await imageDetail.getByRole('img').evaluate(element => (element as HTMLImageElement).naturalWidth)).toBe(32)
    const imageDownloadEvent = page.waitForEvent('download')
    await imageDetail.getByRole('button', { name: '获取 v1', exact: true }).click()
    const imageDownload = await imageDownloadEvent
    expect(imageDownload.suggestedFilename()).toBe(`网格.${extension}`)
    const imagePath = path.join(evidence, `downloaded-grid.${extension}`)
    await imageDownload.saveAs(imagePath)
    expect((await readFile(imagePath)).equals(image)).toBe(true)
    await imageDetail.getByRole('button', { name: '关闭资料详情', exact: true }).click()
  }
  await createAsset(request, source.id, `待导入的合成资料${runId}`, 'text')
  const noteName = `待核对的合成笔记${runId}`
  await createAsset(request, source.id, noteName, 'text', Buffer.from('质量检查只验证基础完整性，内容仍需人工核对。'))
  await page.reload()
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(noteName)
  await expect(page.getByRole('button', { name: `查看${noteName}`, exact: true })).toBeVisible()
  await page.screenshot({ path: path.join(evidence, 'library-desktop-round-2.png'), fullPage: true })
  await page.setViewportSize({ width: 375, height: 812 })
  await expect(page.locator('body')).toHaveJSProperty('scrollWidth', 375)
  await page.screenshot({ path: path.join(evidence, 'library-mobile-round-2.png'), fullPage: true })
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.getByRole('button', { name: '来源与许可', exact: true }).click()
  sources = page.getByRole('dialog', { name: '来源与许可' })
  editor = sources.getByRole('article').filter({ has: page.getByRole('heading', { name: previewSourceName, exact: true }) })
  await editor.getByLabel('允许该来源的资料发布和获取').uncheck()
  await editor.getByRole('button', { name: '保存许可与使用状态' }).click()
  await expect(editor.getByText('来源许可与使用状态已保存。')).toBeVisible()
  await sources.getByRole('button', { name: '关闭', exact: true }).click()
  const pngName = `合成图片png${runId}`
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(pngName)
  await page.getByRole('button', { name: `查看${pngName}`, exact: true }).click()
  const revoked = page.getByRole('complementary', { name: pngName, exact: true })
  await expect(revoked.getByRole('heading', { name: '来源暂未获准使用' })).toBeVisible()
  await expect(revoked.getByRole('button', { name: '获取 v1' })).toBeDisabled()
  await expect(revoked.getByRole('img')).toHaveCount(0)
})

test('来源创建响应丢失时阻止盲目重复登记', async ({ page, request }) => {
  const sourceName = `登记响应丢失样本${runId}`
  await page.goto('/portal/assets')
  let calls = 0
  await page.route('**/api/v1/sources', async route => {
    if (route.request().method() !== 'POST') return route.continue()
    calls += 1
    const response = await route.fetch()
    expect(response.status()).toBe(201)
    await route.abort('failed')
  })
  await page.getByRole('button', { name: '来源与许可', exact: true }).click()
  const sources = page.getByRole('dialog', { name: '来源与许可' })
  await sources.getByLabel('来源名称', { exact: true }).fill(sourceName)
  await sources.getByRole('button', { name: '登记来源', exact: true }).click()
  await expect(sources.getByText('登记结果暂不确定，已停止重复登记。请核对下方来源列表；需要重新登记时，先关闭窗口再打开。')).toBeVisible()
  await expect(sources.getByRole('button', { name: '登记来源', exact: true })).toBeDisabled()
  expect(calls).toBe(1)
  const current: { name: string }[] = []
  for (let offset = 0; ; offset += 100) {
    const response = await request.get(`/api/v1/sources?limit=100&offset=${offset}`)
    expect(response.ok()).toBeTruthy()
    const sources = await response.json()
    current.push(...sources)
    if (sources.length < 100) break
  }
  expect(current.filter((source: { name: string }) => source.name === sourceName)).toHaveLength(1)
})

test('上传响应丢失后重试沿用同一资产及幂等键', async ({ page, request }) => {
  const assetName = `幂等重试样本${runId}`
  await page.goto('/portal/assets')
  const keys: string[] = []
  await page.route('**/api/v1/assets/*/versions?**', async route => {
    if (route.request().method() !== 'POST') return route.continue()
    keys.push(route.request().headers()['idempotency-key'])
    const response = await route.fetch()
    expect(response.status()).toBe(201)
    if (keys.length === 1) await route.abort('failed')
    else await route.fulfill({ response })
  })
  await page.getByRole('button', { name: '导入资料', exact: true }).click()
  const form = page.getByRole('dialog', { name: '导入资料', exact: true })
  await form.getByRole('combobox', { name: '来源', exact: true }).selectOption({ label: mainSourceName })
  await form.getByLabel('资料名称', { exact: true }).fill(assetName)
  await form.getByLabel('选择文件', { exact: true }).setInputFiles({ name: '重试.txt', mimeType: 'text/plain', buffer: Buffer.from('同一次导入只产生一个版本。') })
  await form.getByRole('button', { name: '导入并检查' }).click()
  await expect(form.getByRole('button', { name: '重试导入', exact: true })).toBeEnabled()
  await form.getByRole('button', { name: '重试导入', exact: true }).click()
  await expect(form.getByRole('heading', { name: '已导入 v1' })).toBeVisible()
  expect(keys).toHaveLength(2)
  expect(keys[0]).toBe(keys[1])
  const catalog = await (await request.get(`/api/v1/catalog/assets?q=${encodeURIComponent(assetName)}`)).json()
  expect(catalog.total).toBe(1)
  const versions = await (await request.get(`/api/v1/assets/${catalog.items[0].asset.id}/versions`)).json()
  expect(versions).toHaveLength(1)
})

test('新资产登记响应丢失后沿用空资产继续导入', async ({ page, request }) => {
  const assetName = `资产登记响应丢失样本${runId}`
  await page.goto('/portal/assets')
  let created = 0
  await page.route('**/api/v1/assets', async route => {
    if (route.request().method() !== 'POST') return route.continue()
    created += 1
    const response = await route.fetch()
    expect(response.status()).toBe(201)
    await route.abort('failed')
  })
  await page.getByRole('button', { name: '导入资料', exact: true }).click()
  const form = page.getByRole('dialog', { name: '导入资料', exact: true })
  await form.getByRole('combobox', { name: '来源', exact: true }).selectOption({ label: mainSourceName })
  await form.getByLabel('资料名称', { exact: true }).fill(assetName)
  await form.getByLabel('选择文件', { exact: true }).setInputFiles({ name: '恢复.txt', mimeType: 'text/plain', buffer: Buffer.from('沿用已登记资产恢复导入。') })
  await form.getByRole('button', { name: '导入并检查' }).click()
  await expect(form.getByRole('button', { name: '重试导入' })).toBeDisabled()
  await form.getByRole('button', { name: '返回资料列表' }).click()
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(assetName)
  await page.getByRole('button', { name: `查看${assetName}`, exact: true }).click()
  const detail = page.getByRole('complementary', { name: assetName, exact: true })
  await detail.getByRole('button', { name: '导入第一个版本' }).click()
  const resumed = page.getByRole('dialog', { name: '导入新版本', exact: true })
  await resumed.getByLabel('选择文件', { exact: true }).setInputFiles({ name: '恢复.txt', mimeType: 'text/plain', buffer: Buffer.from('沿用已登记资产恢复导入。') })
  await resumed.getByRole('button', { name: '导入并检查' }).click()
  await expect(resumed.getByRole('heading', { name: '已导入 v1' })).toBeVisible()
  expect(created).toBe(1)
  const catalog = await (await request.get(`/api/v1/catalog/assets?q=${encodeURIComponent(assetName)}`)).json()
  expect(catalog.total).toBe(1)
})

test('筛选末页资料发布后自动返回有效页', async ({ page, request }) => {
  const prefix = `翻页复核${runId}-`
  const rows = new RegExp(`^查看${prefix}`)
  const source = await (await request.post('/api/v1/sources', { data: { name: `翻页合成样本来源${runId}`, license_name: 'CC0-1.0', approved_for_use: true } })).json()
  for (let index = 0; index < 13; index += 1) await createAsset(request, source.id, `${prefix}${index}`, 'text', Buffer.from('分页测试'))
  await page.goto('/portal/assets')
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(prefix)
  await page.getByRole('combobox', { name: '按最新版本状态筛选' }).selectOption('ready')
  await expect(page.getByText('找到 13 份资料', { exact: true })).toBeVisible()
  await page.getByRole('button', { name: '下一页', exact: true }).click()
  const row = page.getByRole('button', { name: rows })
  await expect(row).toHaveCount(1)
  const assetName = (await row.getAttribute('aria-label'))?.slice(2)
  expect(assetName).toBeTruthy()
  await row.click()
  const detail = page.getByRole('complementary', { name: assetName, exact: true })
  await detail.getByRole('button', { name: '发布 v1', exact: true }).click()
  await expect(detail.getByRole('button', { name: '获取 v1' })).toBeEnabled()
  await detail.getByRole('button', { name: '关闭资料详情', exact: true }).click()
  await expect(page.getByText('找到 12 份资料', { exact: true })).toBeVisible()
  await expect(page.getByRole('button', { name: rows })).toHaveCount(12)
  await expect(page.getByRole('heading', { name: '没有找到匹配的资料' })).toHaveCount(0)
})

test('外部页面的普通表单和读取请求不能操作本机API及代理', async ({ page, request }) => {
  const source = await (await request.post('/api/v1/sources', { data: { name: `访问保护合成来源${runId}`, approved_for_use: true, license_name: 'CC0-1.0' } })).json()
  const { version } = await createAsset(request, source.id, `跨站拒绝样本${runId}`, 'text', Buffer.from('不得被外部网页发布'))
  const server = createServer((_req, response) => {
    response.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' })
    response.end('<!doctype html><html lang="zh-CN"><title>隔离攻击样本</title><body><p>自检用其它来源页面</p><iframe name="target"></iframe></body></html>')
  })
  await new Promise<void>(resolve => server.listen(0, '127.0.0.1', resolve))
  const address = server.address()
  if (!address || typeof address === 'string') throw new Error('无法启动隔离样本页面')
  try {
    await page.goto(`http://localhost:${address.port}`)
    for (const base of ['http://127.0.0.1:8012', 'http://127.0.0.1:5173']) {
      const target = `${base}/api/v1/versions/${version.id}/publish`
      const rejected = page.waitForResponse(response => response.url() === target && response.request().method() === 'POST')
      await page.evaluate(url => {
        const form = document.createElement('form')
        form.method = 'POST'; form.target = 'target'; form.action = url
        document.body.append(form); form.submit()
      }, target)
      expect((await rejected).status()).toBe(403)
      expect((await (await request.get(`/api/v1/versions/${version.id}`)).json()).status).toBe('ready')
      const readUrl = `${base}/api/v1/health`
      const refusedRead = page.waitForEvent('requestfailed', { predicate: failed => failed.url() === readUrl })
      const blocked = await page.evaluate(async url => {
        try { await fetch(url); return false } catch { return true }
      }, readUrl)
      expect((await refusedRead).failure()).not.toBeNull()
      expect(blocked).toBe(true)
      const serverRefusal = await request.get(readUrl, { headers: { Origin: `http://localhost:${address.port}`, 'Sec-Fetch-Site': 'cross-site' } })
      expect(serverRefusal.status()).toBe(403)
    }
    const direct = await request.get('http://127.0.0.1:8012/api/v1/health', { headers: { 'X-Forwarded-For': '203.0.113.1', 'X-Forwarded-Proto': 'https' } })
    expect(direct.status()).toBe(200)
    expect((await request.get('http://127.0.0.1:8012/api/v1/health', { headers: { Host: 'evil.example' } })).status()).toBe(400)
  } finally {
    await new Promise<void>((resolve, reject) => server.close(error => error ? reject(error) : resolve()))
  }
})

test('外部发布与许可变更可刷新恢复，来源错误可重试，UTF-8预览不切裂字符', async ({ page, request }) => {
  const assetName = `外部状态刷新样本${crypto.randomUUID()}`
  const source = await (await request.post('/api/v1/sources', { data: { name: `刷新回归来源${runId}`, license_name: 'CC0-1.0', approved_for_use: true } })).json()
  const prefix = 'a'.repeat(64 * 1024 - 1)
  const content = Buffer.from(prefix + '中文😀后文', 'utf8')
  const { version } = await createAsset(request, source.id, assetName, 'text', content, '中文边界.txt')
  await page.goto('/portal/assets')
  await expect(page.getByRole('heading', { name: '资产库', exact: true })).toBeVisible()
  await page.getByRole('searchbox', { name: '搜索资料名称' }).fill(assetName)
  await page.getByRole('button', { name: `查看${assetName}`, exact: true }).click()
  const detail = page.getByRole('complementary', { name: assetName, exact: true })
  const getFile = detail.getByRole('button', { name: '获取 v1', exact: true })
  const refresh = detail.getByRole('button', { name: '刷新资料状态', exact: true })
  await expect(getFile).toBeDisabled()
  expect((await request.post(`/api/v1/versions/${version.id}/publish`)).status()).toBe(200)
  await expect(getFile).toBeDisabled()
  await refresh.click()
  await expect(getFile).toBeEnabled()
  await detail.getByRole('button', { name: '预览这个版本', exact: true }).click()
  await expect(detail.locator('.text-preview')).toHaveText(prefix)
  const downloadEvent = page.waitForEvent('download')
  await getFile.click()
  const download = await downloadEvent
  const saved = path.join(evidence, 'downloaded-中文边界.txt')
  await download.saveAs(saved)
  expect(await readFile(saved)).toEqual(content)

  expect((await request.patch(`/api/v1/sources/${source.id}/approval`, { data: { approved_for_use: false } })).status()).toBe(200)
  await getFile.click()
  await expect(detail.getByRole('alert').filter({ hasText: '不允许下载' })).toBeVisible()
  await refresh.click()
  await expect(getFile).toBeDisabled()
  await expect(detail.locator('.text-preview')).toHaveCount(0)

  expect((await request.patch(`/api/v1/sources/${source.id}/approval`, { data: { approved_for_use: true, license_name: 'CC0-1.0' } })).status()).toBe(200)
  await page.route('**/api/v1/sources?*', route => route.fulfill({ status: 503, contentType: 'application/json', body: '{"detail":"合成来源错误"}' }))
  await refresh.click()
  await expect(detail.getByRole('button', { name: '重试刷新来源', exact: true })).toBeEnabled()
  await page.unroute('**/api/v1/sources?*')
  await detail.getByRole('button', { name: '重试刷新来源', exact: true }).click()
  await expect(getFile).toBeEnabled()
  await expect(detail.getByRole('button', { name: '重试刷新来源', exact: true })).toHaveCount(0)
  await detail.getByRole('button', { name: '预览这个版本', exact: true }).click()
  await expect(detail.locator('.text-preview')).toHaveText(prefix)
  await detail.evaluate(element => { element.scrollTop = 0 })
  await page.screenshot({ path: path.join(evidence, 'refresh-utf8-regression.png') })
})

test('质量页区分原件基础检查与派生加工，保留隔离入口', async ({ page, request }) => {
  const stamp = Date.now()
  const source = await (await request.post('/api/v1/sources', { data: { name: `质量页合成来源${stamp}`, license_name: 'CC0-1.0', approved_for_use: true } })).json()
  const asset = await (await request.post('/api/v1/assets', { data: { name: `质量页隔离样本${stamp}`, kind: 'image', source_id: source.id } })).json()
  expect(asset.id).toBeTruthy()
  // Bytes that are not a decodable PNG, so the newest version stays quarantined.
  await request.post(`/api/v1/assets/${asset.id}/versions?filename=${encodeURIComponent('损坏.png')}`, {
    headers: { 'Content-Type': 'application/octet-stream', 'Idempotency-Key': crypto.randomUUID() },
    data: Buffer.from('这不是 PNG 内容'),
  })
  await page.goto('/portal/quality')
  await expect(page.getByRole('heading', { level: 1, name: '加工与质量' })).toBeVisible()
  await page.locator('.processing-originals > summary').click()
  await expect(page.getByText(/原件完整性与派生质量分别检查/)).toBeVisible()
  await expect(page.getByRole('heading', { name: '被隔离的最新版本' })).toBeVisible()
  // 保留测试库时，八份预览由真实排序决定，不假定本轮新建记录在首屏。
  const preview = await (await request.get('/api/v1/catalog/assets?status=quarantined&limit=8&offset=0')).json()
  expect(preview.items.length).toBeGreaterThan(0)
  expect(preview.items.length).toBeLessThanOrEqual(8)
  const previewName = preview.items[0].asset.name
  const row = page.getByRole('button', { name: `查看${previewName}`, exact: true })
  await expect(row).toBeVisible()
  await expect(page.getByRole('heading', { name: '加工记录', exact: true })).toBeAttached()
  await row.click()
  const dialog = page.getByRole('dialog', { name: previewName, exact: true })
  await expect(dialog).toBeVisible()
  await expect(dialog.getByRole('tab', { name: '质量', exact: true })).toHaveAttribute('aria-selected', 'true')
  await expect(dialog.getByRole('heading', { name: '基础完整性检查未通过' })).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(dialog).toHaveCount(0)
  await expect(row).toBeFocused()
  for (let index = 0; index < 13; index++) {
    await createAsset(request, source.id, `质量页超出预览${stamp}-${index}`, 'image', Buffer.from('损坏图片'), '坏图.png')
  }
  await page.reload()
  await page.locator('.processing-originals > summary').click()
  await expect(page.getByText(/显示前 8 份/)).toBeVisible()
  await page.getByRole('link', { name: '在资产库中筛选', exact: true }).click()
  await expect(page.getByRole('combobox', { name: '按最新版本状态筛选' })).toHaveValue('quarantined')
  await page.getByRole('searchbox', { name: '搜索资料名称', exact: true }).fill(`质量页超出预览${stamp}-`)
  await expect(page.getByRole('button', { name: `查看质量页超出预览${stamp}-0`, exact: true })).toBeVisible()
  await page.getByRole('button', { name: '下一页', exact: true }).click()
  await expect(page.getByRole('button', { name: `查看质量页超出预览${stamp}-12`, exact: true })).toBeVisible()
  await page.reload()
  await expect(page.getByRole('combobox', { name: '按最新版本状态筛选' })).toHaveValue('quarantined')
  await page.getByRole('combobox', { name: '按最新版本状态筛选' }).selectOption('')
  await expect(page.getByRole('combobox', { name: '按最新版本状态筛选' })).toHaveValue('')
  await page.goBack()
  await expect(page.getByRole('combobox', { name: '按最新版本状态筛选' })).toHaveValue('quarantined')
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(1440)
  for (const width of [768, 390]) {
    await page.setViewportSize({ width, height: 900 })
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  }
})
