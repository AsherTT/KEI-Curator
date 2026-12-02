import type { components } from './generated/schema'

type Schemas = components['schemas']
export type SourceRead = Schemas['SourceRead']
export type SourceInput = Schemas['SourceInput']
export type SourceApproval = Schemas['SourceApproval']
export type AssetRead = Schemas['AssetRead']
export type AssetInput = Schemas['AssetInput']
export type VersionRead = Schemas['VersionRead']
export type PublicationEventRead = Schemas['PublicationEventRead']
export type ProcessingRequest = Schemas['ProcessingRequest']
export type ProcessingRunRead = Schemas['ProcessingRunRead']
export type ProcessingAttemptRead = Schemas['ProcessingAttemptRead']
export type ProcessingArtifactRead = Schemas['ProcessingArtifactRead']
export type PdfConfig = Schemas['PdfConfig']
export type XlsxConfig = Schemas['XlsxConfig']
export type AnnotationConfig = Schemas['AnnotationConfig']
export type RunReleaseState = Schemas['RunReleaseState']
export type AttemptReleaseState = Schemas['AttemptReleaseState']
export type ReviewRequirement = Schemas['ReviewRequirement']
export type ReviewScope = Schemas['ReviewScope']
export type ReviewRequest = Schemas['ReviewRequest']
export type ReviewRead = Schemas['ReviewRead']
export type ReviewTodo = Schemas['ReviewTodo']
export type PublishRequest = Schemas['PublishRequest']
export type ReleaseRead = Schemas['ReleaseRead']
export type CatalogItem = Schemas['AssetSummary']
export type CatalogPage = Schemas['AssetPage']
export type Subscription = Schemas['SubscriptionRead']
export type SubscriptionCreate = Schemas['SubscriptionCreate']
export type SubscriptionCheck = Schemas['SubscriptionCheckRead']
export type Acquisition = Schemas['AcquisitionRead']
export type AcquisitionSummary = Schemas['AcquisitionSummary']
export type SubscriptionOptions = Schemas['SubscriptionOptionsRead']
export type CitationRead = Schemas['CitationRead']
export type DocumentSearch = Schemas['DocumentSearch']
export type IndexBuild = Schemas['IndexBuild']
export type PublishedTable = Schemas['PublishedTable']
export type TableQuery = Schemas['TableQuery']
export type TableFilter = Schemas['TableFilter']
export type TableResult = Schemas['TableResult']
export type TableCell = Schemas['TableCell']
export type PublishedDataset = Schemas['PublishedDataset']
export type DatasetMember = Schemas['DatasetMember']
export type DatasetFilter = Schemas['DatasetFilter']
export type DatasetQuery = Schemas['DatasetQuery']
export type DatasetDelivery = Schemas['DatasetDelivery']
export type DatasetResult = Schemas['DatasetResult']
export type CuratorRequest = Schemas['CuratorRequest']
export type CuratorTask = Schemas['CuratorTask']
export type CuratorEvidence = NonNullable<Schemas['CuratorResult']['evidence']>[number]
export type DataNeed = Schemas['DataNeed']
export type CuratorTurn = Schemas['CuratorTurn']
export type InvestigationCandidate = Schemas['InvestigationCandidate']
export type InvestigationResult = Schemas['InvestigationResult']
export type CuratorAdmitRequest = Schemas['CuratorAdmitRequest']
export type CuratorAcquireRequest = Schemas['CuratorAcquireRequest']
export type AcquisitionProgress = Schemas['AcquisitionProgress']
export type AcquisitionPhase = AcquisitionProgress['phase']
export type CatalogFilters = {
  q?: string
  kind?: AssetRead['kind']
  status?: VersionRead['status'] | 'empty'
  asset_id?: string
  source_id?: string
  limit?: number
  offset?: number
}

export class ApiError extends Error {
  readonly status: number
  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  if (error instanceof Error && error.name === 'AbortError') return '操作已取消。'
  return '连接失败，请确认服务已启动后重试。'
}

