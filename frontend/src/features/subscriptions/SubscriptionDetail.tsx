import { useEffect, useRef } from 'react'
import { Link } from 'react-router'
import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, type Subscription } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Delivery } from './Delivery'
import { active, connectionBlock, DetailHeader, latestDeadline, shanghaiDate, sourceTypes, targetName, TaskStatus, useCooling, WorkbenchError } from './shared'

const CHECK_PAGE = 10

function roboflowVersion(revision: string) {
  return Number(/^rf-version-(\d{1,9})$/.exec(revision)?.[1] ?? 0)
}

function SubscriptionActions({ item }: { item: Subscription }) {
  const client = useQueryClient()
  const key = useRef<string | null>(null)
  const options = useQuery({ queryKey: ['subscription-options'], queryFn: ({ signal }) => api.subscriptionOptions(signal) })
  const history = useInfiniteQuery({
    queryKey: ['subscription-checks', item.id],
    initialPageParam: 0,
    queryFn: ({ pageParam, signal }) => api.checks(item.id, pageParam, CHECK_PAGE, signal),
    getNextPageParam: (last, pages) => last.length === CHECK_PAGE ? pages.length * CHECK_PAGE : undefined,
    refetchInterval: 5000,
  })
  const recent = history.data?.pages.flat() ?? []
  const latest = recent[0]
  const attempt = latest?.attempts.at(-1)
  const observations = recent.find(check => check.observations.length)?.observations
  const observation = item.target.kind === 'roboflow'
    ? observations?.reduce((latest, found) => roboflowVersion(found.revision) > roboflowVersion(latest.revision) ? found : latest)
    : observations?.[0]
  const blocked = connectionBlock(item, options.data)
  const retryAfter = latestDeadline(item.source_retry_not_before, attempt?.retry_not_before)
  const cooling = useCooling(retryAfter)
  const check = useMutation({
    mutationFn: (retryId: string | null) => retryId ? api.retryCheck(retryId) : api.requestCheck(item.id, key.current ??= crypto.randomUUID()),
    onSuccess: async (_, retryId) => {
      if (!retryId) key.current = null
      await Promise.all([
        client.invalidateQueries({ queryKey: ['subscription-checks', item.id] }),
        client.invalidateQueries({ queryKey: ['subscription', item.id] }),
        client.invalidateQueries({ queryKey: ['subscriptions'] }),
      ])
    },
  })
  const plan = useMutation({
    mutationFn: () => api.updateSubscription(item.id, !item.enabled),
    onSuccess: next => {
      client.setQueryData(['subscription', item.id], next)
      return client.invalidateQueries({ queryKey: ['subscriptions'] })
    },
  })
  const retryable = latest?.status === 'failed' || latest?.status === 'interrupted'
  const checkDisabled = Boolean(blocked || cooling || history.isPending || history.isError || active(latest?.status) || check.isPending)
  return <>
    <section className="subscription-section" aria-label="订阅计划与操作">
      <div className="flex flex-wrap items-center justify-between gap-2"><h3>订阅计划</h3>{latest && <TaskStatus status={latest.status} outcome={latest.outcome} />}</div>
      <dl className="subscription-facts">
        <div><dt>计划</dt><dd>{item.enabled ? item.schedule === 'daily' ? '每日 09:00（北京时间）' : '仅手动检查' : '计划已暂停，仍可手动检查'}</dd></div>
        <div><dt>来源许可</dt><dd>{item.source_allowed ? '已准入' : '当前不可用'}</dd></div>
        <div><dt>上次成功检查</dt><dd>{shanghaiDate(item.last_checked_at)}</dd></div>
        <div><dt>上游内容更新时间</dt><dd>{observation?.upstream_updated_at ? shanghaiDate(observation.upstream_updated_at) : '上游未提供'}</dd></div>
        <div><dt>固定上游版本</dt><dd className="break-all">{observation?.revision ?? '尚未发现'}</dd></div>
        <div><dt>目标资产</dt><dd>{item.asset_name ?? item.asset_id}</dd></div>
      </dl>
      {blocked && <p className="text-sm text-destructive">{blocked}</p>}
      {cooling && <p className="text-sm text-muted-foreground">限流等待至 {shanghaiDate(retryAfter)}（北京时间）。</p>}
      {check.isSuccess && active(latest?.status) && <p role="status" className="text-sm">检查已排队。</p>}
      {(check.isError || plan.isError) && <WorkbenchError error={check.error ?? plan.error} />}
      <div className="flex flex-wrap gap-2">
        <Button disabled={checkDisabled} onClick={() => check.mutate(null)}>立即检查</Button>
        {latest && retryable && <Button variant="outline" disabled={checkDisabled} onClick={() => check.mutate(latest.id)}>重试同一检查</Button>}
        <Button variant="outline" disabled={plan.isPending} onClick={() => plan.mutate()}>{item.enabled ? '暂停计划' : '恢复计划'}</Button>
      </div>
    </section>
    <section className="subscription-section" aria-label="检查历史">
      <h3>检查历史</h3>
      {history.isPending ? <Skeleton className="h-24 w-full" /> : history.isError ? <WorkbenchError error={history.error} retry={() => void history.refetch()} /> : recent.length ? <ul className="subscription-records">
        {recent.map(entry => <li key={entry.id}>
          <div className="flex flex-wrap items-center justify-between gap-2"><span>{shanghaiDate(entry.created_at)}</span><TaskStatus status={entry.status} outcome={entry.outcome} /></div>
          {entry.attempts.map(attempt => <div key={attempt.id} className="subscription-record-note"><p>第 {attempt.number} 次 · <TaskStatus status={attempt.status} /></p>{attempt.error_message && <p>{attempt.error_message}</p>}{attempt.scheduler_run_id && <p className="break-all">运行 {attempt.scheduler_run_id}</p>}</div>)}
          {entry.observations.map(found => <div key={found.id} className="subscription-record-note"><p className="break-all">{found.revision} · {found.representation}</p><Link className="font-medium underline underline-offset-2" to={`/portal/acquisition?task=${found.acquisition_task_id}`}>查看固定获取任务</Link></div>)}
        </li>)}
      </ul> : <p className="text-sm text-muted-foreground">还没有检查记录。</p>}
      {history.hasNextPage && <Button size="sm" variant="outline" disabled={history.isFetchingNextPage} onClick={() => void history.fetchNextPage()}>读取更早的检查</Button>}
    </section>
    <Delivery assetId={item.asset_id} allowed={item.source_allowed} />
  </>
}

