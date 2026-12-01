import { Link } from 'react-router'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, type Acquisition } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { formatBytes, statusNames } from '@/features/catalog/format'
import { processingFormat } from '@/features/processing/CreateRunDialog'
import { Delivery } from './Delivery'
import { active, connectionBlock, DetailHeader, latestDeadline, shanghaiDate, targetName, TaskStatus, useCooling, VersionLink, WorkbenchError } from './shared'

function AcquisitionActions({ item }: { item: Acquisition }) {
  const client = useQueryClient()
  const { task } = item
  const sub = useQuery({
    queryKey: ['subscription', task.subscription_id],
    queryFn: ({ signal }) => api.subscription(task.subscription_id, signal),
    refetchInterval: 5000,
  })
  const options = useQuery({ queryKey: ['subscription-options'], queryFn: ({ signal }) => api.subscriptionOptions(signal) })
  const attempt = item.attempts.at(-1)
  const versionId = item.attempts.findLast(attempt => attempt.status === 'succeeded')?.asset_version_id
  const version = useQuery({ queryKey: ['version', versionId], enabled: Boolean(versionId), queryFn: ({ signal }) => api.version(versionId!, signal) })
  const retryAfter = latestDeadline(sub.data?.source_retry_not_before, attempt?.roboflow_export_state?.retry_not_before)
  const cooling = useCooling(retryAfter)
  const blocked = sub.data ? connectionBlock(sub.data, options.data) : '等待核对订阅许可。'
  const valid = task.snapshot_status === 'available' || task.snapshot_status === 'pending'
  const canRequest = item.status !== 'succeeded' && !active(item.status)
  const acquire = useMutation({
    mutationFn: () => api.requestAcquisition(task.id),
    onSuccess: async next => {
      client.setQueryData(['acquisition', task.id], next)
      await Promise.all([
        client.invalidateQueries({ queryKey: ['acquisitions'] }),
        client.invalidateQueries({ queryKey: ['catalog'] }),
      ])
    },
  })
  const content = version.data
  const asset = sub.data?.asset_id
  return <>
    <section className="subscription-section" aria-label="固定版本和获取操作">
      <div className="flex flex-wrap items-center justify-between gap-2"><h3>固定目标</h3><TaskStatus status={item.status} /></div>
      <dl className="subscription-facts">
        <div><dt>上游版本</dt><dd className="break-all">{task.revision}</dd></div>
        <div><dt>获取表示</dt><dd>{task.representation}</dd></div>
        <div><dt>内容更新时间</dt><dd>{task.upstream_updated_at ? shanghaiDate(task.upstream_updated_at) : '上游未提供'}</dd></div>
        <div><dt>任务 ID</dt><dd className="break-all">{task.id}</dd></div>
        <div><dt>保存状态</dt><dd>{task.snapshot_status === 'available' ? '快照已固定' : task.snapshot_status === 'pending' ? '等待导出原包' : '缺少有效快照'}</dd></div>
      </dl>
      {sub.isError ? <WorkbenchError error={sub.error} retry={() => void sub.refetch()} /> : blocked && <p className="text-sm text-muted-foreground">{blocked}</p>}
      {cooling && <p className="text-sm text-muted-foreground">限流等待至 {shanghaiDate(retryAfter)}（北京时间）。</p>}
      {acquire.isError && <WorkbenchError error={acquire.error} />}
      {acquire.isSuccess && active(item.status) && <p role="status" className="text-sm">固定获取已排队。</p>}
      <div className="flex flex-wrap gap-2">
        {canRequest && <Button disabled={Boolean(blocked || sub.isError || !valid || cooling || acquire.isPending)} onClick={() => acquire.mutate()}>
          {item.status === 'not_requested' ? '申请固定版本获取' : '重试同一获取任务'}
        </Button>}
        <Button asChild variant="outline"><Link to={`/portal/sources?subscription=${task.subscription_id}`}>查看关联订阅</Link></Button>
      </div>
    </section>
    <section className="subscription-section" aria-label="获取尝试">
      <h3>获取尝试</h3>
      {item.attempts.length ? <ul className="subscription-records">{[...item.attempts].reverse().map(row => <li key={row.id}>
        <div className="flex flex-wrap items-center justify-between gap-2"><span>第 {row.number} 次 · {shanghaiDate(row.created_at)}</span><TaskStatus status={row.status} /></div>
        {row.error_message && <p className="subscription-record-note">{row.error_message}</p>}
        {row.scheduler_run_id && <p className="subscription-record-note break-all">运行 {row.scheduler_run_id}</p>}
      </li>)}</ul> : <p className="text-sm text-muted-foreground">尚未申请获取。</p>}
    </section>
    {version.isError && <section className="subscription-section"><WorkbenchError error={version.error} retry={() => void version.refetch()} /></section>}
    {content && asset === content.asset_id && <section className="subscription-section" aria-label="本次获取的固定原件">
      <h3>本次获取的固定原件</h3>
      <p className="break-all text-sm">v{content.number} · {content.original_filename} · {formatBytes(content.byte_size)}</p>
      <p className="text-sm text-muted-foreground">原件状态：{statusNames[content.status]}</p>
      <p className="break-all text-xs text-muted-foreground">SHA-256 {content.content_sha256}</p>
      <div className="flex flex-wrap gap-2">
        <VersionLink assetId={asset} versionId={content.id} label="查看本次获取版本" />
        {processingFormat(content.original_filename) && <Button asChild size="sm" variant="outline"><Link to={`/portal/quality?asset=${asset}&version=${content.id}`}>打开固定版本的 M3 加工</Link></Button>}
      </div>
    </section>}
    {sub.data && <Delivery assetId={sub.data.asset_id} allowed={sub.data.source_allowed && !sub.isError} />}
  </>
}

export function AcquisitionDetail({ id, onBack }: { id: string; onBack: () => void }) {
  const query = useQuery({
    queryKey: ['acquisition', id],
    queryFn: ({ signal }) => api.acquisition(id, signal),
    refetchInterval: 5000,
  })
  return <>
    <DetailHeader title="获取任务详情" subtitle={query.data && targetName(query.data.task.target)} onBack={onBack} />
    {query.isPending ? <Skeleton className="m-4 h-36" /> : query.isError ? <div className="p-4"><WorkbenchError error={query.error} retry={() => void query.refetch()} /></div> : <AcquisitionActions item={query.data} />}
  </>
}
