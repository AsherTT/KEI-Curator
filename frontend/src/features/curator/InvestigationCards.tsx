import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router'
import { CheckCircle2, ExternalLink, RefreshCw, ShieldCheck, Square } from 'lucide-react'
import type {
  AcquisitionProgress,
  CuratorTask,
  InvestigationCandidate,
  InvestigationResult,
} from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { Separator } from '@/components/ui/separator'
import { Textarea } from '@/components/ui/textarea'
import {
  acquisitionPhaseLabels,
  acquisitionStageIndex,
  CANCELLABLE_ACQUISITION_PHASES,
  connectorLabels,
  licenseStatusLabels,
  TERMINAL_ERROR_PHASES,
} from './curator-labels'

const PROGRESS_STAGES = [
  { step: 1, label: '来源准入' },
  { step: 2, label: '检查获取' },
  { step: 3, label: '质检发布' },
  { step: 4, label: '固定交付' },
] as const

function candidateStatus(
  candidate: InvestigationCandidate,
  proposalSha: string,
  acquisition: AcquisitionProgress | null | undefined,
): string | null {
  if (
    !acquisition ||
    acquisition.proposal_sha256 !== proposalSha ||
    acquisition.candidate_id !== candidate.candidate_id
  ) {
    return null
  }
  if (acquisition.phase === 'awaiting_admission') return null
  return acquisitionPhaseLabels[acquisition.phase]
}

