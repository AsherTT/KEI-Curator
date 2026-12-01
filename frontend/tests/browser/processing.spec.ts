/** M3.5 开发自检。真实已知真值样本和自动化核对记录，不代替人类语义核验或 DSH 独立验收。 */
import { expect, test } from '@playwright/test'
import type { APIRequestContext, Locator, Page } from '@playwright/test'
import { execFile } from 'node:child_process'
import { createHash, randomUUID } from 'node:crypto'
import { mkdir, mkdtemp, readFile, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { promisify } from 'node:util'
import type { components } from '../../src/api/generated/schema'

type Run = components['schemas']['ProcessingRunRead']
type Release = components['schemas']['ReleaseRead']
type ReleaseState = components['schemas']['RunReleaseState']
type Review = components['schemas']['ReviewRead']
type Version = components['schemas']['VersionRead']
type Asset = components['schemas']['AssetRead']
type Source = components['schemas']['SourceRead']
type Artifact = components['schemas']['ProcessingArtifactRead']
type JsonObject = Record<string, unknown>

const project = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..')
const evidenceRoot = path.join(project, '.tmp/m35-browser-results/evidence')
const objects = path.resolve(process.env.KEI_TEST_STORAGE_ROOT ?? path.join(project, '.tmp/m3-ui-browser/objects'))
const temporary = path.join(project, '.tmp/m35-browser-temp')
const sampleRoot = 'E:/Codex存储/KEICurator-data/samples'
const reviewer = 'GPT开发自检（原创真值自动化API记录，非真实人类语义核验）'
const execute = promisify(execFile)
let evidence = ''
let testDatabaseUrl = ''
const secretValues: string[] = []

test.describe.configure({ mode: 'serial' })
test.setTimeout(150_000)

function sha256(content: Buffer) { return createHash('sha256').update(content).digest('hex') }
function sanitize(value: string) {
  for (const secret of secretValues) if (secret) value = value.replaceAll(secret, '[REDACTED]')
  return value
}
async function save(name: string, value: unknown) {
  await writeFile(path.join(evidence, name), sanitize(JSON.stringify(value, null, 2)) + '\n', 'utf8')
}

test.beforeAll(async () => {
  if (process.env.KEI_E2E_ISOLATED !== '1') throw new Error('仅允许 tests/serve_api.py 的隔离测试服务，需显式设置 KEI_E2E_ISOLATED=1。')
  if (!project.replaceAll('\\', '/').toLowerCase().startsWith('e:/codex存储/')) throw new Error('项目与产物必须位于 E:/Codex存储。')
  testDatabaseUrl = process.env.KEI_TEST_DATABASE_URL ?? ''
  if (!testDatabaseUrl) {
    const config = await readFile('E:/Codex存储/KEICurator-data/config/backend.env', 'utf8')
    for (const line of config.replace(/^\uFEFF/, '').split(/\r?\n/)) {
      if (!line.trim() || line.startsWith('#')) continue
      const separator = line.indexOf('=')
      const key = line.slice(0, separator)
      if (separator < 1 || !['KEI_DATABASE_URL', 'KEI_TEST_DATABASE_URL', 'KEI_STORAGE_ROOT'].includes(key)) throw new Error('backend.env 含未约定字段。')
      const value = line.slice(separator + 1)
      if (key === 'KEI_TEST_DATABASE_URL') testDatabaseUrl = value
      if (key.endsWith('DATABASE_URL')) secretValues.push(value)
    }
  }
  secretValues.push(testDatabaseUrl)
  let parsed: URL
  try { parsed = new URL(testDatabaseUrl) }
  catch { throw new Error('测试库连接格式无效，未输出连接值。') }
  if (parsed.protocol !== 'postgresql+psycopg:' || parsed.port !== '55433' || parsed.pathname !== '/kei_curator_test' || !['127.0.0.1', 'localhost', '[::1]'].includes(parsed.hostname)) throw new Error('worker 仅允许本机 55433/kei_curator_test。')
  if (!objects.replaceAll('\\', '/').toLowerCase().startsWith('e:/codex存储/')) throw new Error('测试对象库必须位于 E:/Codex存储。')
  if (parsed.password) secretValues.push(parsed.password, decodeURIComponent(parsed.password))
  await mkdir(evidenceRoot, { recursive: true })
  await mkdir(temporary, { recursive: true })
  evidence = await mkdtemp(path.join(evidenceRoot, 'run-'))
  process.env.TEMP = temporary
  process.env.TMP = temporary
  await save('role-and-scope.json', { role: 'GPT/Codex developer browser self-check', database: 'kei_curator_test', storage: objects, review_origin: 'Original fixed-truth fixture automation; not human semantic review or DSH independent acceptance', samples: ['m3-3/semantic-1900.xlsx', 'm3-4/coco-truth.zip', 'm3-4/coco-missing-image.zip'] })
})

test.afterEach(async ({ page }, testInfo) => {
  if (!evidence) return
  const label = testInfo.title.includes('XLSX') ? 'xlsx' : 'coco'
  await page.screenshot({ path: path.join(evidence, `${label}-final-${testInfo.status}.png`), fullPage: true })
  await save(`${label}-result.json`, { title: testInfo.title, status: testInfo.status, expected_status: testInfo.expectedStatus, errors: testInfo.errors.map(error => sanitize(error.message || 'unknown error')) })
})

async function apiJson<T>(request: APIRequestContext, method: 'GET' | 'POST' | 'PATCH', url: string, expected: number, data?: unknown): Promise<T> {
  const response = await request.fetch(url, { method, data, headers: method === 'POST' ? { 'Idempotency-Key': randomUUID() } : {} })
  expect(response.status(), `${method} ${url}`).toBe(expected)
  return response.json()
}

async function originalSample(stage: string, filename: string) {
  const truth: { files: { path: string; sha256: string; bytes: number }[]; license: string } = JSON.parse(await readFile(path.join(sampleRoot, stage, 'truth.json'), 'utf8'))
  const expected = truth.files.find(item => item.path === filename)
  expect(expected, 'sample must already have a fixed truth record').toBeDefined()
  const data = await readFile(path.join(sampleRoot, stage, filename))
  expect(sha256(data)).toBe(expected?.sha256)
  expect(data.length).toBe(expected?.bytes)
  await save(`input-${filename}.json`, { stage, filename, sha256: sha256(data), bytes: data.length, license: truth.license })
  return data
}

async function fixture(request: APIRequestContext, name: string, kind: 'table' | 'image', sample: Buffer, filename: string) {
  const source = await apiJson<Source>(request, 'POST', '/api/v1/sources', 201, { name: `M3.5浏览器原创来源-${randomUUID()}`, license_name: 'CC0-1.0', approved_for_use: true, usage_notes: '仅原创样本已知真值开发自检，不代表真实用户语义核验。' })
  const asset = await apiJson<Asset>(request, 'POST', '/api/v1/assets', 201, { source_id: source.id, name, kind })
  const version = await importVersion(request, asset, sample, filename)
  return { source, asset, version }
}

async function importVersion(request: APIRequestContext, asset: Asset, content: Buffer, filename: string) {
  const response = await request.post(`/api/v1/assets/${asset.id}/versions?filename=${encodeURIComponent(filename)}`, { headers: { 'Content-Type': 'application/octet-stream', 'Idempotency-Key': randomUUID() }, data: content })
  expect(response.status()).toBe(201)
  const version: Version = await response.json()
  expect(version.status).toBe('quarantined')
  expect(version.download_allowed).toBe(false)
  expect((await request.get(`/api/v1/versions/${version.id}/download`)).status()).toBe(409)
  return version
}

async function worker(runId: string, label: string) {
  const environment = { ...process.env, KEI_DATABASE_URL: testDatabaseUrl, KEI_STORAGE_ROOT: objects, PYTHONPATH: path.join(project, 'backend/src'), PYTHONDONTWRITEBYTECODE: '1', PYTHONUTF8: '1', TEMP: temporary, TMP: temporary }
  const isolatedWorker = process.env.KEI_E2E_PROCESSING_WORKER
  const entry = isolatedWorker ? [isolatedWorker] : ['-m', 'kei.processing.worker']
  try {
    const result = await execute(path.join(project, 'backend/.venv/Scripts/python.exe'), [...entry, 'run', runId], { cwd: path.join(project, 'backend'), env: environment, windowsHide: true, timeout: 120_000, maxBuffer: 4 * 1024 * 1024, encoding: 'utf8' })
    await writeFile(path.join(evidence, `${label}-worker.log`), sanitize(result.stdout + result.stderr), 'utf8')
  } catch (error) {
    const message = error instanceof Error ? error.message : 'worker failed'
    const output = error && typeof error === 'object' && 'stdout' in error ? String(error.stdout) : ''
    const stderr = error && typeof error === 'object' && 'stderr' in error ? String(error.stderr) : ''
    await writeFile(path.join(evidence, `${label}-worker.log`), sanitize(message + '\n' + output + stderr), 'utf8')
    throw new Error(`${label}: worker失败；非敏感日志见M3.5浏览器证据。`)
  }
}

async function completed(request: APIRequestContext, runId: string, label: string) {
  await worker(runId, label)
  const run = await apiJson<Run>(request, 'GET', `/api/v1/processing-runs/${runId}`, 200)
  expect(run.status).toBe('succeeded')
  expect(run.attempts).toHaveLength(1)
  await save(`${label}-run.json`, run)
  return { run, attempt: run.attempts[0] }
}

async function selectInput(page: Page, asset: Asset, version: Version) {
  await page.goto('/portal/quality')
  await expect(page.getByRole('heading', { name: '加工与质量', exact: true })).toBeVisible()
  await openContext(page)
  await page.getByRole('searchbox', { name: '搜索加工资产', exact: true }).fill(asset.name)
  await page.getByRole('button', { name: '搜索资产', exact: true }).click()
  const assets = page.getByRole('combobox', { name: '选择加工资产', exact: true, includeHidden: true })
  await expect(assets.locator('option')).toHaveCount(1)
  await expect(assets).toHaveValue(asset.id)
  await openContext(page)
  await page.getByRole('combobox', { name: '固定输入版本', exact: true }).selectOption(version.id)
  await openContext(page)
}

async function openContext(page: Page) {
  const context = page.locator('details.processing-context')
  if (!(await context.evaluate(node => node instanceof HTMLDetailsElement && node.open))) await context.locator('> summary').click()
}

async function openTask(page: Page, run: Run) {
  await openContext(page)
  const trigger = page.getByRole('combobox', { name: '加工任务', exact: true })
  await expect(trigger).toBeVisible()
  await trigger.selectOption(run.id)
  const dialog = page.getByRole('region', { name: `加工任务 ${run.id}`, exact: true })
  await expect(dialog).toBeVisible()
  return { trigger, dialog }
}

async function showHistory(page: Page) {
  const history = page.locator('.processing-release-history')
  if (!(await history.evaluate(element => (element as HTMLDetailsElement).open))) await history.locator('> summary').click()
}
async function form(page: Page, panel: Locator, artifact: Artifact, location: string, note: string) {
  await panel.getByRole('tab', { name: '核对与发布', exact: true }).click()
  await panel.getByRole('button', { name: '填写核对记录', exact: true }).click()
  const dialog = page.getByRole('dialog', { name: '填写核对记录', exact: true })
  await dialog.getByLabel('核对人（本机填写）', { exact: true }).fill(reviewer)
  await dialog.getByRole('combobox', { name: '核对产物', exact: true }).selectOption(artifact.id)
  await dialog.getByLabel('核对位置与范围', { exact: true }).fill(location)
  await dialog.getByLabel('核对范围说明', { exact: true }).fill(note)
  await dialog.getByLabel('核对说明', { exact: true }).fill('原创固定真值自动化开发自检；仅核对列明范围和已知限制，不冒称真实人类语义验收。')
  return dialog
}

async function artifactJson<T>(request: APIRequestContext, artifact: Artifact): Promise<T> {
  const response = await request.get(`/api/v1/processing-artifacts/${artifact.id}/review-content`)
  expect(response.status()).toBe(200)
  const data = await response.body()
  expect(sha256(data)).toBe(artifact.content_sha256)
  expect(response.headers()['x-content-sha256']).toBe(artifact.content_sha256)
  return JSON.parse(data.toString('utf8'))
}

test('XLSX真实UI入队、定位核对、固定ZIP获取、许可与503恢复、窄屏键盘和撤回历史', async ({ page, request }, testInfo) => {
  testInfo.annotations.push({ type: 'developer-self-check', description: '核对记录为原创样本真值自动化生成，不是人类语义验收或DSH独立验收。' })
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  const sample = await originalSample('m3-3', 'semantic-1900.xlsx')
  const data = await fixture(request, `M35-XLSX-浏览器-${randomUUID()}`, 'table', sample, 'semantic-1900.xlsx')
  await selectInput(page, data.asset, data.version)
  await page.getByRole('button', { name: '新建加工', exact: true }).click()
  const create = page.getByRole('dialog', { name: '新建加工', exact: true })
  await expect(create).toContainText('xlsx-semantic')
  const created = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith(`/api/v1/versions/${data.version.id}/processing-runs`))
  await create.getByRole('button', { name: '加入加工队列', exact: true }).click()
  const queuedResponse = await created
  expect(queuedResponse.status()).toBe(201)
  const queued: Run = await queuedResponse.json()
  expect(queued.status).toBe('queued')
  await expect(create).not.toBeVisible()
  const queuedDialog = page.getByRole('region', { name: `加工任务 ${queued.id}`, exact: true })
  await expect(queuedDialog).toContainText('已加入队列，等待本机执行')

  const { run, attempt } = await completed(request, queued.id, 'xlsx-ui')
  const workbookArtifact = attempt.artifacts.find(item => item.name === 'workbook.json')
  if (!workbookArtifact) throw new Error('真实XLSX产物缺workbook.json。')
  const workbook = await artifactJson<{ sheets: { name: string; cells: { address: string; raw: JsonObject; cached: { status: string; decoded: unknown } }[] }[] }>(request, workbookArtifact)
  const cells = workbook.sheets.find(sheet => sheet.name === 'Semantics')?.cells
  expect(cells?.find(cell => cell.address === 'A11')?.raw.formula).toBe('SUM(1,2)')
  expect(cells?.find(cell => cell.address === 'A11')?.cached.decoded).toEqual({ kind: 'integer', value: '3' })
  expect(cells?.find(cell => cell.address === 'A13')?.cached.status).toBe('missing')
  await openContext(page)
  await page.getByRole('button', { name: '刷新加工记录', exact: true }).click()
  const { trigger, dialog } = await openTask(page, run)
  await dialog.getByRole('tab', { name: '问题与定位', exact: true }).click()
  await expect(dialog).toContainText('missing_formula_cache')
  await expect(dialog).toContainText('Semantics')
  await expect(dialog).toContainText('A13')
  await dialog.getByRole('tab', { name: '输入与配置', exact: true }).click()
  await expect(dialog).toContainText(run.input_sha256)
  await expect(dialog).toContainText(run.config_sha256)
  await dialog.getByRole('tab', { name: '产物与血缘', exact: true }).click()
  await dialog.getByRole('combobox', { name: '当前产物', exact: true }).selectOption(workbookArtifact.id)
  await expect(dialog).toContainText('table-quality.json')
  await expect(dialog).toContainText(workbookArtifact.content_sha256)
  await dialog.getByRole('button', { name: '读取核对证据 workbook.json', exact: true }).click()
  const textPreview = dialog.locator('pre').filter({ hasText: 'm3-xlsx-workbook-1' })
  await expect(textPreview).toBeVisible()
  await expect(textPreview).toContainText('SUM(1,2)')
  await expect(textPreview.locator('script, img')).toHaveCount(0)
  await dialog.getByRole('button', { name: '关闭核对证据', exact: true }).click()
  const xlsxRange = 'Semantics!A1:A16；重点核对A11公式与已有缓存，以及A13缺缓存。'
  const editor = await form(page, dialog, workbookArtifact, xlsxRange, '原创Semantics!A11公式/已有缓存为SUM(1,2)/3，A13缺缓存不补值；单位/期间和未解释对象按已声明局限交付。')
  await expect(editor.getByRole('button', { name: '通过全部必需项', exact: true })).toBeDisabled()
  await editor.getByRole('button', { name: '返回对照', exact: true }).click()
  const checks = dialog.getByRole('checkbox')
  expect(await checks.count()).toBeGreaterThan(0)
  for (const checkbox of await checks.all()) await checkbox.check()
  await dialog.getByRole('button', { name: '填写核对记录', exact: true }).click()
  const reviewResponse = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith(`/api/v1/processing-attempts/${attempt.id}/reviews`))
  await editor.getByRole('button', { name: '通过全部必需项', exact: true }).click()
  const approvedResponse = await reviewResponse
  expect(approvedResponse.status()).toBe(201)
  const approvedReview: Review = await approvedResponse.json()
  expect(approvedReview.scope[0].artifact_id).toBe(workbookArtifact.id)
  expect(approvedReview.scope[0].locator).toEqual({ description: xlsxRange })
  await expect(dialog.getByRole('status')).toContainText('核对通过已记录')
  await dialog.getByRole('button', { name: '核对发布清单', exact: true }).click()
  const publish = page.getByRole('dialog', { name: '固定派生发布清单', exact: true })
  await expect(publish).toContainText('workbook.json')
  await expect(publish).toContainText('table-quality.json')
  await expect(publish).toContainText(workbookArtifact.content_sha256)
  const releaseResponse = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith(`/api/v1/processing-attempts/${attempt.id}/publish`))
  await publish.getByRole('button', { name: '确认发布派生结果', exact: true }).click()
  const actualRelease = await releaseResponse
  expect(actualRelease.status()).toBe(201)
  const release: Release = await actualRelease.json()
  await expect(publish).not.toBeVisible()
  await expect(dialog.getByRole('status')).toContainText('派生结果已发布')
  await expect(dialog).toBeVisible()
  await showHistory(page)
  await openContext(page)
  await trigger.focus()
  await expect(trigger).toBeFocused()
  const getZip = page.getByRole('button', { name: `获取派生包 ${release.id}`, exact: true })
  await expect(getZip).toBeEnabled()
  const [download, downloadedResponse] = await Promise.all([
    page.waitForEvent('download', { timeout: 15_000 }),
    page.waitForResponse(response => response.url().endsWith(`/api/v1/derived-releases/${release.id}/download`), { timeout: 15_000 }).then(async response => {
      const headers = response.headers()
      await save('xlsx-browser-download-response.json', { status: response.status(), headers: Object.fromEntries(Object.entries(headers).filter(([name]) => ['content-type', 'content-length', 'content-disposition', 'x-content-sha256', 'x-content-type-options'].includes(name))) })
      return response
    }),
    getZip.click(),
  ])
  expect(downloadedResponse.status()).toBe(200)
  expect(downloadedResponse.headers()['x-content-sha256']).toBe(release.zip_sha256)
  const zipPath = path.join(evidence, 'xlsx-ui-derived.zip')
  await download.saveAs(zipPath)
  const zip = await readFile(zipPath)
  expect(sha256(zip)).toBe(release.zip_sha256)
  expect(zip.length).toBe(release.zip_byte_size)
  await save('xlsx-ui-release.json', release)
  await testInfo.attach('真实浏览器派生ZIP', { path: zipPath, contentType: 'application/zip' })
  await page.screenshot({ path: path.join(evidence, 'xlsx-published-desktop.png'), fullPage: true })

  await trigger.focus()
  await expect(dialog).toBeVisible()
  await dialog.getByRole('tab', { name: '核对与发布', exact: true }).click()
  const stateUrl = `**/api/v1/processing-runs/${run.id}/release-state`
  await page.route(stateUrl, route => route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ detail: 'M3.5自检：证据读取服务暂不可用。' }) }))
  await dialog.getByRole('button', { name: '刷新任务状态', exact: true }).click()
  await expect(dialog).toContainText('M3.5自检：证据读取服务暂不可用。')
  await expect(dialog.getByText('自动门禁暂未读取', { exact: true })).toBeVisible()
  await page.unroute(stateUrl)
  await dialog.getByRole('button', { name: '刷新任务状态', exact: true }).click()
  await expect(dialog).toContainText('已发布固定清单，人工核对决定已冻结。')
  await expect(dialog).toBeVisible()
  await showHistory(page)
  await apiJson(request, 'PATCH', `/api/v1/sources/${data.source.id}/approval`, 200, { approved_for_use: false })
  await page.getByRole('button', { name: '刷新派生历史', exact: true }).click()
  await expect(page.getByText('当前获取受限', { exact: true })).toBeVisible()
  await expect(getZip).toBeDisabled()
  expect((await request.get(`/api/v1/derived-releases/${release.id}/download`)).status()).toBe(409)
  expect((await request.get(`/api/v1/processing-artifacts/${workbookArtifact.id}/review-content`)).status()).toBe(409)
  const revoked = await apiJson<Release[]>(request, 'GET', `/api/v1/assets/${data.asset.id}/derived-releases`, 200)
  expect(revoked.find(item => item.id === release.id)?.download_allowed).toBe(false)
  await apiJson(request, 'PATCH', `/api/v1/sources/${data.source.id}/approval`, 200, { approved_for_use: true, license_name: 'CC0-1.0' })
  await page.getByRole('button', { name: '刷新派生历史', exact: true }).click()
  await expect(getZip).toBeEnabled()
  await page.setViewportSize({ width: 390, height: 844 })
  await trigger.focus()
  await expect(dialog).toBeVisible()
  await dialog.getByRole('radio', { name: '核对项', exact: true }).click()
  await expect(dialog.getByRole('radio', { name: '核对项', exact: true })).toBeChecked()
  await expect(dialog.getByRole('tab', { name: '核对与发布', exact: true })).toBeVisible()
  expect(await page.locator('body').evaluate(body => body.scrollWidth <= window.innerWidth)).toBe(true)
  await page.screenshot({ path: path.join(evidence, 'xlsx-review-mobile.png'), fullPage: true })
  await expect(dialog).toBeVisible()
  await showHistory(page)
  await trigger.focus()
  await expect(trigger).toBeFocused()
  await page.getByRole('button', { name: `撤回派生发布 ${release.id}`, exact: true }).click()
  const reason = 'M3.5浏览器开发自检：保留原始核对范围，永久停止本派生版本交付。'
  const withdraw = page.getByRole('dialog', { name: '撤回派生发布', exact: true })
  await withdraw.getByLabel('撤回原因', { exact: true }).fill(reason)
  await withdraw.getByRole('button', { name: '确认撤回派生发布', exact: true }).click()
  await expect(page.getByRole('status').filter({ hasText: '派生发布已撤回' })).toBeVisible()
  await expect(getZip).toBeDisabled()
  await dialog.getByText('发布状态与固定证据', { exact: true }).click()
  await expect(dialog.getByText(reason, { exact: false })).toBeVisible()
  const history = await apiJson<Release[]>(request, 'GET', `/api/v1/assets/${data.asset.id}/derived-releases`, 200)
  expect(history.find(item => item.id === release.id)?.withdrawal_reason).toBe(reason)
  expect((await request.get(`/api/v1/derived-releases/${release.id}/download`)).status()).toBe(409)
  expect((await request.get(`/api/v1/versions/${data.version.id}/download`)).status()).toBe(409)
  expect(errors).toEqual([])
})

