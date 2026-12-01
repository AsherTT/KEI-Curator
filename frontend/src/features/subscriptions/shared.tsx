import { useEffect, useState, type ReactNode } from 'react'
import { Link } from 'react-router'
import { ArrowLeft, RefreshCw } from 'lucide-react'
import { errorMessage, type Acquisition, type Subscription, type SubscriptionCreate, type SubscriptionOptions } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

export const sourceTypes = {
  official_http: '官方来源',
  huggingface: 'Hugging Face',
  roboflow: 'Roboflow',
} as const

const statusText: Record<Acquisition['status'], string> = {
  not_requested: '等待获取申请',
  queued: '排队中',
  running: '执行中',
  succeeded: '成功',
  failed: '失败',
  interrupted: '已中断',
}

export function active(status?: Acquisition['status']) {
  return status === 'queued' || status === 'running'
}

export function TaskStatus({ status, outcome }: { status: Acquisition['status']; outcome?: 'changed' | 'unchanged' | null }) {
  const label = outcome === 'changed' ? '发现变化' : outcome === 'unchanged' ? '无变化' : statusText[status]
  return <Badge variant={status === 'failed' ? 'destructive' : active(status) ? 'secondary' : 'outline'}>{label}</Badge>
}

export function targetName(target: SubscriptionCreate['target']) {
  switch (target.kind) {
    case 'official_http': return target.resource
    case 'huggingface': return `${target.repo_id} · ${target.path} · ${target.revision ?? 'main'}`
    case 'roboflow': return `${target.workspace}/${target.project} · ${target.format === 'yolov5' ? 'YOLOv5' : 'COCO'}`
  }
}

const clock = new Intl.DateTimeFormat('zh-CN', { timeZone: 'Asia/Shanghai', dateStyle: 'short', timeStyle: 'short' })

export function shanghaiDate(value?: string | null) {
  return value ? clock.format(new Date(value)) : '—'
}

export function latestDeadline(...dates: (string | null | undefined)[]) {
  return dates.reduce<string | undefined>((latest, date) =>
    date && (!latest || Date.parse(date) > Date.parse(latest)) ? date : latest, undefined)
}

export function useCooling(deadline?: string) {
  const [time, setTime] = useState(Date.now)
  useEffect(() => {
    if (!deadline) return
    const delay = Date.parse(deadline) - Date.now()
    if (delay <= 0) return
    const timer = window.setTimeout(() => setTime(Date.now()), Math.min(delay + 20, 2 ** 31 - 1))
    return () => window.clearTimeout(timer)
  }, [deadline, time])
  return Boolean(deadline && Date.parse(deadline) > Math.max(Date.now(), time))
}

export function connectionBlock(subscription: Subscription, options?: SubscriptionOptions) {
  if (!subscription.source_allowed) return '来源许可当前不允许检查或获取。'
  if (subscription.connector_status === 'ready') return null
  if (subscription.target.kind === 'roboflow' && options?.roboflow_configured === false) return '缺少 Roboflow 凭据，暂不能检查或获取。'
  return '来源、资产或连接配置尚未就绪。'
}

export function WorkbenchError({ error, retry, title = '操作暂未完成' }: { error: unknown; retry?: () => void; title?: string }) {
  return <Alert variant="destructive">
    <AlertTitle>{title}</AlertTitle>
    <AlertDescription>
      <p>{errorMessage(error)}</p>
      {retry && <Button size="sm" variant="outline" onClick={retry}><RefreshCw data-icon="inline-start" />重新读取</Button>}
    </AlertDescription>
  </Alert>
}

export function Pages({ offset, limit, count, more, onChange }: { offset: number; limit: number; count: number; more: boolean; onChange: (next: number) => void }) {
  if (!offset && !more) return null
  return <nav className="subscription-pagination" aria-label="列表分页">
    <span>{count ? `第 ${offset + 1}–${offset + count} 项` : '此页暂无记录'}</span>
    <div className="flex gap-2">
      <Button size="sm" variant="outline" disabled={!offset} onClick={() => onChange(Math.max(0, offset - limit))}>上一页</Button>
      <Button size="sm" variant="outline" disabled={!more} onClick={() => onChange(offset + limit)}>下一页</Button>
    </div>
  </nav>
}

export function DetailHeader({ title, subtitle, onBack }: { title: ReactNode; subtitle?: ReactNode; onBack: () => void }) {
  return <header className="subscription-detail-header">
    <Button variant="ghost" size="sm" onClick={onBack}><ArrowLeft data-icon="inline-start" />返回列表</Button>
    <h2 className="break-words text-lg font-semibold" tabIndex={-1} data-detail-heading>{title}</h2>
    {subtitle && <p className="break-all text-sm text-muted-foreground">{subtitle}</p>}
  </header>
}

export function assetLink(assetId: string, versionId?: string) {
  const params = new URLSearchParams({ asset: assetId })
  if (versionId) params.set('version', versionId)
  return `/portal/assets?${params}`
}

export function VersionLink({ assetId, versionId, label = '查看资产与版本' }: { assetId: string; versionId?: string | null; label?: string }) {
  return <Button asChild size="sm" variant="outline"><Link to={assetLink(assetId, versionId ?? undefined)}>{label}</Link></Button>
}