function CandidateCard({
  candidate,
  proposalSha,
  task,
  busy,
  onAdmit,
}: {
  candidate: InvestigationCandidate
  proposalSha: string
  task: CuratorTask
  busy: boolean
  onAdmit: (candidateId: string, licenseName: string, usageNotes: string) => void
}) {
  const [reviewing, setReviewing] = useState(false)
  const [licenseName, setLicenseName] = useState(candidate.license_name ?? '')
  const [usageNotes, setUsageNotes] = useState('内部分析')
  const matchedState = candidateStatus(candidate, proposalSha, task.acquisition)
  const blocked = Boolean(candidate.blocking_reasons?.length) || !candidate.target
  const externalBlocked = task.need?.purpose === 'external'
  const cancelled = task.status === 'cancelled'
  const otherCommitted = Boolean(
    task.acquisition &&
      task.acquisition.proposal_sha256 === proposalSha &&
      task.acquisition.candidate_id &&
      task.acquisition.candidate_id !== candidate.candidate_id &&
      task.acquisition.phase !== 'awaiting_admission' &&
      task.acquisition.phase !== 'cancelled',
  )
  const canReview = !blocked && !matchedState && !externalBlocked && !cancelled && !otherCommitted

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (busy || !licenseName.trim()) return
    onAdmit(candidate.candidate_id, licenseName.trim(), usageNotes.trim())
  }

  return (
    <Card className="min-w-0 gap-4 [overflow-wrap:anywhere]">
      <CardHeader className="gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant={candidate.recommended ? 'default' : 'secondary'}>
            {candidate.recommended ? '推荐首选' : '备选来源'}
          </Badge>
          <Badge variant="outline">{connectorLabels[candidate.connector_kind]}</Badge>
          <Badge
            variant={
              candidate.license_status === 'blocked'
                ? 'destructive'
                : candidate.license_status === 'verified'
                  ? 'secondary'
                  : 'outline'
            }
          >
            {licenseStatusLabels[candidate.license_status]}
          </Badge>
          {matchedState && <Badge variant="default">{matchedState}</Badge>}
        </div>
        <CardTitle className="leading-snug">{candidate.title}</CardTitle>
        <CardDescription>
          {candidate.publisher}
          {candidate.origin_url ? ` · ${candidate.origin_url}` : ''}
        </CardDescription>
      </CardHeader>
      <CardContent className="flex min-w-0 flex-col gap-3 text-sm">
        <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1.5">
          <dt className="text-muted-foreground">覆盖范围</dt>
          <dd>{candidate.coverage}</dd>
          <dt className="text-muted-foreground">许可依据</dt>
          <dd>{candidate.license_name || '上游未明确许可，需人工核实'}</dd>
          <dt className="text-muted-foreground">时效说明</dt>
          <dd>
            {candidate.freshness}
            {candidate.upstream_revision ? ` · 固定版本 ${candidate.upstream_revision}` : ''}
          </dd>
          <dt className="text-muted-foreground">成本说明</dt>
          <dd>{candidate.cost}</dd>
          {!!candidate.quality_risks?.length && (
            <>
              <dt className="text-muted-foreground">质量风险</dt>
              <dd>{candidate.quality_risks.join('；')}</dd>
            </>
          )}
        </dl>
        {!!candidate.gaps?.length && (
          <ul className="ms-5 flex list-disc flex-col gap-1 text-muted-foreground">
            {candidate.gaps.map(gap => (
              <li key={gap}>{gap}</li>
            ))}
          </ul>
        )}
        {!!candidate.blocking_reasons?.length && (
          <Alert variant="destructive">
            <AlertTitle>当前不可准入</AlertTitle>
            <AlertDescription>{candidate.blocking_reasons.join('；')}</AlertDescription>
          </Alert>
        )}
        {reviewing && canReview && (
          <>
            <Separator />
            <form onSubmit={handleSubmit} className="flex flex-col gap-4" aria-label="来源准入核对表单">
              <FieldGroup>
                <Field data-disabled={busy || undefined}>
                  <FieldLabel htmlFor={`admit-license-${candidate.candidate_id}`}>
                    确认许可名称
                  </FieldLabel>
                  <Input
                    id={`admit-license-${candidate.candidate_id}`}
                    value={licenseName}
                    maxLength={200}
                    required
                    disabled={busy}
                    placeholder="例如：Open Government Licence v3.0"
                    onChange={event => setLicenseName(event.target.value)}
                  />
                  <FieldDescription>
                    确认准入仅在平台登记并批准该来源与许可，尚不创建订阅或获取任务。
                  </FieldDescription>
                </Field>
                <Field data-disabled={busy || undefined}>
                  <FieldLabel htmlFor={`admit-usage-${candidate.candidate_id}`}>
                    用途与限制说明（可选）
                  </FieldLabel>
                  <Textarea
                    id={`admit-usage-${candidate.candidate_id}`}
                    rows={2}
                    maxLength={2000}
                    value={usageNotes}
                    disabled={busy}
                    placeholder="记录允许的使用范围与限制"
                    onChange={event => setUsageNotes(event.target.value)}
                  />
                </Field>
              </FieldGroup>
              <div className="flex flex-wrap gap-2">
                <Button type="submit" size="sm" disabled={busy || !licenseName.trim()}>
                  <ShieldCheck data-icon="inline-start" />
                  {busy ? '正在确认准入…' : '确认来源准入'}
                </Button>
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  disabled={busy}
                  onClick={() => setReviewing(false)}
                >
                  收起
                </Button>
              </div>
            </form>
          </>
        )}
      </CardContent>
      {!reviewing && (
        <CardFooter className="flex flex-wrap items-center justify-between gap-2">
          {canReview ? (
            <Button
              type="button"
              size="sm"
              variant={candidate.recommended ? 'default' : 'outline'}
              disabled={busy}
              onClick={() => setReviewing(true)}
            >
              <ShieldCheck data-icon="inline-start" />
              核对来源与许可
            </Button>
          ) : (
            <p className="text-xs text-muted-foreground">
              {matchedState
                ? `当前已进入：${matchedState}`
                : externalBlocked
                  ? '对外用途需先核对授权，当前不能准入。'
                  : cancelled
                    ? '任务已取消，可新建对话重新调查。'
                    : otherCommitted
                      ? '本轮已选定其它候选来源。'
                      : '仅供对比，当前条件不可准入。'}
            </p>
          )}
        </CardFooter>
      )}
    </Card>
  )
}

