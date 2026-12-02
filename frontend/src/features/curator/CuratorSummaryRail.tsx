import { Link } from 'react-router'
import type { CuratorTask } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Separator } from '@/components/ui/separator'
import {
  acquisitionPhaseLabels,
  needKindLabels,
  purposeLabels,
  TERMINAL_ERROR_PHASES,
} from './curator-labels'

function NeedFacts({ task }: { task?: CuratorTask }) {
  const need = task?.need
  const kind = need?.kind ? needKindLabels[need.kind] : '待补充'
  const topic = need?.query?.trim() || (need?.target ? `固定版本 ${need.target.slice(0, 8)}` : '待补充')
  const period = need?.month || (need?.published_since ? `${need.published_since} 起` : '待补充')
  const purpose = need?.purpose ? purposeLabels[need.purpose] : '待补充'
  const extras = [
    ...(need?.columns?.length ? [`必需列：${need.columns.join('、')}`] : []),
    ...(need?.category ? [`类别：${need.category}`] : []),
    ...(need?.split ? [`划分：${need.split}`] : []),
  ]

  return (
    <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1.5 text-sm [overflow-wrap:anywhere]">
      <dt className="text-muted-foreground">类型</dt>
      <dd>{kind}</dd>
      <dt className="text-muted-foreground">主题</dt>
      <dd>{topic}</dd>
      <dt className="text-muted-foreground">期间</dt>
      <dd>{period}</dd>
      <dt className="text-muted-foreground">用途</dt>
      <dd>{purpose}</dd>
      {!!extras.length && (
        <>
          <dt className="text-muted-foreground">约束</dt>
          <dd>{extras.join(' · ')}</dd>
        </>
      )}
    </dl>
  )
}

function TaskSummary({ task }: { task?: CuratorTask }) {
  const acquisition = task?.acquisition
  if (!acquisition) {
    return <p className="text-sm text-muted-foreground">暂无获取任务</p>
  }
  const isError = TERMINAL_ERROR_PHASES.has(acquisition.phase)
  return (
    <div className="flex min-w-0 flex-col gap-2.5 text-sm [overflow-wrap:anywhere]">
      <div className="flex flex-wrap items-center gap-2">
        <Badge
          variant={
            isError
              ? 'destructive'
              : acquisition.phase === 'published_deliverable'
                ? 'default'
                : 'secondary'
          }
        >
          {acquisitionPhaseLabels[acquisition.phase]}
        </Badge>
        {task && <span className="text-xs text-muted-foreground">{task.id.slice(0, 8)}</span>}
      </div>
      <p className="text-muted-foreground">{acquisition.status_detail}</p>
      {(acquisition.acquisition_task_id || acquisition.asset_id) && (
        <div className="flex flex-wrap gap-3 text-xs">
          {acquisition.acquisition_task_id && (
            <Link
              className="underline underline-offset-4"
              to={`/portal/acquisition?task=${acquisition.acquisition_task_id}`}
            >
              获取任务
            </Link>
          )}
          {acquisition.asset_id && acquisition.asset_version_id && (
            <Link
              className="underline underline-offset-4"
              to={`/portal/quality?asset=${acquisition.asset_id}&version=${acquisition.asset_version_id}`}
            >
              加工与质量
            </Link>
          )}
        </div>
      )}
    </div>
  )
}

export function CuratorSummaryRail({ task }: { task?: CuratorTask }) {
  return (
    <>
      <details className="rounded-xl border bg-card px-4 py-3 text-sm lg:hidden">
        <summary className="cursor-pointer font-medium">
          当前需求与获取任务
          {task?.acquisition ? ` · ${acquisitionPhaseLabels[task.acquisition.phase]}` : ''}
        </summary>
        <div className="mt-3 flex flex-col gap-3">
          <NeedFacts task={task} />
          <Separator />
          <TaskSummary task={task} />
        </div>
      </details>

      <aside
        aria-label="当前需求与获取任务"
        className="hidden min-w-0 flex-col gap-4 lg:flex"
      >
        <Card className="gap-3 py-4">
          <CardHeader className="px-4">
            <CardTitle className="text-sm">当前需求</CardTitle>
          </CardHeader>
          <CardContent className="px-4">
            <NeedFacts task={task} />
          </CardContent>
        </Card>
        <Card className="gap-3 py-4">
          <CardHeader className="px-4">
            <CardTitle className="text-sm">获取任务</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 px-4">
            <TaskSummary task={task} />
            {task && (
              <>
                <Separator />
                <p className="text-xs text-muted-foreground">
                  剩余轮次 {task.remaining_turns} · 模型额度 {task.remaining_model_calls}
                </p>
              </>
            )}
          </CardContent>
        </Card>
      </aside>
    </>
  )
}