test('COCO真实缺图硬失败不可批准、可以记录驳回，坏新版本不遮盖旧固定发布', async ({ page, request }, testInfo) => {
  testInfo.annotations.push({ type: 'developer-self-check', description: '合法旧版只作为负向浏览器场景前置；核对记录来自原创固定真值自动化。' })
  const good = await originalSample('m3-4', 'coco-truth.zip')
  const bad = await originalSample('m3-4', 'coco-missing-image.zip')
  const truth: { cases: { name: string; config: unknown }[] } = JSON.parse(await readFile(path.join(sampleRoot, 'm3-4/truth.json'), 'utf8'))
  const config = truth.cases.find(item => item.name === 'coco-truth')?.config
  expect(config).toBeDefined()
  const data = await fixture(request, `M35-COCO-缺图-${randomUUID()}`, 'image', good, 'coco-truth.zip')
  const queued = await apiJson<Run>(request, 'POST', `/api/v1/versions/${data.version.id}/processing-runs`, 201, { processor_name: 'detection-package', config })
  const prior = await completed(request, queued.id, 'coco-prior')
  const priorState = await apiJson<ReleaseState>(request, 'GET', `/api/v1/processing-runs/${prior.run.id}/release-state`, 200)
  const state = priorState.attempts[0]
  expect(state.automatic_status).toBe('passed')
  const artifact = prior.attempt.artifacts.find(item => item.name === 'detection-dataset.json')
  if (!artifact) throw new Error('合法COCO缺结构产物。')
  const dataset = await artifactJson<{ splits: { name: string; annotations: { image_path: string; normalized: { xyxy: number[] }; source: JsonObject }[] }[] }>(request, artifact)
  const annotation = dataset.splits.find(item => item.name === 'train')?.annotations[0]
  expect(annotation?.image_path).toBe('images/train/scene.png')
  expect(annotation?.normalized.xyxy).toEqual([8, 8, 40, 32])
  const review = await apiJson<Review>(request, 'POST', `/api/v1/processing-attempts/${prior.attempt.id}/reviews`, 201, { expected_evidence_sha256: state.evidence_sha256, decision: 'approved', reviewer, scope: [{ artifact_id: artifact.id, locator: { split: 'train', image: annotation?.image_path, source: annotation?.source, xyxy: annotation?.normalized.xyxy }, note: '原创scene第一框固定真值[8,8,40,32]；只作为负向用例旧发布准备，不代表真实用户语义核验。' }], confirmed_items: state.requirements.map(item => item.id), note: '开发自检自动准备：已知真值合成样本保真读取证据，不含原件图片。' })
  const release = await apiJson<Release>(request, 'POST', `/api/v1/processing-attempts/${prior.attempt.id}/publish`, 201, { review_id: review.id, expected_evidence_sha256: state.evidence_sha256 })
  const version = await importVersion(request, data.asset, bad, 'coco-missing-image.zip')
  const badQueued = await apiJson<Run>(request, 'POST', `/api/v1/versions/${version.id}/processing-runs`, 201, { processor_name: 'detection-package', config })
  const current = await completed(request, badQueued.id, 'coco-missing-image')
  const report = current.attempt.artifacts.find(item => item.name === 'annotation-quality.json')
  if (!report) throw new Error('硬失败缺诊断报告。')
  const quality = await artifactJson<{ validation_status: string; issues: { code: string; location: JsonObject }[] }>(request, report)
  expect(quality.validation_status).toBe('failed')
  const issue = quality.issues.find(item => item.code === 'image.missing')
  expect(issue).toBeDefined()
  await selectInput(page, data.asset, version)
  const { dialog } = await openTask(page, current.run)
  await dialog.getByRole('tab', { name: '问题与定位', exact: true }).click()
  await expect(dialog).toContainText('image.missing')
  await expect(dialog).toContainText('images/train/')
  const imageRange = 'train分组，images/train/scene.png图片范围；缺失图片，仅按原报告定位记录驳回。'
  const editor = await form(page, dialog, report, imageRange, '真实COCO缺图片，按原报告位置记录驳回；不得用人工决定覆盖缺图错误。')
  await expect(editor.getByRole('button', { name: '通过全部必需项', exact: true })).toBeDisabled()
  const rejected = page.waitForResponse(response => response.request().method() === 'POST' && response.url().endsWith(`/api/v1/processing-attempts/${current.attempt.id}/reviews`))
  await editor.getByRole('button', { name: '驳回本次范围', exact: true }).click()
  const rejectedResponse = await rejected
  expect(rejectedResponse.status()).toBe(201)
  const rejectedReview: Review = await rejectedResponse.json()
  expect(rejectedReview.scope[0].artifact_id).toBe(report.id)
  expect(rejectedReview.scope[0].locator).toEqual({ description: imageRange })
  await expect(dialog.getByRole('status')).toContainText('驳回决定已记录')
  await expect(dialog.getByRole('button', { name: '核对发布清单', exact: true })).toHaveCount(0)
  await page.screenshot({ path: path.join(evidence, 'coco-hard-failed-rejected.png'), fullPage: true })
  await expect(dialog).toBeVisible()
  await showHistory(page)
  const previous = page.getByRole('button', { name: `获取派生包 ${release.id}`, exact: true })
  await expect(previous).toBeEnabled()
  const history = await apiJson<Release[]>(request, 'GET', `/api/v1/assets/${data.asset.id}/derived-releases`, 200)
  expect(history).toHaveLength(1)
  expect(history[0].id).toBe(release.id)
  expect(history[0].download_allowed).toBe(true)
  const old = await request.get(`/api/v1/derived-releases/${release.id}/download`)
  expect(old.status()).toBe(200)
  expect(sha256(await old.body())).toBe(release.zip_sha256)
  await page.getByRole('link', { name: '查看发布任务', exact: true }).click()
  const fixed = page.getByRole('region', { name: `加工任务 ${prior.run.id}`, exact: true })
  await expect(fixed.getByRole('heading', { name: 'coco-truth.zip', exact: true })).toBeVisible()
  await openContext(page)
  await expect(fixed.getByRole('combobox', { name: '当前运行尝试', exact: true })).toHaveValue(prior.attempt.id)
  await save('coco-negative-history.json', { prior_release: release, newer_input: version.id, failed_quality_attempt: current.attempt.id, current_releases: history })
})

