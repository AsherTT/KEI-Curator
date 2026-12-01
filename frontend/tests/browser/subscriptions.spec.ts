import { expect, test, type APIRequestContext, type Page } from '@playwright/test'
import { createHash, randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import type { components } from '../../src/api/generated/schema'

type Subscription = components['schemas']['SubscriptionRead']
type Check = components['schemas']['SubscriptionCheckRead']
type Acquisition = components['schemas']['AcquisitionRead']
type Version = components['schemas']['VersionRead']
type Asset = components['schemas']['AssetRead']
type Source = components['schemas']['SourceRead']

test.skip(process.env.KEI_M44_FIXTURE !== '1', '需要受保护的 M4.4 浏览器测试服务')
test.setTimeout(105_000)
const ready = expect.configure({ timeout: 12_000 })

async function seed(request: APIRequestContext, label: string, origin: string, kind: Asset['kind']) {
  const sourceReply = await request.post('/api/v1/sources', { data: {
    name: `M44 ${label}来源 ${randomUUID().slice(0, 8)}`, origin_url: origin,
    license_name: 'CC0', approved_for_use: true,
  } })
  expect(sourceReply.status()).toBe(201)
  const source = await sourceReply.json() as Source
  const assetReply = await request.post('/api/v1/assets', { data: { name: `M44 ${label}资产`, source_id: source.id, kind } })
  expect(assetReply.status()).toBe(201)
  return { source, asset: await assetReply.json() as Asset }
}

async function createSubscription(page: Page, name: string, source: Source, asset: Asset, kind: 'official' | 'hf' | 'rf') {
  await page.goto('/portal/sources')
  await page.getByRole('button', { name: '新增订阅', exact: true }).first().click()
  const dialog = page.getByRole('dialog', { name: '新增订阅' })
  await dialog.getByLabel('订阅名称').fill(name)
  await dialog.getByLabel('来源', { exact: true }).selectOption(source.id)
  await dialog.getByLabel('目标资产').selectOption(asset.id)
  if (kind === 'official') {
    await dialog.getByLabel('官方资源').selectOption('bpe-2025-table')
    await dialog.getByLabel('检查计划').selectOption('daily')
  }
  if (kind === 'hf') {
    await dialog.getByLabel('数据集仓库').fill('m44-fixture/workbench')
    await dialog.getByLabel('仓库内文件').fill('data/sample.csv')
  }
  if (kind === 'rf') await dialog.getByLabel('导出格式').selectOption('yolov5')
  const saved = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith('/api/v1/subscriptions'))
  await dialog.getByRole('button', { name: '保存订阅' }).click()
  const response = await saved
  expect(response.status()).toBe(201)
  await expect(dialog).toHaveCount(0)
  await expect(page.getByRole('heading', { name, exact: true })).toBeVisible()
  return await response.json() as Subscription
}

async function queueCheck(page: Page, id: string) {
  const queued = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith(`/subscriptions/${id}/checks`))
  await page.getByRole('button', { name: '立即检查', exact: true }).click()
  const response = await queued
  expect(response.status()).toBe(201)
  return await response.json() as Check
}

async function checkFixture(page: Page, id: string, mode: 'same' | 'bad' | 'rate') {
  const result = await page.request.post(`/__m44/check/${id}/${mode}`)
  expect(result.ok()).toBeTruthy()
  return await result.json() as Check
}

async function queueAndFinish(page: Page, task: string) {
  await page.locator(`a[href="/portal/acquisition?task=${task}"]`).click()
  const queued = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith(`/acquisition-tasks/${task}/acquire`))
  await page.getByRole('button', { name: '申请固定版本获取' }).click()
  const requested = await queued
  expect(requested.ok()).toBeTruthy()
  const completed = await page.request.post(`/__m44/acquire/${task}`)
  expect(completed.ok()).toBeTruthy()
  const result = await completed.json() as Acquisition
  expect(result.attempts).toHaveLength(1)
  expect(result.status).toBe('succeeded')
  await ready(page.getByRole('region', { name: '本次获取的固定原件' })).toBeVisible()
  return result.attempts[0].asset_version_id!
}

