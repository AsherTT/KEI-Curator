import { useEffect, useRef } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '@/api/client'
import type { ProcessingArtifactRead } from '@/api/client'
import { Skeleton } from '@/components/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { ReadError } from './shared'

export type EvidenceTarget = { pointer: string; label: string }

function record(value: unknown): Record<string, unknown> | null { return value && typeof value === 'object' && !Array.isArray(value) ? value as Record<string, unknown> : null }

function WorkbookTable({ value }: { value: unknown }) {
  const workbook = record(value)
  if (workbook?.schema_version !== 'm3-xlsx-workbook-1' || !Array.isArray(workbook.sheets)) return null
  const rows = workbook.sheets.flatMap(sheet => {
    const data = record(sheet)
    if (!data || !Array.isArray(data.cells)) return []
    return data.cells.map(cell => ({ sheet: String(data.name), cell: record(cell) }))
  })
  return <div className="processing-workbook-table"><p className="text-sm text-muted-foreground">已登记单元格 · 展示前 {Math.min(rows.length, 120)} / {rows.length} 格。公式与缓存保留原值，未重算。</p><Table><TableHeader><TableRow><TableHead>工作表 / 位置</TableHead><TableHead>提取值 / 公式</TableHead><TableHead>已有缓存</TableHead></TableRow></TableHeader><TableBody>{rows.slice(0, 120).map((row, index) => <TableRow key={index}><TableCell>{row.sheet}!{String(row.cell?.address ?? '')}</TableCell><TableCell>{JSON.stringify(row.cell?.decoded ?? null)}</TableCell><TableCell>{JSON.stringify(row.cell?.cached ?? null)}</TableCell></TableRow>)}</TableBody></Table></div>
}

function pointerValue(value: unknown, pointer: string): { found: boolean; value: unknown } {
  let current = value
  for (const segment of pointer.split('/').slice(1)) {
    const key = segment.replaceAll('~1', '/').replaceAll('~0', '~')
    if (!current || typeof current !== 'object' || !Object.hasOwn(current, key)) return { found: false, value: undefined }
    current = (current as Record<string, unknown>)[key]
  }
  return { found: true, value: current }
}

export function EvidenceCanvas({ artifact, target }: { artifact: ProcessingArtifactRead; target?: EvidenceTarget | null }) {
  const focus = useRef<HTMLPreElement>(null)
  const query = useQuery({ queryKey: ['review-content', artifact.id, artifact.content_sha256], queryFn: ({ signal }) => api.reviewContent(artifact, signal), staleTime: 0, gcTime: 0, retry: false })
  const content = query.data ?? ''
  let parsed: unknown
  let isJson = false
  try { parsed = JSON.parse(content); isJson = true } catch { /* 原样显示不完整或非 JSON 文本，不执行内容。 */ }
  const located = target && isJson ? pointerValue(parsed, target.pointer) : null
  const bytes = new TextEncoder().encode(content)
  const limited = bytes.length > 64 * 1024
  const text = new TextDecoder().decode(bytes.subarray(0, 64 * 1024), { stream: limited })
  useEffect(() => {
    const node = focus.current
    if (!target || query.isFetching || !located?.found || !node) return
    node.focus({ preventScroll: true })
    const pane = node.closest<HTMLElement>('[data-evidence-scroll]')
    if (!pane) return
    const position = node.getBoundingClientRect()
    const viewport = pane.getBoundingClientRect()
    if (position.top < viewport.top || position.bottom > viewport.bottom) {
      pane.scrollTop += position.top - viewport.top - 12
    }
  }, [target, query.isFetching, located?.found])
  return <section className="processing-evidence" aria-label="内部核对证据">
    {query.isPending || query.isFetching ? <div role="status" aria-label="正在读取核对证据"><Skeleton className="h-72 w-full" /></div> : query.isError ? <ReadError error={query.error} retry={() => void query.refetch()} /> : <>
      <div className="processing-evidence-note">受控核对证据 · 大小与 SHA-256 校验通过。原件在资产详情对照。</div>
      {target && <div className="processing-location-result" role="status"><p>{target.label} · JSON 指针 {target.pointer}</p>{located?.found ? <pre ref={focus} tabIndex={-1} aria-label="已定位的结构化证据" className="processing-located-node">{JSON.stringify(located.value, null, 2).slice(0, 64 * 1024)}</pre> : <p>当前产物没有此节点。请查看完整定位与原始检查报告，不将此范围视为已核实。</p>}</div>}
      {isJson && <WorkbookTable value={parsed} />}
      <pre aria-label={`${artifact.name} 核对原文`} className="processing-source-text">{text}</pre>
      {limited && <p className="text-sm text-muted-foreground">原文仅展开前 64 KiB；截断部分未在此展示。定位节点单独展示，最多 64 KiB。</p>}
    </>}
  </section>
}
