import { useEffect, useId, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '@/api/client'
import type { ProcessingAttemptRead, ProcessingRunRead } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { DialogShell } from '@/features/catalog/DialogShell'
import { formatBytes, formatDate } from '@/features/catalog/format'
import { AttemptReview, emptyReviewDraft } from './AttemptReview'
import type { ReviewDraft } from './AttemptReview'
import { EvidenceCanvas } from './EvidenceCanvas'
import type { EvidenceTarget } from './EvidenceCanvas'
import { attemptNames, JsonBlock, PositionSummary, ReadError, refreshProcessing } from './shared'

function ArtifactPanel({ attempt, canRead, artifactId, target, onSelect }: { attempt: ProcessingAttemptRead; canRead: boolean; artifactId: string; target: EvidenceTarget | null; onSelect: (id: string) => void }) {
  const id = useId()
  const [reading, setReading] = useState(false)
  const artifact = attempt.artifacts.find(item => item.id === artifactId) ?? attempt.artifacts[0]
  return <div className="processing-artifacts">
    {!canRead && <Alert><AlertTitle>来源许可尚未确认或已撤销</AlertTitle><AlertDescription>历史仍可查看；受控内容需要当前来源许可。</AlertDescription></Alert>}
    {!artifact ? <p className="processing-empty">本次尚无已登记产物；失败尝试不会借用其他尝试的文件。</p> : <>
      <div className="processing-artifact-toolbar"><Field><FieldLabel htmlFor={id}>当前产物</FieldLabel><NativeSelect id={id} value={artifact.id} onChange={event => { onSelect(event.target.value); setReading(false) }}>{attempt.artifacts.map(item => <NativeSelectOption key={item.id} value={item.id}>{item.name} · {formatBytes(item.byte_size)}</NativeSelectOption>)}</NativeSelect></Field><Button variant="outline" size="sm" aria-label={`读取核对证据 ${artifact.name}`} disabled={!artifact.available || !canRead} onClick={() => setReading(true)}>读取核对证据</Button></div>
      {artifact.availability_error && <p className="text-sm text-destructive">{artifact.availability_error}</p>}
      {canRead && artifact.available && (reading || target) ? <><Button className="self-start" size="sm" variant="ghost" onClick={() => { setReading(false); onSelect(artifact.id) }}>关闭核对证据</Button><EvidenceCanvas key={artifact.id} artifact={artifact} target={target} /></> : <div className="processing-empty"><h3>固定产物，受控读取</h3><p>选择产物读取证据，或从核对项打开对应的报告节点。</p></div>}
      <details className="processing-artifact-lineage"><summary>来源定位与血缘 · {artifact.name}</summary><p className="mt-3 text-xs break-all">尝试 {attempt.id} → 产物 {artifact.id}<br />SHA-256 {artifact.content_sha256} · {artifact.media_type}</p><PositionSummary value={artifact.source_locator} /></details>
    </>}
  </div>
}
function RunRecord({ run }: { run: ProcessingRunRead }) {
  return <div className="space-y-4"><dl className="grid gap-3 text-sm sm:grid-cols-2"><div><dt className="text-muted-foreground">固定输入版本</dt><dd className="break-all">{run.version_id}</dd></div><div><dt className="text-muted-foreground">固定输入大小</dt><dd>{formatBytes(run.input_byte_size)}</dd></div><div className="sm:col-span-2"><dt className="text-muted-foreground">输入 SHA-256</dt><dd className="break-all">{run.input_sha256}</dd></div><div><dt className="text-muted-foreground">处理器 / 规则</dt><dd>{run.processor_name}@{run.processor_version} / {run.rule_version}</dd></div><div><dt className="text-muted-foreground">模型与 revision</dt><dd className="break-all">{run.model_name ?? '未使用模型'} · {run.model_revision ?? '未登记 revision'}</dd></div><div className="sm:col-span-2"><dt className="text-muted-foreground">配置 SHA-256</dt><dd className="break-all">{run.config_sha256}</dd></div></dl><h3 className="text-sm font-medium">固定配置</h3><JsonBlock value={run.config} /><p className="text-sm text-muted-foreground">调整配置需新建任务。重试沿用本任务固定输入和配置，仅增加新尝试。</p></div>
}

export function RunDetail({ runId, sourceId, canRead, onClose, onRefreshSource, initialAttemptId,
  filename, versionNumber, context, inline = false }: {
  inline?: boolean
  filename: string
  context?: ReactNode
  versionNumber: number
  initialAttemptId?: string
  runId: string
  sourceId: string
  canRead: boolean
  onClose: () => void
  onRefreshSource: () => void
}) {
  const id = useId()
  const client = useQueryClient()
  const runQuery = useQuery({
    queryKey: ['processing-run', runId],
    queryFn: ({ signal }) => api.processingRun(runId, signal),
    staleTime: 0,
    refetchInterval: query => ['queued', 'running'].includes(query.state.data?.status ?? '') ? 3000 : false,
  })
  const [attemptId, setAttemptId] = useState(initialAttemptId ?? '')
  const [epoch, setEpoch] = useState(0)
  const [tab, setTab] = useState('artifacts')
  const [pane, setPane] = useState('inspector')
  const [inspector, setInspector] = useState('review')
  const [expanded, setExpanded] = useState(false)
  const [artifactId, setArtifactId] = useState('')
  const [target, setTarget] = useState<EvidenceTarget | null>(null)
  const [origin, setOrigin] = useState<{ id: string; tab: string } | null>(null)
  const [restoreFocus, setRestoreFocus] = useState<string | null>(null)
  const [drafts, setDrafts] = useState<Record<string, ReviewDraft>>({})
  const scrollPositions = useRef<Record<string, number>>({})
  const run = runQuery.data
  const attempt = attemptId ? run?.attempts.find(item => item.id === attemptId) : run?.attempts.at(-1)
  const revision = run?.attempts.map(item => [item.id, item.status, item.finished_at ?? ''].join(':')).join('|') ?? ''
  const stateQuery = useQuery({
    queryKey: ['release-state', runId, revision],
    queryFn: ({ signal }) => api.releaseState(runId, signal),
    enabled: Boolean(run),
    staleTime: 0,
  })
  const state = stateQuery.data?.attempts.find(item => item.attempt_id === attempt?.id)
  const draftKey = state ? state.attempt_id + ':' + state.evidence_sha256 : ''
  const qualityArtifact = attempt?.artifacts.find(item => item.name.includes('quality') && item.media_type.includes('json'))
  const canLocate = Boolean(canRead && qualityArtifact?.available)
  const loading = runQuery.isPending || stateQuery.isFetching
  const automaticStatus = runQuery.isError || stateQuery.isError ? undefined : state?.automatic_status

  const retry = useMutation({
    mutationFn: () => api.retryProcessing(runId),
    onSuccess: async result => {
      selectAttempt(result.attempts.at(-1)?.id ?? '')
      await refreshProcessing(client)
    },
  })

  useEffect(() => {
    if (!restoreFocus) return
    const frame = requestAnimationFrame(() => {
      document.getElementById(restoreFocus)?.focus()
      setRestoreFocus(null)
    })
    return () => cancelAnimationFrame(frame)
  }, [restoreFocus])

  function selectAttempt(value: string) {
    setAttemptId(value)
    setArtifactId('')
    setTarget(null)
    setOrigin(null)
    setEpoch(count => count + 1)
  }

  function refresh() {
    setEpoch(count => count + 1)
    client.removeQueries({ queryKey: ['review-content'] })
    void runQuery.refetch()
    void stateQuery.refetch()
    onRefreshSource()
  }

  function locate(requirementId: string, label: string, originId: string) {
    if (!qualityArtifact || !canLocate) return
    const [kind, index] = requirementId.split('/')
    const section = kind === 'issue' ? 'issues' : kind === 'candidate' ? 'duplicate_candidates' : 'manual_checks'
    const pointer = kind === 'manual' && run?.processor_name === 'detection-package'
      ? '/scope'
      : '/' + section + '/' + index
    setArtifactId(qualityArtifact.id)
    setTarget({ pointer, label })
    setOrigin({ id: originId, tab: inspector })
    setTab('artifacts')
    setPane('content')
  }

  function backToItem() {
    if (!origin) return
    setOrigin(null)
    setPane('inspector')
    setInspector(origin.tab)
    setRestoreFocus(origin.id)
  }

  const controls = run && (
    <div className="processing-attempt-toolbar">
      <Field>
        <FieldLabel htmlFor={id}>当前运行尝试</FieldLabel>
        <NativeSelect id={id} value={attempt?.id ?? ''} onChange={event => selectAttempt(event.target.value)}>
          {run.attempts.map(item => <NativeSelectOption key={item.id} value={item.id}>
            第 {item.number} 次 · {attemptNames[item.status]} · {item.id}
          </NativeSelectOption>)}
        </NativeSelect>
      </Field>
      <div className="flex flex-wrap gap-2">
        <Button size="sm" variant="outline" onClick={refresh} disabled={runQuery.isFetching || stateQuery.isFetching}>刷新任务状态</Button>
        {['failed', 'interrupted'].includes(run.status) && <Button size="sm" variant="outline" disabled={retry.isPending} onClick={() => retry.mutate()}>{retry.isPending ? '正在加入重试…' : '重试固定配置'}</Button>}
      </div>
    </div>
  )
  const badges = <>
    {attempt && <Badge variant={attempt.status === 'failed' ? 'destructive' : 'outline'}>{attemptNames[attempt.status]}</Badge>}
    <Badge variant={automaticStatus === 'blocked' ? 'destructive' : 'secondary'}
      className="processing-gate" data-state={loading ? 'loading' : automaticStatus}>
      {loading ? '正在读取自动门禁' : automaticStatus === 'passed' ? '自动检查通过' :
        automaticStatus === 'blocked' ? '自动检查阻断' : '自动门禁暂未读取'}
    </Badge>
  </>

  const content = <>
    <details className="processing-context" open={run && attempt?.status !== 'succeeded' ? true : undefined}>
      <summary>加工上下文</summary>
      <div className="processing-context-controls">{context}{controls}</div>
    </details>
    {runQuery.isPending ? <Skeleton className="h-60 w-full" /> : runQuery.isError ? <ReadError error={runQuery.error} retry={refresh} /> : run && <>
      {(run.status === 'queued' || run.status === 'running') && <Alert>
        <AlertTitle>{run.status === 'queued' ? '已加入队列，等待本机执行' : '正在运行，尚不能核对发布'}</AlertTitle>
        <AlertDescription><details><summary>本机执行入口</summary><code className="text-xs break-all">.\\scripts\\backend.ps1 -Action process -RunId {run.id}</code></details></AlertDescription>
      </Alert>}
      {retry.isSuccess && <p role="status" className="text-sm">重试已加入加工队列。</p>}
      {retry.isError && <ReadError error={retry.error} />}
      {!attempt && <p role="status" className="text-sm text-muted-foreground">{attemptId ? '此任务找不到指定运行尝试。' : '此任务尚无运行尝试。'}</p>}
      {attempt && <>
        <ToggleGroup type="single" value={pane} onValueChange={value => { if (value) setPane(value) }}
          variant="outline" className="processing-mobile-switch" aria-label="工作区视图">
          <ToggleGroupItem value="content">证据</ToggleGroupItem>
          <ToggleGroupItem value="inspector">核对项</ToggleGroupItem>
        </ToggleGroup>
        <div className="processing-workbench" data-active-pane={pane}>
          <section className="processing-content" aria-label="加工内容" onKeyDown={event => {
            if (event.key === 'Escape' && origin && !event.defaultPrevented) {
              event.preventDefault()
              event.stopPropagation()
              backToItem()
            }
          }}>
            <Tabs value={tab} onValueChange={setTab} className="processing-pane-tabs">
              <div className="processing-tabbar processing-evidence-tabbar">
                <TabsList aria-label="加工任务详情">
                  <TabsTrigger value="artifacts">产物与血缘</TabsTrigger>
                  <TabsTrigger value="input">输入与配置</TabsTrigger>
                  <TabsTrigger value="attempts">尝试记录</TabsTrigger>
                </TabsList>
                {origin && <Button size="sm" variant="outline" onClick={backToItem}>返回核对项</Button>}
              </div>
              <TabsContent value="artifacts" className="processing-pane-scroll" data-evidence-scroll>
                <ArtifactPanel key={[attempt.id, epoch, canRead].join(':')} attempt={attempt}
                  canRead={canRead} artifactId={artifactId} target={target}
                  onSelect={value => { setArtifactId(value); setTarget(null); setOrigin(null) }} />
              </TabsContent>
              <TabsContent value="input" className="processing-pane-scroll processing-content-body"><RunRecord run={run} /></TabsContent>
              <TabsContent value="attempts" className="processing-pane-scroll processing-content-body">
                {run.attempts.map(item => <section key={item.id} className="processing-attempt-record">
                  <h3>第 {item.number} 次 · {attemptNames[item.status]}</h3>
                  <p className="text-xs break-all text-muted-foreground">{item.id}</p>
                  <p className="text-sm text-muted-foreground">创建 {formatDate(item.created_at)} · 启动 {formatDate(item.started_at)} · 结束 {formatDate(item.finished_at)}</p>
                  {item.error_code && <p className="text-sm text-destructive">{item.error_code} · {item.error_message}</p>}
                  <details><summary>实际运行资源</summary><JsonBlock value={item.resources} /></details>
                </section>)}
              </TabsContent>
            </Tabs>
          </section>
          <aside className="processing-inspector" aria-label="问题与核对">
            <Tabs value={inspector} onValueChange={setInspector} className="processing-pane-tabs">
              <div className="processing-tabbar">
                <TabsList aria-label="检查面板">
                  <TabsTrigger value="review">核对与发布</TabsTrigger>
                  <TabsTrigger value="issues">问题与定位</TabsTrigger>
                </TabsList>
              </div>
              <TabsContent value="review" className="processing-review-pane">
                {stateQuery.isPending ? <Skeleton className="m-3 h-36" /> :
                 stateQuery.isError ? <ReadError error={stateQuery.error} retry={() => void stateQuery.refetch()} /> :
                 state ? <AttemptReview key={draftKey} id={id + '-review'} state={state} attempt={attempt} run={run} sourceId={sourceId}
                    canLocate={canLocate} onLocate={locate}
                    draft={drafts[draftKey] ?? emptyReviewDraft}
                    onEdit={update => setDrafts(previous => ({ ...previous, [draftKey]: update(previous[draftKey] ?? emptyReviewDraft) }))}
                    scrollPosition={scrollPositions.current[draftKey] ?? 0}
                    onScroll={position => { scrollPositions.current[draftKey] = position }} /> :
                  <p className="p-4 text-sm text-muted-foreground">请刷新以读取当前尝试的核对门禁。</p>}
              </TabsContent>
              <TabsContent value="issues" className="processing-pane-scroll processing-inspector-body">
                {attempt.error_code && <Alert variant="destructive"><AlertTitle>{attempt.error_code}</AlertTitle><AlertDescription>{attempt.error_message}</AlertDescription></Alert>}
                {stateQuery.isError ? <ReadError error={stateQuery.error} retry={() => void stateQuery.refetch()} /> :
                  stateQuery.isPending ? <Skeleton className="h-24 w-full" /> : state ? <>
                    <h3>自动发布门禁 · {state.automatic_status === 'passed' ? '通过' : '阻断'}</h3>
                    {state.blockers.map((blocker, index) => <p key={index} className="text-sm text-destructive">{blocker}</p>)}
                    <h3>待核对问题与位置 · {state.requirements.length}</h3>
                    <ul className="processing-issues">
                      {state.requirements.map((item, index) => {
                        const trigger = id + '-issue-' + index
                        return <li key={item.id}>
                          <p className="text-sm font-medium">{item.detail}</p>
                          <PositionSummary value={item.location} />
                          <Button id={trigger} variant="outline" size="sm" disabled={!canLocate} onClick={() => locate(item.id, item.detail, trigger)}>定位结构化证据</Button>
                        </li>
                      })}
                    </ul>
                  </> : <p className="text-sm text-muted-foreground">当前尝试尚无发布状态。</p>}
                <details><summary>原始自动检查报告</summary><JsonBlock value={attempt.quality_report} label="自动检查报告" /></details>
              </TabsContent>
            </Tabs>
          </aside>
        </div>
      </>}
    </>}
  </>

  const modal = (expanded || !inline) && <DialogShell title="加工核对工作区"
    subtitle={<><span>{filename} · 固定版本 v{versionNumber}{attempt && ' · 第 ' + attempt.number + ' 次尝试'}</span>{badges}</>}
    className="processing-workspace-dialog sm:max-w-[1440px]"
    onEscapeKeyDown={event => {
      if (origin && event.target instanceof HTMLElement && event.target.closest('.processing-content')) {
        event.preventDefault()
        backToItem()
      }
    }}
    onClose={inline ? () => setExpanded(false) : onClose}>
    <section className="processing-run-detail" aria-label="弹窗加工核对">{content}</section>
  </DialogShell>

  if (!inline) return modal
  return <section className="processing-run-detail" aria-label={'加工任务 ' + runId}>
    <div className="processing-run-header">
      <div className="min-w-0">
        <p className="text-xs text-muted-foreground">固定版本 v{versionNumber}{attempt && ' · 第 ' + attempt.number + ' 次尝试'}</p>
        <h3 className="break-all text-lg font-semibold sm:text-2xl">{filename}</h3>
      </div>
      <div className="processing-run-badges">
        {badges}
        <Button size="sm" variant="outline" onClick={() => setExpanded(true)}>在弹窗中核对</Button>
      </div>
    </div>
    {expanded ? modal : content}
  </section>
}