export function InvestigationPanel({
  investigation,
  task,
  busy,
  cancelling,
  onAdmit,
  onCancel,
}: {
  investigation: InvestigationResult
  task: CuratorTask
  busy: boolean
  cancelling?: boolean
  onAdmit: (candidateId: string, licenseName: string, usageNotes: string) => void
  onCancel?: () => void
}) {
  const canCancelAwaiting = Boolean(
    onCancel &&
      task.status !== 'cancelled' &&
      (!task.acquisition || task.acquisition.phase === 'awaiting_admission'),
  )
  return (
    <section aria-label="外部候选来源比较" className="flex min-w-0 flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-muted-foreground">
        <span>{investigation.summary}</span>
        <div className="flex flex-wrap items-center gap-2">
          <span>提案摘要 {investigation.proposal_sha256.slice(0, 12)}</span>
          {canCancelAwaiting && (
            <Button
              type="button"
              size="sm"
              variant="outline"
              disabled={busy || cancelling}
              onClick={onCancel}
            >
              <Square data-icon="inline-start" />
              {cancelling ? '正在取消…' : '取消任务'}
            </Button>
          )}
        </div>
      </div>
      {investigation.candidates.map(candidate => (
        <CandidateCard
          key={`${investigation.proposal_sha256}:${candidate.candidate_id}`}
          candidate={candidate}
          proposalSha={investigation.proposal_sha256}
          task={task}
          busy={busy}
          onAdmit={onAdmit}
        />
      ))}
    </section>
  )
}

export function AcquisitionConfirmCard({
  task,
  acquisition,
  candidateTitle,
  busy,
  onAcquire,
  onCancel,
}: {
  task: CuratorTask
  acquisition: AcquisitionProgress
  candidateTitle: string
  busy: boolean
  onAcquire: (candidateId: string, schedule: 'manual' | 'daily') => void
  onCancel: () => void
}) {
  const [schedule, setSchedule] = useState<'manual' | 'daily'>(acquisition.schedule ?? 'manual')
  const externalBlocked = task.need?.purpose === 'external'
  const blockedReason = acquisition.blocked_reason?.trim() || null
  const acquireBlocked = externalBlocked || Boolean(blockedReason)
  const candidateId = acquisition.candidate_id

  if (!candidateId) return null

  return (
    <Card className="min-w-0 gap-4 [overflow-wrap:anywhere]" aria-label="确认提交受控获取">
      <CardHeader className="gap-1">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant={blockedReason ? 'destructive' : 'default'}>
            {blockedReason ? '准入受阻' : '来源已准入'}
          </Badge>
          <Badge variant="outline">待确认获取</Badge>
        </div>
        <CardTitle className="leading-snug">提交受控获取任务</CardTitle>
        <CardDescription>{candidateTitle}</CardDescription>
      </CardHeader>
      <CardContent className="flex min-w-0 flex-col gap-4 text-sm">
        <p className="text-muted-foreground">{acquisition.status_detail}</p>
        <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1.5">
          <dt className="text-muted-foreground">已准入来源</dt>
          <dd>{acquisition.admitted_source_id ?? '已绑定'}</dd>
          <dt className="text-muted-foreground">交付规则</dt>
          <dd>平台按 M4 流程检查与取回原件，经质量核对并正式发布后才交付固定证据。</dd>
        </dl>
        <FieldGroup>
          <Field data-disabled={busy || acquireBlocked || undefined}>
            <FieldLabel htmlFor="curator-acquire-schedule">更新计划</FieldLabel>
            <NativeSelect
              id="curator-acquire-schedule"
              value={schedule}
              disabled={busy || acquireBlocked}
              onChange={event => setSchedule(event.target.value === 'daily' ? 'daily' : 'manual')}
            >
              <NativeSelectOption value="manual">单次受控获取（手动计划）</NativeSelectOption>
              <NativeSelectOption value="daily">每日受控检查（每日计划）</NativeSelectOption>
            </NativeSelect>
          </Field>
        </FieldGroup>
        {externalBlocked && (
          <Alert variant="destructive">
            <AlertTitle>用途已变更为对外发布</AlertTitle>
            <AlertDescription>对外交付需另行核对授权，当前不能提交受控获取。</AlertDescription>
          </Alert>
        )}
        {blockedReason && (
          <Alert variant="destructive" role="alert">
            <AlertTitle>当前不可提交受控获取</AlertTitle>
            <AlertDescription>{blockedReason}</AlertDescription>
          </Alert>
        )}
      </CardContent>
      <CardFooter className="flex flex-wrap gap-2">
        <Button
          type="button"
          size="sm"
          disabled={busy || acquireBlocked}
          onClick={() => onAcquire(candidateId, schedule)}
        >
          <CheckCircle2 data-icon="inline-start" />
          {busy ? '正在提交获取…' : '提交获取任务'}
        </Button>
        <Button type="button" size="sm" variant="outline" disabled={busy} onClick={onCancel}>
          <Square data-icon="inline-start" />
          取消任务
        </Button>
      </CardFooter>
    </Card>
  )
}

