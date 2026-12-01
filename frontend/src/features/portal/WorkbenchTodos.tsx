import { useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useLocation } from 'react-router'
import { api } from '@/api/client'
import type { CatalogItem } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { readFixedDelivery, readLastVisit, todoAnchor, todoReturn, workbenchAnchor } from './workbench-state'

const groupLimit = 6
const deliveryNames = { citation: '已固定的文档引用', table: '已固定的表格页', dataset: '已固定的图片筛选组' }

type Todo = { anchor: string; label: string; detail: string; to: string }

async function isolatedVersions(signal: AbortSignal) {
  const candidates = new Map<string, CatalogItem>()
  const limit = 50
  for (let offset = 0; ; offset += limit) {
    const page = await api.catalog({ status: 'quarantined', limit, offset }, signal)
    for (const item of page.items) {
      const version = item.latest_version
      if (version?.status === 'quarantined' && item.derived_delivery?.version_id !== version.id) {
        candidates.set(version.id, item)
      }
      if (candidates.size === 2 * groupLimit) return [...candidates.values()]
    }
    if (offset + limit >= page.total || !page.items.length) return [...candidates.values()]
  }
}

function todo(type: 'review' | 'acquisition' | 'asset', id: string, pathname: string,
  params: Record<string, string>, label: string, detail: string): Todo {
  const anchor = todoAnchor(type, id)
  return { anchor, label, detail, to: pathname + '?' + new URLSearchParams({ ...params, back: anchor }) }
}

function TodoGroup({ title, rows, pending, failed, retry }: {
  title: string
  rows: Todo[]
  pending: boolean
  failed: boolean
  retry: () => void
}) {
  const unique = [...new Map(rows.map(row => [row.anchor, row])).values()]
  return <section className="min-w-0 rounded-lg border bg-card px-4 py-3">
    <h4 className="text-sm font-semibold">{title}</h4>
    {pending ? <Skeleton role="status" aria-label={'正在读取' + title} className="mt-3 h-10 w-full" /> :
      failed ? <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-sm">
        <p className="text-muted-foreground">暂时未读取</p>
        <Button size="sm" variant="outline" onClick={retry}>重新读取</Button>
      </div> :
      unique.length ? <ul className="mt-2 grid gap-1">
        {unique.map(row => <li key={row.anchor}>
          <Link id={row.anchor} to={row.to} className="grid min-w-0 gap-1 rounded-md px-2 py-2 hover:bg-muted focus-visible:outline-ring">
            <span className="min-w-0 [overflow-wrap:anywhere] text-sm font-medium">{row.label}</span>
            <span className="min-w-0 [overflow-wrap:anywhere] text-xs text-muted-foreground">{row.detail}</span>
          </Link>
        </li>)}
      </ul> : <p className="mt-3 text-sm text-muted-foreground">没有待处理记录</p>}
  </section>
}

export function WorkbenchTodos() {
  const { hash } = useLocation()
  const reviews = useQuery({
    queryKey: ['pending-reviews'],
    queryFn: ({ signal }) => api.pendingReviews(groupLimit, signal),
    staleTime: 0,
  })
  const recovery = useQuery({
    queryKey: ['acquisitions', 'needs-recovery'],
    queryFn: ({ signal }) => api.recoverableAcquisitions(groupLimit, signal),
    staleTime: 0,
  })
  const isolated = useQuery({
    queryKey: ['catalog', 'unresolved-isolations'],
    queryFn: ({ signal }) => isolatedVersions(signal),
    staleTime: 0,
  })
  const reviewRows = (reviews.data ?? []).map(row => todo(
    'review', row.attempt_id, '/portal/quality',
    { asset: row.asset_id, version: row.version_id, run: row.run_id, attempt: row.attempt_id },
    row.asset_name, row.action === 'publish' ? '核对通过，待发布' : '加工完成，待人工核对',
  ))
  const recoveryRows = (recovery.data ?? []).map(row => todo(
    'acquisition', row.id, '/portal/acquisition', { subscription: row.subscription_id, task: row.id },
    row.subscription_name, (row.status === 'interrupted' ? '获取中断' : '获取失败') + ' · ' + row.revision,
  ))
  const reviewVersions = new Set(reviews.data?.map(row => row.version_id))
  const isolatedRows = (isolated.data ?? []).flatMap(item => {
    const version = item.latest_version
    if (!version || reviewVersions.has(version.id)) return []
    return [todo('asset', version.id, '/portal/assets', { asset: item.asset.id, version: version.id },
      item.asset.name, 'v' + version.number + ' 原件已隔离 · 查看原因与可用交付')]
  }).slice(0, groupLimit)

  const loading = reviews.isPending || recovery.isPending || isolated.isPending
  useEffect(() => {
    const anchor = hash.slice(1)
    if (loading || !todoReturn(anchor)) return
    const element = document.getElementById(anchor) ?? document.getElementById(workbenchAnchor)
    element?.focus({ preventScroll: true })
    element?.scrollIntoView({ block: 'start' })
  }, [loading, hash])

  const last = readLastVisit()
  const delivery = readFixedDelivery()
  return <>
    <section id={workbenchAnchor} tabIndex={-1} className="grid gap-3" aria-labelledby="workbench-todos-title">
      <h3 id="workbench-todos-title" className="text-base font-semibold">接下来处理</h3>
      <div className="grid gap-3 md:grid-cols-3">
        <TodoGroup title="加工核对" rows={reviewRows} pending={reviews.isPending} failed={reviews.isError} retry={() => void reviews.refetch()} />
        <TodoGroup title="获取恢复" rows={recoveryRows} pending={recovery.isPending} failed={recovery.isError} retry={() => void recovery.refetch()} />
        <TodoGroup title="隔离原件" rows={isolatedRows} pending={isolated.isPending} failed={isolated.isError} retry={() => void isolated.refetch()} />
      </div>
    </section>
    <section className="grid gap-3 sm:grid-cols-2" aria-label="继续上次工作">
      <div className="rounded-lg border bg-card px-4 py-3">
        <h3 className="text-sm font-semibold">最近交付</h3>
        {delivery ? <Link className="mt-2 inline-block text-sm underline" to="/portal/knowledge?delivery=1">{deliveryNames[delivery.kind]}</Link> :
          <p className="mt-2 text-sm text-muted-foreground">尚未固定交付</p>}
      </div>
      <div className="rounded-lg border bg-card px-4 py-3">
        <h3 className="text-sm font-semibold">上次查看</h3>
        {last ? <Link className="mt-2 inline-block text-sm underline" to={last.to}>继续查看{last.label}</Link> :
          <p className="mt-2 text-sm text-muted-foreground">打开资料或任务后，可在这里继续</p>}
      </div>
    </section>
  </>
}
