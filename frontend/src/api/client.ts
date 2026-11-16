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
export type PublishRequest = Schemas['PublishRequest']
export type ReleaseRead = Schemas['ReleaseRead']
export type CatalogItem = Schemas['AssetSummary']
export type CatalogPage = Schemas['AssetPage']
export type CatalogFilters = {
  q?: string
  kind?: AssetRead['kind']
  status?: VersionRead['status'] | 'empty'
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

export const api = {
  catalog(filters: CatalogFilters, signal?: AbortSignal): Promise<CatalogPage> {
    const params = new URLSearchParams()
    for (const [key, value] of Object.entries(filters)) if (value !== undefined && value !== '') params.set(key, String(value))
    return request(`/catalog/assets?${params}`, { signal })
  },
  sources: () => allPages<SourceRead>('/sources'),
  createSource: (input: SourceInput) => request<SourceRead>('/sources', json('POST', input)),
  updateApproval: (id: string, input: SourceApproval) => request<SourceRead>(`/sources/${id}/approval`, json('PATCH', input)),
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