export function AcquisitionProgressCard({
  acquisition,
  candidateTitle,
  refreshing,
  cancelling,
  onRefresh,
  onCancel,
}: {
  acquisition: AcquisitionProgress
  candidateTitle?: string
  refreshing: boolean
  cancelling: boolean
  onRefresh: () => void
  onCancel: () => void
}) {
  const stage = acquisitionStageIndex(acquisition.phase)
  const isError = TERMINAL_ERROR_PHASES.has(acquisition.phase)
  const canCancel = CANCELLABLE_ACQUISITION_PHASES.has(acquisition.phase)

  return (
    <Card className="min-w-0 gap-4 [overflow-wrap:anywhere]" aria-label="获取任务进度">
      <CardHeader className="gap-1.5">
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
          {acquisition.schedule && (
            <Badge variant="outline">
              {acquisition.schedule === 'daily' ? '每日计划' : '单次计划'}
            </Badge>
          )}
        </div>
        <CardTitle className="leading-snug">
          {candidateTitle ? `受控获取 · ${candidateTitle}` : '受控获取进度'}
        </CardTitle>
        <CardDescription>{acquisition.status_detail}</CardDescription>
      </CardHeader>
      <CardContent className="flex min-w-0 flex-col gap-3 text-sm">
        <ol className="flex flex-wrap gap-2" aria-label="处理阶段">
          {PROGRESS_STAGES.map(item => {
            const reached = stage >= item.step
            const active = stage === item.step
            return (
              <li key={item.step}>
                <Badge
                  variant={
                    active && isError
                      ? 'destructive'
                      : reached
                        ? 'default'
                        : 'outline'
                  }
                >
                  {item.step}. {item.label}
                </Badge>
              </li>
            )
          })}
        </ol>
        {acquisition.blocked_reason && (
          <Alert variant="destructive" role="alert">
            <AlertTitle>当前阻断说明</AlertTitle>
            <AlertDescription>{acquisition.blocked_reason}</AlertDescription>
          </Alert>
        )}
        <div className="flex flex-wrap gap-2">
          {acquisition.acquisition_task_id && (
            <Button variant="outline" size="sm" asChild>
              <Link to={`/portal/acquisition?task=${acquisition.acquisition_task_id}`}>
                <ExternalLink data-icon="inline-start" />
                查看获取任务
              </Link>
            </Button>
          )}
          {acquisition.subscription_id && (
            <Button variant="outline" size="sm" asChild>
              <Link to={`/portal/sources?subscription=${acquisition.subscription_id}`}>
                <ExternalLink data-icon="inline-start" />
                查看订阅
              </Link>
            </Button>
          )}
          {acquisition.asset_id && acquisition.asset_version_id && (
            <>
              <Button variant="outline" size="sm" asChild>
                <Link
                  to={`/portal/quality?asset=${acquisition.asset_id}&version=${acquisition.asset_version_id}`}
                >
                  <ExternalLink data-icon="inline-start" />
                  前往加工与质量
                </Link>
              </Button>
              <Button variant="outline" size="sm" asChild>
                <Link
                  to={`/portal/assets?asset=${acquisition.asset_id}&version=${acquisition.asset_version_id}`}
                >
                  <ExternalLink data-icon="inline-start" />
                  查看资产版本
                </Link>
              </Button>
            </>
          )}
        </div>
      </CardContent>
      <CardFooter className="flex flex-wrap gap-2">
        <Button type="button" size="sm" variant="outline" disabled={refreshing} onClick={onRefresh}>
          <RefreshCw data-icon="inline-start" />
          {refreshing ? '正在刷新…' : '刷新任务进度'}
        </Button>
        {canCancel && (
          <Button type="button" size="sm" variant="outline" disabled={cancelling} onClick={onCancel}>
            <Square data-icon="inline-start" />
            {cancelling ? '正在取消…' : '取消任务'}
          </Button>
        )}
      </CardFooter>
    </Card>
  )
}
