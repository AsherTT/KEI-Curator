import type { FixedDataset } from '@/features/knowledge/KnowledgeDatasets'
import type { FixedTable } from '@/features/knowledge/KnowledgeTables'

export type FixedDelivery =
  | { kind: 'citation'; id: string }
  | { kind: 'table'; selection: FixedTable }
  | { kind: 'dataset'; selection: FixedDataset }

const deliveryKey = 'kei.portal.fixed-delivery.v1'
const visitKey = 'kei.portal.last-visit.v1'
const uuid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i
const sha256 = /^[0-9a-f]{64}$/
const isId = (value: unknown): value is string => typeof value === 'string' && uuid.test(value)
const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value)
const hasDigest = (value: unknown) =>
  isRecord(value) && typeof value.expected_sha256 === 'string' && sha256.test(value.expected_sha256)

function read(key: string) {
  try {
    return window.localStorage.getItem(key)
  } catch {
    return null
  }
}

function save(key: string, value: string) {
  try {
    window.localStorage.setItem(key, value)
    return true
  } catch {
    return false
  }
}

export function readFixedDelivery(): FixedDelivery | null {
  try {
    const raw: unknown = JSON.parse(read(deliveryKey) ?? 'null')
    if (!isRecord(raw)) return null
    if (raw.kind === 'citation' && isId(raw.id)) return { kind: 'citation', id: raw.id }
    const selection = raw.selection
    if (!isRecord(selection) || !isId(selection.target)) return null
    // Fixed queries still go through the server's schema and access checks on every open.
    if (raw.kind === 'table' && hasDigest(selection.query)) return raw as FixedDelivery
    if (raw.kind === 'dataset' && hasDigest(selection.request)) return raw as FixedDelivery
    return null
  } catch {
    return null
  }
}

export function saveFixedDelivery(selection: FixedDelivery) {
  return save(deliveryKey, JSON.stringify(selection))
}

const visitRoutes = {
  '/portal/assets': { required: 'asset', keys: ['asset', 'version'], label: '资产详情' },
  '/portal/quality': { required: 'asset', keys: ['asset', 'version', 'release', 'run', 'attempt'], label: '加工与质量' },
  '/portal/acquisition': { required: 'task', keys: ['task', 'subscription'], label: '获取任务' },
  '/portal/sources': { required: 'subscription', keys: ['subscription'], label: '订阅详情' },
  '/portal/knowledge': { required: 'citation', keys: ['citation'], label: '文档引用' },
} as const

function visitLocation(pathname: string, params: URLSearchParams) {
  const view = params.get('view')
  if (pathname === '/portal/knowledge' && (view === 'tables' || view === 'datasets')) {
    const key = view === 'tables' ? 'table' : 'dataset'
    const value = params.get(key)
    if (!isId(value)) return null
    const query = new URLSearchParams({ view, [key]: value })
    return { to: pathname + '?' + query, label: view === 'tables' ? '表格' : '数据集' }
  }
  if (!Object.hasOwn(visitRoutes, pathname)) return null
  const route = visitRoutes[pathname as keyof typeof visitRoutes]
  if (!isId(params.get(route.required))) return null
  const clean = new URLSearchParams()
  for (const key of route.keys) {
    const value = params.get(key)
    if (isId(value)) clean.set(key, value)
  }
  return { to: pathname + '?' + clean.toString(), label: route.label }
}

export function rememberVisit(pathname: string, params: URLSearchParams) {
  const visit = visitLocation(pathname, params)
  if (visit) save(visitKey, visit.to)
}

export function readLastVisit() {
  const stored = read(visitKey)
  if (!stored) return null
  const separator = stored.indexOf('?')
  if (separator < 0) return null
  return visitLocation(stored.slice(0, separator), new URLSearchParams(stored.slice(separator + 1)))
}

export const workbenchAnchor = 'workbench-todos'
export const todoAnchor = (type: 'review' | 'acquisition' | 'asset', id: string) => 'todo-' + type + '-' + id

export function todoReturn(anchor: string | null) {
  if (!anchor) return null
  const match = /^todo-(review|acquisition|asset)-(.+)$/.exec(anchor)
  return match && isId(match[2]) ? '/portal#' + anchor : null
}