test('桌面完成官方订阅、限流恢复、固定获取及旧版交付', async ({ page }, run) => {
  const sourceOrigin = 'https://www.gov.uk/government/statistics/business-population-estimates-2025'
  const fixture = await seed(page.request, '官方', sourceOrigin, 'table')
  const prior = await page.request.post(`/api/v1/assets/${fixture.asset.id}/versions?filename=previous.csv`, {
    headers: { 'Content-Type': 'application/octet-stream', 'Idempotency-Key': randomUUID() },
    data: Buffer.from('region,value\nprevious,4\n'),
  })
  expect(prior.status()).toBe(201)
  const previous = await prior.json() as Version
  await page.goto(`/portal/assets?asset=${fixture.asset.id}&version=${previous.id}`)
  await page.getByRole('button', { name: '发布 v1', exact: true }).click()
  await expect(page.getByRole('button', { name: '获取 v1', exact: true })).toBeEnabled()
  const version = await (await page.request.get(`/api/v1/versions/${previous.id}`)).json() as Version
  expect(version.status).toBe('published')

  const sub = await createSubscription(page, `M44 官方周期 ${fixture.asset.id.slice(0, 8)}`, fixture.source, fixture.asset, 'official')
  const detail = page.getByRole('complementary', { name: '订阅详情' })
  await detail.getByRole('button', { name: '暂停计划' }).click()
  await expect(detail.getByRole('button', { name: '恢复计划' })).toBeVisible()

  const check = await queueCheck(page, sub.id)
  expect((await checkFixture(page, check.id, 'rate')).attempts.at(-1)?.error_code).toBe('rate_limited')
  const retried = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith(`/subscription-checks/${check.id}/retry`))
  await detail.getByRole('button', { name: '重试同一检查' }).click()
  const retry = await retried
  expect(retry.ok()).toBeTruthy()
  const retryBody = await retry.json() as Check
  expect(retryBody.id).toBe(check.id)
  expect(retryBody.attempts).toHaveLength(2)
  const changed = await checkFixture(page, check.id, 'same')
  expect(changed.outcome).toBe('changed')
  await ready(detail.getByRole('link', { name: '查看固定获取任务' })).toBeVisible()
  await page.screenshot({ path: run.outputPath('desktop-subscriptions.png'), fullPage: true, animations: 'disabled' })
  await detail.getByRole('button', { name: '恢复计划' }).click()
  await expect(detail.getByRole('button', { name: '暂停计划' })).toBeVisible()

  const versionId = await queueAndFinish(page, changed.observations[0].acquisition_task_id)
  const original = page.getByRole('region', { name: '本次获取的固定原件' })
  await original.getByRole('link', { name: '打开固定版本的 M3 加工' }).click()
  await expect(page.getByLabel('固定输入版本')).toHaveValue(versionId)
  await expect(page.getByRole('button', { name: '新建加工', exact: true })).toBeEnabled()

  // The link opens the acquired version even when it is not the deliverable original.
  await page.goto(`/portal/assets?asset=${fixture.asset.id}&version=${versionId}`)
  await expect(page.getByLabel('当前查看版本')).toHaveValue(versionId)

  await page.goto(`/portal/sources?subscription=${sub.id}`)
  const unchanged = await queueCheck(page, sub.id)
  const unchangedResult = await checkFixture(page, unchanged.id, 'same')
  expect(unchangedResult.outcome).toBe('unchanged')
  await ready(detail.getByText('无变化', { exact: true }).first()).toBeVisible()
  const bad = await queueCheck(page, sub.id)
  const badCheck = await checkFixture(page, bad.id, 'bad')
  const newerId = await queueAndFinish(page, badCheck.observations[0].acquisition_task_id)
  expect(newerId).not.toBe(versionId)
  await expect(original.getByText('原件状态：已隔离')).toBeVisible()
  const delivery = page.getByRole('region', { name: '最近可交付版本' })
  const downloadEvent = page.waitForEvent('download')
  await delivery.getByRole('button', { name: '获取原件 v1' }).click()
  const download = await downloadEvent
  const bytes = await readFile(await download.path())
  expect(createHash('sha256').update(bytes).digest('hex')).toBe(version.content_sha256)
  await expect(original.getByRole('link', { name: '查看本次获取版本' })).toHaveAttribute('href', new RegExp(newerId))
  await expect(delivery.getByRole('link', { name: '查看可交付原件' })).toHaveAttribute('href', new RegExp(version.id))
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }))
  await page.screenshot({ path: run.outputPath('desktop-acquisition.png'), fullPage: true, animations: 'disabled' })
  const revoke = await page.request.patch(`/api/v1/sources/${fixture.source.id}/approval`, { data: { approved_for_use: false } })
  expect(revoke.ok()).toBeTruthy()
  await ready(delivery.getByText('来源许可当前不允许获取已发布版本。')).toBeVisible()
  expect((await page.request.get(`/api/v1/versions/${version.id}/download`)).ok()).toBeFalsy()
  await page.goto('/portal/sources?view=registry')
  await expect(page.getByRole('tab', { name: '来源登记与许可' })).toHaveAttribute('aria-selected', 'true')
})

