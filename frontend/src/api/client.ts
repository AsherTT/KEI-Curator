import type { components } from './generated/schema'

type Schemas = components['schemas']
export type SourceRead = Schemas['SourceRead']
export type SourceInput = Schemas['SourceInput']
export type SourceApproval = Schemas['SourceApproval']
export type AssetRead = Schemas['AssetRead']
export type AssetInput = Schemas['AssetInput']
export type VersionRead = Schemas['VersionRead']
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

function json(method: string, value: unknown): RequestInit {
  return { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(value) }
}

async function allPages<T>(path: string): Promise<T[]> {
  const result: T[] = []
  for (let offset = 0; ; offset += 100) {
    const page = await request<T[]>(`${path}?limit=100&offset=${offset}`)
    result.push(...page)
    if (page.length < 100) return result
  }
}

export async function fileBlob(version: VersionRead, signal?: AbortSignal): Promise<Blob> {
  const response = await checked(await fetch(`/api/v1/versions/${version.id}/download`, { cache: 'no-store', signal }))
  const blob = await response.blob()
  if (blob.size !== version.byte_size || response.headers.get('X-Content-SHA256') !== version.content_sha256) {
    throw new ApiError(503, '文件信息与版本记录不一致，已停止获取。')
  }
  const digest = await crypto.subtle.digest('SHA-256', await blob.arrayBuffer())
  const hash = Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, '0')).join('')
  if (hash !== version.content_sha256) throw new ApiError(503, '文件校验失败，已停止获取。')
  return blob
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
  importVersion(id: string, file: File, metadata: { upstream_version?: string; source_published_at?: string }, idempotencyKey: string) {
    const params = new URLSearchParams({ filename: file.name })
    for (const [key, value] of Object.entries(metadata)) if (value !== undefined && value !== '') params.set(key, value)
    return request<VersionRead>(`/assets/${id}/versions?${params}`, {
      method: 'POST', headers: { 'Content-Type': 'application/octet-stream', 'Idempotency-Key': idempotencyKey }, body: file,
    })
  },
  publish: (id: string) => request<VersionRead>(`/versions/${id}/publish`, { method: 'POST' }),
  withdraw: (id: string, reason: string) => request<VersionRead>(`/versions/${id}/withdraw`, json('POST', { reason })),
  preview: fileBlob,
  async download(version: VersionRead): Promise<void> {
    const blob = await fileBlob(version)
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = version.original_filename
    anchor.click()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  },
}
