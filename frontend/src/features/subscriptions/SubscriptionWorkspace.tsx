import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Link, useSearchParams } from 'react-router'
import { useQuery } from '@tanstack/react-query'
import { ArrowRight, Inbox, Plus, RefreshCw } from 'lucide-react'
import { api } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Skeleton } from '@/components/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { todoReturn } from '@/features/portal/workbench-state'
import { AcquisitionDetail } from './AcquisitionDetail'
import { SubscriptionDetail } from './SubscriptionDetail'
import { SubscriptionDialog } from './SubscriptionDialog'
import { Pages, shanghaiDate, sourceTypes, targetName, TaskStatus, WorkbenchError } from './shared'
import './subscriptions.css'

const SIZE = 24

function NoRecords({ title, description, action }: { title: string; description: string; action: ReactNode }) {
  return <Empty className="subscription-empty">
    <EmptyHeader><EmptyMedia variant="icon"><Inbox /></EmptyMedia><EmptyTitle role="heading" aria-level={3}>{title}</EmptyTitle><EmptyDescription>{description}</EmptyDescription></EmptyHeader>
    <EmptyContent>{action}</EmptyContent>
  </Empty>
}

function useSelection(parameter: string) {
  const [params, setParams] = useSearchParams()
  const selected = params.get(parameter)
  const split = useRef<HTMLDivElement>(null)
  const previousSelection = useRef<string | null>(null)
  useEffect(() => {
    if (selected) {
      previousSelection.current = selected
      split.current?.querySelector<HTMLElement>('[data-detail-heading]')?.focus({ preventScroll: true })
      return
    }
    const id = previousSelection.current
    if (!id) return
    previousSelection.current = null
    const list = split.current?.querySelector<HTMLElement>('.subscription-list')
    const row = list?.querySelector<HTMLButtonElement>(`[data-record-id="${CSS.escape(id)}"]`)
    const target = row ?? list
    target?.focus()
  }, [selected])
  function open(id: string) {
    const next = new URLSearchParams(params)
    next.set(parameter, id)
    setParams(next)
  }
  function back() {
    const next = new URLSearchParams(params)
    next.delete(parameter)
    setParams(next, { replace: true })
  }
  useEffect(() => {
    if (!selected) return
    function closeOnEscape(event: KeyboardEvent) {
      if (event.key !== 'Escape' || event.defaultPrevented || document.querySelector('[role="dialog"][data-state="open"]')) return
      const next = new URLSearchParams(params)
      next.delete(parameter)
      setParams(next, { replace: true })
    }
    document.addEventListener('keydown', closeOnEscape)
    return () => document.removeEventListener('keydown', closeOnEscape)
  }, [parameter, params, selected, setParams])
  return { params, selected, split, open, back }
}

export function SubscriptionsWorkspace() {
  const selection = useSelection('subscription')
  const [offset, setOffset] = useState(0)
  const [creating, setCreating] = useState(false)
  const list = useQuery({
    queryKey: ['subscriptions', offset],
    queryFn: ({ signal }) => api.subscriptions(offset, SIZE + 1, signal),
  })
  const rows = list.data?.slice(0, SIZE) ?? []
  return <>
    <header className="subscription-heading">
      <div><h2>订阅</h2><p>为已准入来源设置检查计划，发现变化后申请固定版本。</p></div>
      <div className="flex flex-wrap gap-2">
        <Button variant="outline" onClick={() => void list.refetch()} disabled={list.isFetching}><RefreshCw data-icon="inline-start" />刷新</Button>
        <Button onClick={() => setCreating(true)}><Plus data-icon="inline-start" />新增订阅</Button>
      </div>
    </header>
    <div ref={selection.split} className="subscription-split" data-detail={Boolean(selection.selected)}>
      <section className="subscription-list" aria-label="订阅列表" tabIndex={-1}>
        {list.isPending ? <Skeleton role="status" aria-label="正在读取订阅" className="h-56 w-full" /> : list.isError ? <WorkbenchError error={list.error} title="读取订阅失败" retry={() => void list.refetch()} /> : rows.length ? <div className="subscription-table">
          <Table aria-label="来源订阅">
            <TableHeader><TableRow><TableHead>订阅 / 目标资产</TableHead><TableHead>计划</TableHead><TableHead className="subscription-optional-column">上次检查</TableHead></TableRow></TableHeader>
            <TableBody>{rows.map(row => <TableRow key={row.id} data-state={selection.selected === row.id ? 'selected' : undefined}>
              <TableCell className="subscription-name-cell"><button type="button" className="subscription-row-button" data-record-id={row.id} aria-pressed={selection.selected === row.id} onClick={() => selection.open(row.id)}>
                <span>{row.name}</span><ArrowRight aria-hidden="true" /><small>{row.asset_name ?? targetName(row.target)} · {sourceTypes[row.target.kind]}</small>
              </button></TableCell>
              <TableCell><Badge variant={row.enabled ? 'outline' : 'secondary'}>{row.enabled ? row.schedule === 'daily' ? '每日检查' : '手动检查' : '已暂停'}</Badge>{!row.source_allowed && <small className="subscription-cell-note">许可不可用</small>}</TableCell>
              <TableCell className="subscription-optional-column">{shanghaiDate(row.last_checked_at)}</TableCell>
            </TableRow>)}</TableBody>
          </Table>
        </div> : <NoRecords title="还没有订阅" description="选定来源和目标资产后，可以保存第一条检查计划。" action={<Button onClick={() => setCreating(true)}>新增订阅</Button>} />}
        {list.data && <Pages offset={offset} limit={SIZE} count={rows.length} more={list.data.length > SIZE} onChange={setOffset} />}
      </section>
      {selection.selected && <aside className="subscription-detail" aria-label="订阅详情">
        <SubscriptionDetail key={selection.selected} id={selection.selected} onBack={selection.back} />
      </aside>}
    </div>
    {creating && <SubscriptionDialog onClose={() => setCreating(false)} onCreated={item => { setCreating(false); setOffset(0); selection.open(item.id) }} />}
  </>
}