async function checked(response: Response): Promise<Response> {
  if (response.ok) return response
  let detail: unknown
  try { detail = (await response.json() as { detail?: unknown }).detail } catch { /* no JSON */ }
  if (typeof detail === 'string') throw new ApiError(response.status, detail)
  if (Array.isArray(detail)) {
    const messages = detail.map((item: unknown) => item && typeof item === 'object' && 'msg' in item && typeof item.msg === 'string' ? item.msg : '').filter(Boolean)
    throw new ApiError(response.status, `提交的内容不符合要求：${messages.join('；') || '请检查填写内容'}。`)
  }
  throw new ApiError(response.status, `请求未完成（${response.status}），请稍后重试。`)
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await checked(await fetch(`/api/v1${path}`, { cache: 'no-store', ...init }))
  return response.json() as Promise<T>
}

function json(method: string, value: unknown, idempotencyKey?: string): RequestInit {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (idempotencyKey !== undefined) headers['Idempotency-Key'] = idempotencyKey
  return { method, headers, body: JSON.stringify(value) }
}

async function allPages<T>(path: string, signal?: AbortSignal): Promise<T[]> {
  const result: T[] = []
  for (let offset = 0; ; offset += 100) {
    const page = await request<T[]>(`${path}?limit=100&offset=${offset}`, { signal })
    result.push(...page)
    if (page.length < 100) return result
  }
}

async function verifyBlob(blob: Blob, sha256: string, byteSize: number): Promise<Blob> {
  if (blob.size !== byteSize) {
    throw new ApiError(503, '文件信息与版本记录不一致，已停止获取。')
  }
  const digest = await crypto.subtle.digest('SHA-256', await blob.arrayBuffer())
  const hash = Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, '0')).join('')
  if (hash !== sha256) throw new ApiError(503, '文件校验失败，已停止获取。')
  return blob
}

export async function fileBlob(version: VersionRead, signal?: AbortSignal): Promise<Blob> {
  const response = await checked(await fetch(`/api/v1/versions/${version.id}/download`, { cache: 'no-store', signal }))
  if (response.headers.get('X-Content-SHA256') !== version.content_sha256) {
    throw new ApiError(503, '文件信息与版本记录不一致，已停止获取。')
  }
  return verifyBlob(await response.blob(), version.content_sha256, version.byte_size)
}

async function controlledBlob(path: string, sha256: string, byteSize: number, purpose: 'review' | 'release', signal?: AbortSignal): Promise<Blob> {
  const maximumSize = (purpose === 'review' ? 64 : 66) * 1024 ** 2
  if (!Number.isSafeInteger(byteSize) || byteSize < 0 || byteSize > maximumSize || !/^[0-9a-f]{64}$/.test(sha256)) {
    throw new ApiError(503, '文件记录超出允许范围，已停止获取。')
  }
  const response = await checked(await fetch(`/api/v1${path}`, { cache: 'no-store', signal }))
  const contentType = response.headers.get('Content-Type')?.split(';', 1)[0].trim().toLowerCase()
  const contentLength = response.headers.get('Content-Length')
  if (
    response.headers.get('X-Content-SHA256') !== sha256 ||
    response.headers.get('X-Content-Type-Options')?.toLowerCase() !== 'nosniff' ||
    !/^attachment(?:;|$)/i.test(response.headers.get('Content-Disposition') ?? '') ||
    contentType !== (purpose === 'review' ? 'application/octet-stream' : 'application/zip') ||
    (purpose === 'review' && response.headers.get('X-KEI-Content-Purpose') !== 'internal-review') ||
    (contentLength !== null && (!/^\d+$/.test(contentLength) || Number(contentLength) !== byteSize))
  ) {
    await response.body?.cancel()
    throw new ApiError(503, '文件响应与固定记录不一致，已停止获取。')
  }
  const chunks: BlobPart[] = []
  const reader = response.body?.getReader()
  let received = 0
  if (reader) {
    try {
      for (;;) {
        const { done, value } = await reader.read()
        if (done) break
        received += value.byteLength
        if (received > byteSize) {
          await reader.cancel()
          throw new ApiError(503, '文件大小超出固定记录，已停止获取。')
        }
        chunks.push(value)
      }
    } finally {
      reader.releaseLock()
    }
  }
  return verifyBlob(new Blob(chunks, { type: contentType }), sha256, byteSize)
}

function saveBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  anchor.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

const CURATOR_SHA256_QUERY = /^\?sha256=([0-9a-f]{64})$/

export function curatorEvidencePath(task: CuratorTask): { path: string; expectedSha256: string | null } {
  const base = `/api/v1/curator/tasks/${encodeURIComponent(task.id)}/evidence/${encodeURIComponent(task.step_id)}`
  const raw = task.evidence_url ?? base
  if (raw === base) return { path: raw, expectedSha256: null }
  if (!raw.startsWith(base)) throw new ApiError(503, '固定证据下载路径无效，已停止下载。')
  const match = CURATOR_SHA256_QUERY.exec(raw.slice(base.length))
  if (!match) throw new ApiError(503, '固定证据下载路径无效，已停止下载。')
  return { path: raw, expectedSha256: match[1] }
}

export async function curatorEvidenceBlob(task: CuratorTask, signal?: AbortSignal): Promise<Blob> {
  const { path, expectedSha256 } = curatorEvidencePath(task)
  const response = await checked(await fetch(path, { cache: 'no-store', signal }))
  const digest = response.headers.get('X-Content-SHA256') ?? ''
  const length = response.headers.get('Content-Length') ?? ''
  const byteSize = Number(length)
  if (
    !/^[0-9a-f]{64}$/.test(digest) ||
    (expectedSha256 !== null && digest !== expectedSha256) ||
    !/^\d+$/.test(length) || !Number.isSafeInteger(byteSize) || byteSize < 1 ||
    response.headers.get('Content-Type')?.split(';', 1)[0] !== 'application/json' ||
    !/^attachment(?:;|$)/i.test(response.headers.get('Content-Disposition') ?? '')
  ) {
    await response.body?.cancel()
    throw new ApiError(503, '固定证据响应无效，已停止下载。')
  }
  return verifyBlob(await response.blob(), digest, byteSize)
}

export async function downloadCuratorEvidence(task: CuratorTask): Promise<void> {
  saveBlob(await curatorEvidenceBlob(task), `kei-curator-${task.step_id}.json`)
}

export async function downloadCitation(id: string): Promise<void> {
  const response = await checked(await fetch(`/api/v1/knowledge/citations/${encodeURIComponent(id)}/download`, { cache: 'no-store' }))
  const digest = response.headers.get('X-Content-SHA256') ?? ''
  const length = response.headers.get('Content-Length') ?? ''
  const byteSize = Number(length)
  if (
    !/^[0-9a-f]{64}$/.test(digest) || !/^\d+$/.test(length) || byteSize < 1 || byteSize > 64 * 1024 ||
    response.headers.get('Content-Type')?.split(';', 1)[0] !== 'application/json' ||
    !/^attachment(?:;|$)/i.test(response.headers.get('Content-Disposition') ?? '')
  ) {
    await response.body?.cancel()
    throw new ApiError(503, '引用清单响应无效，已停止下载。')
  }
  saveBlob(await verifyBlob(await response.blob(), digest, byteSize), `kei-citation-${id}.json`)
}