test('窄屏检查 HF 固定获取与 Roboflow 缺凭据反馈', async ({ page }, run) => {
  await page.setViewportSize({ width: 390, height: 844 })
  const hf = await seed(page.request, 'HF', 'https://huggingface.co', 'table')
  const sub = await createSubscription(page, `M44 HF 窄屏 ${hf.asset.id.slice(0, 8)}`, hf.source, hf.asset, 'hf')
  await expect(page.getByRole('region', { name: '订阅列表' })).toBeHidden()
  const queued = await queueCheck(page, sub.id)
  const checked = await checkFixture(page, queued.id, 'same')
  expect(checked.outcome).toBe('changed')
  await queueAndFinish(page, checked.observations[0].acquisition_task_id)
  await expect(page.getByRole('region', { name: '获取任务列表' })).toBeHidden()
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390)
  await page.screenshot({ path: run.outputPath('mobile-acquisition.png'), fullPage: true, animations: 'disabled' })
  await page.keyboard.press('Escape')
  const taskList = page.getByRole('region', { name: '获取任务列表' })
  await expect(taskList).toBeVisible()
  await expect(taskList.getByRole('button', { name: new RegExp(sub.name) })).toBeFocused()
  await page.goto(`/portal/acquisition?subscription=${randomUUID()}&task=${checked.observations[0].acquisition_task_id}`)
  await page.getByRole('button', { name: '返回列表', exact: true }).click()
  await expect(taskList).toBeFocused()

  const roboflow = await seed(page.request, 'Roboflow', 'https://universe.roboflow.com/m44fixture/workbench', 'image')
  const name = `M44 Roboflow 缺凭据 ${roboflow.asset.id.slice(0, 8)}`
  const missing = await createSubscription(page, name, roboflow.source, roboflow.asset, 'rf')
  expect(missing.connector_status).toBe('not_connected')
  await expect(page.getByText('缺少 Roboflow 凭据，暂不能检查或获取。')).toBeVisible()
  await expect(page.getByRole('button', { name: '立即检查', exact: true })).toBeDisabled()
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390)
  await page.screenshot({ path: run.outputPath('mobile-credentials.png'), fullPage: true, animations: 'disabled' })
  await page.getByRole('button', { name: '返回列表', exact: true }).click()
  const row = page.getByRole('button', { name: new RegExp(name) })
  await row.click()
  await page.keyboard.press('Escape')
  await expect(row).toBeFocused()
})