export function AcquisitionWorkspace() {
  return <div className="subscription-workspace"><AcquisitionListScope /></div>
}

function AcquisitionListScope() {
  const [params] = useSearchParams()
  const filter = params.get('subscription') ?? undefined
  return <AcquisitionList key={filter} filter={filter} returnTo={todoReturn(params.get('back'))} />
}

function AcquisitionList({ filter, returnTo }: { filter?: string; returnTo: string | null }) {
  const selection = useSelection('task')
  const [offset, setOffset] = useState(0)
  const list = useQuery({
    queryKey: ['acquisitions', offset, filter],
    queryFn: ({ signal }) => api.acquisitions(offset, SIZE + 1, filter, signal),
    refetchInterval: 5000,
  })
  const rows = list.data?.slice(0, SIZE) ?? []
  return <>
    <header className="subscription-heading">
      <div><h2>{filter ? '此订阅的获取任务' : '固定获取任务'}</h2><p>查看发现的版本、固定获取结果和恢复记录。</p></div>
      <div className="flex flex-wrap gap-2">
        {returnTo && <Button asChild variant="outline"><Link to={returnTo}>返回待办</Link></Button>}
        {filter && <Button asChild variant="outline"><Link to="/portal/acquisition">查看全部任务</Link></Button>}
        <Button variant="outline" onClick={() => void list.refetch()} disabled={list.isFetching}><RefreshCw data-icon="inline-start" />刷新</Button>
      </div>
    </header>
    <div ref={selection.split} className="subscription-split" data-detail={Boolean(selection.selected)}>
      <section className="subscription-list" aria-label="获取任务列表" tabIndex={-1}>
        {list.isPending ? <Skeleton role="status" aria-label="正在读取获取任务" className="h-56 w-full" /> : list.isError ? <WorkbenchError error={list.error} title="读取获取任务失败" retry={() => void list.refetch()} /> : rows.length ? <div className="subscription-table">
          <Table aria-label="固定获取任务">
            <TableHeader><TableRow><TableHead>订阅 / 固定上游版本</TableHead><TableHead>最近尝试</TableHead><TableHead className="subscription-optional-column">发现时间</TableHead></TableRow></TableHeader>
            <TableBody>{rows.map(row => <TableRow key={row.id} data-state={selection.selected === row.id ? 'selected' : undefined}>
              <TableCell className="subscription-name-cell"><button type="button" className="subscription-row-button" data-record-id={row.id} aria-pressed={selection.selected === row.id} onClick={() => selection.open(row.id)}>
                <span>{row.subscription_name}</span><ArrowRight aria-hidden="true" /><small title={row.revision}>{row.revision} · {row.representation}</small>
              </button></TableCell>
              <TableCell><TaskStatus status={row.status} />{row.attempt_number > 0 && <small className="subscription-cell-note">第 {row.attempt_number} 次</small>}</TableCell>
              <TableCell className="subscription-optional-column">{shanghaiDate(row.created_at)}</TableCell>
            </TableRow>)}</TableBody>
          </Table>
        </div> : <NoRecords title="还没有获取任务" description="订阅发现上游变化后，固定版本会出现在这里。" action={<Button asChild variant="outline"><Link to={filter ? `/portal/sources?subscription=${filter}` : '/portal/sources'}>查看订阅</Link></Button>} />}
        {list.data && <Pages offset={offset} limit={SIZE} count={rows.length} more={list.data.length > SIZE} onChange={setOffset} />}
      </section>
      {selection.selected && <aside className="subscription-detail" aria-label="获取任务详情">
        <AcquisitionDetail key={selection.selected} id={selection.selected} onBack={selection.back} />
      </aside>}
    </div>
  </>
}