export function SubscriptionDetail({ id, onBack }: { id: string; onBack: () => void }) {
  const client = useQueryClient()
  const sub = useQuery({ queryKey: ['subscription', id], queryFn: ({ signal }) => api.subscription(id, signal), refetchInterval: 5000 })
  const item = sub.data
  const loaded = Boolean(item)
  const lastChecked = item?.last_checked_at
  const allowed = item?.source_allowed
  useEffect(() => {
    if (loaded) void client.invalidateQueries({ queryKey: ['subscriptions'] })
  }, [allowed, client, id, lastChecked, loaded])
  return <>
    <DetailHeader title={item?.name ?? '订阅详情'} subtitle={item && `${sourceTypes[item.target.kind]} · ${targetName(item.target)}`} onBack={onBack} />
    {sub.isPending ? <Skeleton className="m-4 h-36" /> : sub.isError ? <div className="p-4"><WorkbenchError error={sub.error} retry={() => void sub.refetch()} /></div> : <SubscriptionActions item={sub.data} />}
    {item && <div className="subscription-section"><Badge variant="outline">{item.source_name ?? '来源登记'}</Badge><Button size="sm" variant="ghost" asChild><Link to={`/portal/acquisition?subscription=${item.id}`}>查看此订阅的获取批次</Link></Button></div>}
  </>
}