export async function downloadTable(target: string, query: TableQuery, format: 'csv' | 'json'): Promise<void> {
  const path = `/api/v1/knowledge/tables/${encodeURIComponent(target)}/download?format=${format}`
  const response = await checked(await fetch(path, { cache: 'no-store', ...json('POST', query) }))
  const digest = response.headers.get('X-Content-SHA256') ?? ''
  const length = response.headers.get('Content-Length') ?? ''
  const byteSize = Number(length)
  const media = format === 'csv' ? 'text/csv' : 'application/json'
  if (
    !/^[0-9a-f]{64}$/.test(digest) || !/^\d+$/.test(length) || !Number.isSafeInteger(byteSize) || byteSize < 1 ||
    response.headers.get('Content-Type')?.split(';', 1)[0] !== media ||
    !/^attachment(?:;|$)/i.test(response.headers.get('Content-Disposition') ?? '')
  ) {
    await response.body?.cancel()
    throw new ApiError(503, '表格交付响应无效，已停止下载。')
  }
  saveBlob(await verifyBlob(await response.blob(), digest, byteSize), `kei-table-${target}.${format}`)
}

export function datasetMemberUrl(target: string, member: string): string {
  return `/api/v1/knowledge/datasets/${encodeURIComponent(target)}/members/${encodeURIComponent(member)}`
}

export async function downloadDatasetMember(target: string, member: DatasetMember): Promise<void> {
  const response = await checked(await fetch(datasetMemberUrl(target, member.id) + '?download=true', { cache: 'no-store' }))
  const media = response.headers.get('Content-Type')?.split(';', 1)[0]
  if (
    response.headers.get('X-Content-SHA256') !== member.content_sha256 ||
    response.headers.get('Content-Length') !== String(member.byte_size) ||
    !/^attachment(?:;|$)/i.test(response.headers.get('Content-Disposition') ?? '') ||
    (media !== 'image/png' && media !== 'image/jpeg')
  ) {
    await response.body?.cancel()
    throw new ApiError(503, '图片响应与发布记录不一致，已停止下载。')
  }
  const filename = member.path.split('/').at(-1) || `kei-image-${member.id}`
  saveBlob(await verifyBlob(await response.blob(), member.content_sha256, member.byte_size), filename)
}

export async function downloadDataset(target: string, selection: DatasetDelivery): Promise<void> {
  const path = `/api/v1/knowledge/datasets/${encodeURIComponent(target)}/download`
  const response = await checked(await fetch(path, { cache: 'no-store', ...json('POST', selection) }))
  const digest = response.headers.get('X-Content-SHA256') ?? ''
  const length = response.headers.get('Content-Length') ?? ''
  const byteSize = Number(length)
  if (
    !/^[0-9a-f]{64}$/.test(digest) || !/^\d+$/.test(length) || byteSize < 1 || byteSize > 66 * 1024 ** 2 ||
    response.headers.get('Content-Type')?.split(';', 1)[0] !== 'application/json' ||
    !/^attachment(?:;|$)/i.test(response.headers.get('Content-Disposition') ?? '')
  ) {
    await response.body?.cancel()
    throw new ApiError(503, '数据集清单响应无效，已停止下载。')
  }
  saveBlob(await verifyBlob(await response.blob(), digest, byteSize), `kei-dataset-${target}.json`)
}

export const api = {
  openCuratorSession: async () => { await checked(await fetch('/api/v1/curator/session', { method: 'POST', cache: 'no-store' })) },
  requestData: (body: CuratorRequest) => request<CuratorTask>('/curator/tasks', json('POST', body)),
  getDataTask: (id: string, signal?: AbortSignal) => request<CuratorTask>(`/curator/tasks/${encodeURIComponent(id)}`, { signal }),
  admitDataSource: (id: string, body: CuratorAdmitRequest) =>
    request<CuratorTask>(`/curator/tasks/${encodeURIComponent(id)}/admit`, json('POST', body)),
  submitDataAcquisition: (id: string, body: CuratorAcquireRequest) =>
    request<CuratorTask>(`/curator/tasks/${encodeURIComponent(id)}/acquire`, json('POST', body)),
  cancelDataTask: (task: CuratorTask) => request<CuratorTask>(`/curator/tasks/${encodeURIComponent(task.id)}/cancel/${encodeURIComponent(task.step_id)}`, { method: 'POST' }),
  publishedTables: (signal?: AbortSignal) => request<PublishedTable[]>('/knowledge/tables', { signal }),
  tableQuery: (target: string, query: TableQuery, signal?: AbortSignal) =>
    request<TableResult>(`/knowledge/tables/${encodeURIComponent(target)}/query`, { ...json('POST', query), signal }),
  publishedDatasets: (signal?: AbortSignal) => request<PublishedDataset[]>('/knowledge/datasets', { signal }),
  datasetQuery: (target: string, query: DatasetQuery, signal?: AbortSignal) =>
    request<DatasetResult>(`/knowledge/datasets/${encodeURIComponent(target)}/query`, { ...json('POST', query), signal }),
  catalog(filters: CatalogFilters, signal?: AbortSignal): Promise<CatalogPage> {
    const params = new URLSearchParams()
    for (const [key, value] of Object.entries(filters)) if (value !== undefined && value !== '') params.set(key, String(value))
    return request(`/catalog/assets?${params}`, { signal })
  },
  sources: () => allPages<SourceRead>('/sources'),
  searchDocuments: (q: string, signal?: AbortSignal) =>
    request<DocumentSearch>(`/knowledge/documents?${new URLSearchParams({ q })}`, { signal }),
  citation: (id: string, signal?: AbortSignal) =>
    request<CitationRead>(`/knowledge/citations/${encodeURIComponent(id)}`, { signal }),
  rebuildDocumentIndex: () => request<IndexBuild>('/knowledge/index/rebuild', { method: 'POST' }),
  createSource: (input: SourceInput) => request<SourceRead>('/sources', json('POST', input)),
  updateApproval: (id: string, input: SourceApproval) => request<SourceRead>(`/sources/${id}/approval`, json('PATCH', input)),
  subscriptionOptions: (signal?: AbortSignal) => request<SubscriptionOptions>('/subscriptions/options', { signal }),
  subscriptions: (offset: number, limit: number, signal?: AbortSignal) => request<Subscription[]>(`/subscriptions?limit=${limit}&offset=${offset}`, { signal }),
  subscription: (id: string, signal?: AbortSignal) => request<Subscription>(`/subscriptions/${encodeURIComponent(id)}`, { signal }),
  createSubscription: (input: SubscriptionCreate, key: string) => request<Subscription>('/subscriptions', json('POST', input, key)),
  updateSubscription: (id: string, enabled: boolean) => request<Subscription>(`/subscriptions/${encodeURIComponent(id)}`, json('PATCH', { enabled })),
  checks: (id: string, offset: number, limit: number, signal?: AbortSignal) =>
    request<SubscriptionCheck[]>(`/subscriptions/${encodeURIComponent(id)}/checks?limit=${limit}&offset=${offset}`, { signal }),
  requestCheck: (id: string, key: string) => request<SubscriptionCheck>(`/subscriptions/${encodeURIComponent(id)}/checks`, json('POST', {}, key)),
  retryCheck: (id: string) => request<SubscriptionCheck>(`/subscription-checks/${encodeURIComponent(id)}/retry`, { method: 'POST' }),
  acquisitions(offset: number, limit: number, subscriptionId?: string, signal?: AbortSignal) {
    const params = new URLSearchParams({ offset: String(offset), limit: String(limit) })
    if (subscriptionId) params.set('subscription_id', subscriptionId)
    return request<AcquisitionSummary[]>(`/acquisition-tasks?${params}`, { signal })
  },
  recoverableAcquisitions: (limit: number, signal?: AbortSignal) =>
    request<AcquisitionSummary[]>('/acquisition-tasks?' + new URLSearchParams({ limit: String(limit), needs_recovery: 'true' }), { signal }),
  pendingReviews: (limit: number, signal?: AbortSignal) =>
    request<ReviewTodo[]>('/processing-reviews/pending?' + new URLSearchParams({ limit: String(limit) }), { signal }),
  acquisition: (id: string, signal?: AbortSignal) => request<Acquisition>(`/acquisition-tasks/${encodeURIComponent(id)}`, { signal }),
  requestAcquisition: (id: string) => request<Acquisition>(`/acquisition-tasks/${encodeURIComponent(id)}/acquire`, { method: 'POST' }),
  version: (id: string, signal?: AbortSignal) => request<VersionRead>(`/versions/${encodeURIComponent(id)}`, { signal }),
  createAsset: (input: AssetInput) => request<AssetRead>('/assets', json('POST', input)),
  versions: (id: string) => allPages<VersionRead>(`/assets/${id}/versions`),
  publicationHistory: (id: string) => request<PublicationEventRead[]>(`/versions/${id}/publication-history`),
  importVersion(id: string, file: File, metadata: { upstream_version?: string; source_published_at?: string }, idempotencyKey: string) {
    const params = new URLSearchParams({ filename: file.name })
    for (const [key, value] of Object.entries(metadata)) if (value !== undefined && value !== '') params.set(key, value)
    return request<VersionRead>(`/assets/${id}/versions?${params}`, {
      method: 'POST', headers: { 'Content-Type': 'application/octet-stream', 'Idempotency-Key': idempotencyKey }, body: file,
    })
  },
  publish: (id: string) => request<VersionRead>(`/versions/${id}/publish`, { method: 'POST' }),
  withdraw: (id: string, reason: string) => request<VersionRead>(`/versions/${id}/withdraw`, json('POST', { reason })),
  processingRuns: (versionId: string, signal?: AbortSignal) => allPages<ProcessingRunRead>(`/versions/${versionId}/processing-runs`, signal),
  createProcessing: (versionId: string, input: ProcessingRequest, idempotencyKey: string) => request<ProcessingRunRead>(`/versions/${versionId}/processing-runs`, json('POST', input, idempotencyKey)),
  retryProcessing: (runId: string) => request<ProcessingRunRead>(`/processing-runs/${runId}/retry`, { method: 'POST' }),
  processingRun: (runId: string, signal?: AbortSignal) => request<ProcessingRunRead>(`/processing-runs/${runId}`, { signal }),
  releaseState: (runId: string, signal?: AbortSignal) => request<RunReleaseState>(`/processing-runs/${runId}/release-state`, { signal }),
  reviewAttempt: (attemptId: string, input: ReviewRequest, idempotencyKey: string) => request<ReviewRead>(`/processing-attempts/${attemptId}/reviews`, json('POST', input, idempotencyKey)),
  publishAttempt: (attemptId: string, input: PublishRequest, idempotencyKey: string) => request<ReleaseRead>(`/processing-attempts/${attemptId}/publish`, json('POST', input, idempotencyKey)),
  derivedReleases: (assetId: string, signal?: AbortSignal) => allPages<ReleaseRead>(`/assets/${assetId}/derived-releases`, signal),
  withdrawDerived: (releaseId: string, reason: string) => request<ReleaseRead>(`/derived-releases/${releaseId}/withdraw`, json('POST', { reason })),
  async reviewContent(artifact: ProcessingArtifactRead, signal?: AbortSignal): Promise<string> {
    const blob = await controlledBlob(`/processing-artifacts/${artifact.id}/review-content`, artifact.content_sha256, artifact.byte_size, 'review', signal)
    try {
      return new TextDecoder('utf-8', { fatal: true }).decode(await blob.arrayBuffer())
    } catch {
      throw new ApiError(503, '产物不是有效的 UTF-8 文本，无法展示。')
    }
  },
  async downloadDerived(release: ReleaseRead, signal?: AbortSignal): Promise<void> {
    const blob = await controlledBlob(`/derived-releases/${release.id}/download`, release.zip_sha256, release.zip_byte_size, 'release', signal)
    saveBlob(blob, `derived-${release.id}.zip`)
  },
  preview: fileBlob,
  async download(version: VersionRead): Promise<void> {
    saveBlob(await fileBlob(version), version.original_filename)
  },
}
