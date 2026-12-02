import { useCallback, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { ArrowDown, ArrowUp, Download, MessageSquarePlus, Sparkles, Square } from 'lucide-react'
import { ApiError, api, downloadCuratorEvidence, errorMessage } from '@/api/client'
import type {
  CuratorAcquireRequest,
  CuratorAdmitRequest,
  CuratorRequest,
  CuratorTask,
} from '@/api/client'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Bubble, BubbleContent } from '@/components/ui/bubble'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import {
  Empty,
  EmptyContent,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from '@/components/ui/empty'
import { Field, FieldLabel } from '@/components/ui/field'
import { Message, MessageContent, MessageHeader } from '@/components/ui/message'
import {
  MessageScroller,
  MessageScrollerButton,
  MessageScrollerContent,
  MessageScrollerItem,
  MessageScrollerProvider,
  MessageScrollerViewport,
} from '@/components/ui/message-scroller'
import { Textarea } from '@/components/ui/textarea'
import {
  ACTIVE_ACQUISITION_PHASES,
  acquisitionPhaseLabels,
  isModelTurnInFlight,
  taskStatusLabels,
  turnActionLabels,
  turnStatusLabel,
} from './curator-labels'
import {
  CuratorSessionGuard,
  executeCuratorCancel,
  executeCuratorDownload,
  executeCuratorPollTick,
  executeCuratorRefresh,
  executeCuratorSubmit,
  failedFollowupSummary,
  investigationAnchorIndex,
  isCuratorMessageLimited,
  isCuratorModelBudgetExhaustedOnBoundTask,
} from './curator-session-guard'
import type { CuratorTurnItem } from './curator-session-guard'
import { CuratorSummaryRail } from './CuratorSummaryRail'
import { EvidenceCard } from './EvidenceCard'
import {
  AcquisitionConfirmCard,
  AcquisitionProgressCard,
  InvestigationPanel,
} from './InvestigationCards'

const STORAGE_KEY = 'kei.curator.task.v1'

const QUICK_PROMPTS = [
  '帮我查一份 2026 年 8 月的内部分析用结构化表格',
  '检索已发布文档中关于版本质量与发布的依据',
  '请找英国商业人口的官方统计表，仅用于内部分析。',
] as const

type PendingAction =
  | { kind: 'admit'; body: CuratorAdmitRequest }
  | { kind: 'acquire'; body: CuratorAcquireRequest }

function rememberTask(id: string | null) {
  if (id) sessionStorage.setItem(STORAGE_KEY, id)
  else sessionStorage.removeItem(STORAGE_KEY)
}

function replyFor(task: CuratorTask): string {
  if (task.result?.question) return task.result.question
  if (task.reason) return task.reason
  if (task.acquisition && task.acquisition.phase !== 'awaiting_admission') {
    return task.acquisition.status_detail || acquisitionPhaseLabels[task.acquisition.phase]
  }
  if (task.investigation && task.status === 'needs_authorization') {
    return task.investigation.summary || taskStatusLabels[task.status]
  }
  return taskStatusLabels[task.status]
}

function selectedCandidateTitle(task: CuratorTask): string {
  const candidateId = task.acquisition?.candidate_id
  if (!candidateId) return '已选来源'
  const match = task.investigation?.candidates.find(item => item.candidate_id === candidateId)
  return match?.title ?? candidateId
}

function HistoricalReply({ text }: { text: string }) {
  return (
    <Message className="min-w-0">
      <MessageContent className="min-w-0 grow">
        <MessageHeader>Curator</MessageHeader>
        <Bubble variant="ghost" className="max-w-full">
          <BubbleContent className="whitespace-pre-wrap [overflow-wrap:anywhere]">
            {text}
          </BubbleContent>
        </Bubble>
      </MessageContent>
    </Message>
  )
}

function LiveReply({
  task,
  turn,
  showInvestigation,
  mutating,
  confirming,
  refreshing,
  cancelling,
  downloading,
  onAdmit,
  onAcquire,
  onRefresh,
  onCancel,
  onDownload,
}: {
  task: CuratorTask
  turn?: CuratorTurnItem
  showInvestigation: boolean
  mutating: boolean
  confirming: boolean
  refreshing: boolean
  cancelling: boolean
  downloading: boolean
  onAdmit: (candidateId: string, licenseName: string, usageNotes: string) => void
  onAcquire: (candidateId: string, schedule: 'manual' | 'daily') => void
  onRefresh: () => void
  onCancel: () => void
  onDownload: () => void
}) {
  const evidence = task.result?.evidence ?? []
  const acquisition = task.acquisition
  const candidateTitle = selectedCandidateTitle(task)
  const followupFailure = failedFollowupSummary(task, turn)
  const showConfirmCard = acquisition?.phase === 'source_admitted'
  const showProgressCard = Boolean(
    acquisition &&
      acquisition.phase !== 'awaiting_admission' &&
      acquisition.phase !== 'source_admitted',
  )

  return (
    <Message className="min-w-0">
      <MessageContent className="min-w-0 grow gap-3">
        <MessageHeader>Curator</MessageHeader>
        {followupFailure && (
          <Alert variant="destructive" role="alert">
            <AlertDescription>{followupFailure}</AlertDescription>
          </Alert>
        )}
        <Bubble variant="ghost" className="max-w-full">
          <BubbleContent className="whitespace-pre-wrap [overflow-wrap:anywhere]" role="status">
            {replyFor(task)}
          </BubbleContent>
        </Bubble>
        {!!task.result?.gaps?.length && (
          <ul className="ms-5 list-disc text-sm text-muted-foreground">
            {task.result.gaps.map(gap => (
              <li key={gap}>{gap}</li>
            ))}
          </ul>
        )}
        {showInvestigation && task.investigation && (
          <InvestigationPanel
            investigation={task.investigation}
            task={task}
            busy={confirming || cancelling}
            cancelling={cancelling}
            onAdmit={onAdmit}
            onCancel={onCancel}
          />
        )}
        {showConfirmCard && acquisition && (
          <AcquisitionConfirmCard
            task={task}
            acquisition={acquisition}
            candidateTitle={candidateTitle}
            busy={confirming || cancelling}
            onAcquire={onAcquire}
            onCancel={onCancel}
          />
        )}
        {showProgressCard && acquisition && (
          <AcquisitionProgressCard
            acquisition={acquisition}
            candidateTitle={candidateTitle}
            refreshing={refreshing}
            cancelling={cancelling}
            onRefresh={onRefresh}
            onCancel={onCancel}
          />
        )}
        {evidence.map(item => (
          <EvidenceCard
            key={item.kind === 'document' ? item.citation.id : item.result.result_sha256}
            evidence={item}
          />
        ))}
        {task.evidence_url && (
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="w-fit"
            disabled={downloading || mutating}
            onClick={onDownload}
          >
            <Download data-icon="inline-start" />
            {downloading ? '校验下载中…' : '下载固定证据'}
          </Button>
        )}
      </MessageContent>
    </Message>
  )
}

export function CuratorPage() {
  const input = useRef<HTMLTextAreaElement>(null)
  const guard = useRef(new CuratorSessionGuard())
  const [id, setId] = useState(() => sessionStorage.getItem(STORAGE_KEY))
  const [task, setTask] = useState<CuratorTask | undefined>()
  const [draft, setDraft] = useState('')
  const [pending, setPending] = useState<CuratorRequest | null>(null)
  const [pendingAction, setPendingAction] = useState<PendingAction | null>(null)
  const [sending, setSending] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [refreshing, setRefreshing] = useState(false)
  const [stopping, setStopping] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const [fetchError, setFetchError] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)

  const loading = !!id && !task && !fetchError
  const modelInFlight = isModelTurnInFlight(task)
  const acquisitionPhase = task?.acquisition?.phase
  const activeAcquisition = Boolean(
    acquisitionPhase && ACTIVE_ACQUISITION_PHASES.has(acquisitionPhase),
  )
  const limited = isCuratorMessageLimited(task)
  const modelBudgetNotice = isCuratorModelBudgetExhaustedOnBoundTask(task)
  const turns = task?.turns ?? []
  const lastIndex = turns.length - 1
  const anchorMessageIndex = investigationAnchorIndex(task)

  useEffect(() => {
    const activeGuard = guard.current
    return () => {
      activeGuard.resetSession()
    }
  }, [])

  const clearStoredSession = useCallback(() => {
    setId(null)
    setTask(undefined)
    rememberTask(null)
  }, [])

  const syncStoredTaskId = useCallback((taskId: string) => {
    setId(taskId)
    rememberTask(taskId)
  }, [])

  const refreshTask = useCallback(
    async (taskId: string) => {
      await executeCuratorRefresh({
        guard: guard.current,
        taskId,
        getDataTask: api.getDataTask,
        setTask,
        syncTaskId: syncStoredTaskId,
        setFetchError,
        clearSession: clearStoredSession,
        setRefreshing,
        setActionError,
      })
    },
    [clearStoredSession, syncStoredTaskId],
  )

  const hasTask = Boolean(task)
  const taskStepId = task?.step_id
  const taskStatus = task?.status

  useEffect(() => {
    if (!id || fetchError) return
    if (hasTask && !modelInFlight && !activeAcquisition) return
    const epoch = guard.current.currentEpoch()
    const controller = new AbortController()
    let timer: number | undefined

    function scheduleNext(taskId: string, delayMs: number) {
      timer = window.setTimeout(() => void poll(taskId), delayMs)
    }

    async function poll(taskId: string) {
      await executeCuratorPollTick({
        guard: guard.current,
        taskId,
        epoch,
        modelInFlight,
        signal: controller.signal,
        getDataTask: api.getDataTask,
        setTask,
        syncTaskId: syncStoredTaskId,
        setFetchError,
        clearSession: clearStoredSession,
        scheduleNext: delayMs => scheduleNext(taskId, delayMs),
      })
    }

    if (!hasTask) void poll(id)
    else scheduleNext(id, modelInFlight ? 350 : 2000)

    return () => {
      controller.abort()
      window.clearTimeout(timer)
    }
  }, [
    id,
    hasTask,
    taskStepId,
    taskStatus,
    acquisitionPhase,
    modelInFlight,
    activeAcquisition,
    fetchError,
    clearStoredSession,
    syncStoredTaskId,
  ])

  useEffect(() => {
    if (!id || !acquisitionPhase) return
    if (!ACTIVE_ACQUISITION_PHASES.has(acquisitionPhase) && acquisitionPhase !== 'pending_quality_review') {
      return
    }
    function handleVisibility() {
      if (document.visibilityState === 'visible' && id) {
        void refreshTask(id)
      }
    }
    document.addEventListener('visibilitychange', handleVisibility)
    return () => document.removeEventListener('visibilitychange', handleVisibility)
  }, [id, acquisitionPhase, refreshTask])

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (
      sending ||
      confirming ||
      stopping ||
      loading ||
      modelInFlight ||
      limited ||
      (!pending && !draft.trim())
    ) {
      return
    }
    const body = pending ?? { step_id: crypto.randomUUID(), task_id: id, message: draft.trim() }
    await executeCuratorSubmit({
      guard: guard.current,
      taskId: id,
      body,
      openCuratorSession: api.openCuratorSession,
      requestData: api.requestData,
      setPending,
      setSending,
      setRefreshing,
      setDownloading,
      setActionError,
      setFetchError,
      setTask,
      syncTaskId: syncStoredTaskId,
      setDraft,
      clearPendingAction: () => setPendingAction(null),
      focusInput: () => input.current?.focus(),
    })
  }

  async function handleAdmit(candidateId: string, licenseName: string, usageNotes: string) {
    if (!task || !task.investigation || confirming || stopping) return
    const token = guard.current.beginMutation()
    const proposalSha = task.investigation.proposal_sha256
    const normalizedNotes = usageNotes.trim() || null
    const reusable =
      pendingAction?.kind === 'admit' &&
      pendingAction.body.candidate_id === candidateId &&
      pendingAction.body.proposal_sha256 === proposalSha &&
      pendingAction.body.license_name === licenseName &&
      (pendingAction.body.usage_notes ?? null) === normalizedNotes
    const body: CuratorAdmitRequest = reusable
      ? pendingAction.body
      : {
          step_id: crypto.randomUUID(),
          candidate_id: candidateId,
          proposal_sha256: proposalSha,
          license_name: licenseName,
          usage_notes: normalizedNotes,
        }
    setPendingAction({ kind: 'admit', body })
    setConfirming(true)
    setSending(false)
    setPending(null)
    setRefreshing(false)
    setDownloading(false)
    setActionError(null)
    setFetchError(null)
    try {
      const next = await api.admitDataSource(task.id, body)
      if (!guard.current.isLatestMutation(token)) return
      guard.current.advanceTurn()
      setRefreshing(false)
      setDownloading(false)
      setActionError(null)
      setFetchError(null)
      setTask(next)
      setPendingAction(null)
    } catch (error) {
      if (!guard.current.isLatestMutation(token)) return
      if (error instanceof ApiError && error.status < 500) {
        setPendingAction(null)
        if (error.status === 409) void refreshTask(task.id)
      }
      setActionError(errorMessage(error))
    } finally {
      guard.current.endMutation(token)
      if (guard.current.isLatestMutation(token)) setConfirming(false)
    }
  }

  async function handleAcquire(candidateId: string, schedule: 'manual' | 'daily') {
    if (!task || !task.investigation || confirming || stopping) return
    const token = guard.current.beginMutation()
    const proposalSha = task.investigation.proposal_sha256
    const reusable =
      pendingAction?.kind === 'acquire' &&
      pendingAction.body.candidate_id === candidateId &&
      pendingAction.body.proposal_sha256 === proposalSha &&
      pendingAction.body.schedule === schedule
    const body: CuratorAcquireRequest = reusable
      ? pendingAction.body
      : {
          step_id: crypto.randomUUID(),
          candidate_id: candidateId,
          proposal_sha256: proposalSha,
          schedule,
        }
    setPendingAction({ kind: 'acquire', body })
    setConfirming(true)
    setSending(false)
    setPending(null)
    setRefreshing(false)
    setDownloading(false)
    setActionError(null)
    setFetchError(null)
    try {
      const next = await api.submitDataAcquisition(task.id, body)
      if (!guard.current.isLatestMutation(token)) return
      guard.current.advanceTurn()
      setRefreshing(false)
      setDownloading(false)
      setActionError(null)
      setFetchError(null)
      setTask(next)
      setPendingAction(null)
    } catch (error) {
      if (!guard.current.isLatestMutation(token)) return
      if (error instanceof ApiError && error.status < 500) {
        setPendingAction(null)
        if (error.status === 409) void refreshTask(task.id)
      }
      setActionError(errorMessage(error))
    } finally {
      guard.current.endMutation(token)
      if (guard.current.isLatestMutation(token)) setConfirming(false)
    }
  }

  async function stop() {
    if (!task || stopping || confirming) return
    await executeCuratorCancel({
      guard: guard.current,
      snapshot: task,
      cancelDataTask: api.cancelDataTask,
      refreshTask,
      setStopping,
      setSending,
      setPending,
      setRefreshing,
      setDownloading,
      setActionError,
      setFetchError,
      setTask,
      clearPendingAction: () => setPendingAction(null),
    })
  }

  async function download() {
    if (!task || downloading || sending || confirming || stopping || guard.current.isMutating()) return
    await executeCuratorDownload({
      guard: guard.current,
      snapshot: task,
      downloadEvidence: downloadCuratorEvidence,
      getDataTask: api.getDataTask,
      setTask,
      setDownloading,
      setActionError,
    })
  }

  function reset() {
    guard.current.resetSession()
    setId(null)
    setTask(undefined)
    setDraft('')
    setPending(null)
    setPendingAction(null)
    setSending(false)
    setConfirming(false)
    setRefreshing(false)
    setStopping(false)
    setDownloading(false)
    setFetchError(null)
    setActionError(null)
    rememberTask(null)
    input.current?.focus()
  }

  function applyPrompt(prompt: string) {
    setDraft(prompt)
    input.current?.focus()
  }

  return (
    <section className="workspace-page mx-auto w-full max-w-6xl" aria-labelledby="curator-heading">
      <div className="workspace-heading flex items-start justify-between gap-3">
        <div>
          <h2 id="curator-heading">对话取数</h2>
          <p>检索已发布资料；遇缺口时调查外部受控来源，经准入与获取确认后按质检门禁交付固定版本。</p>
        </div>
        <Button
          type="button"
          variant="outline"
          className="shrink-0"
          onClick={reset}
          disabled={loading || modelInFlight || sending || confirming || stopping || downloading}
        >
          <MessageSquarePlus data-icon="inline-start" />
          新对话
        </Button>
      </div>

      <div className="grid min-w-0 gap-4 lg:grid-cols-[minmax(0,1fr)_18.5rem] lg:items-start">
        <div className="order-first min-w-0 lg:order-2">
          <CuratorSummaryRail task={task} />
        </div>

        <Card className="grid min-w-0 grid-rows-[minmax(0,1fr)_auto] gap-0 overflow-hidden p-0 [height:clamp(28rem,68dvh,50rem)] lg:order-1">
          <MessageScrollerProvider autoScroll>
            <MessageScroller>
              <MessageScrollerViewport aria-label="取数对话" tabIndex={0}>
                <MessageScrollerContent className="gap-5 p-4 sm:p-6">
                  {!turns.length && !task && (
                    <MessageScrollerItem
                      messageId="welcome"
                      className="flex flex-1 flex-col justify-center"
                    >
                      <Empty>
                        <EmptyHeader>
                          <EmptyMedia variant="icon">
                            <Sparkles />
                          </EmptyMedia>
                          <EmptyTitle>{loading ? '正在读取对话' : '需要查找什么数据？'}</EmptyTitle>
                          <EmptyDescription>
                            告诉我主题、时间范围和用途。已有发布直接核对交付；遇缺口可对比受控外部来源并经两步确认发起获取。
                          </EmptyDescription>
                        </EmptyHeader>
                        {!loading && (
                          <EmptyContent>
                            <div className="flex flex-wrap justify-center gap-2">
                              {QUICK_PROMPTS.map(prompt => (
                                <Button
                                  key={prompt}
                                  type="button"
                                  variant="outline"
                                  size="sm"
                                  className="h-auto max-w-full whitespace-normal py-1.5 text-left"
                                  onClick={() => applyPrompt(prompt)}
                                >
                                  {prompt}
                                </Button>
                              ))}
                            </div>
                          </EmptyContent>
                        )}
                      </Empty>
                    </MessageScrollerItem>
                  )}

                  {task &&
                    turns.map((turn, index) => {
                      const isLast = index === lastIndex
                      const attachInvestigationHere =
                        Boolean(task.investigation) && index === anchorMessageIndex && !isLast
                      return (
                        <MessageScrollerItem
                          key={`${turn.step_id}:${turn.action}:${index}`}
                          messageId={`${turn.step_id}:${turn.action}:${index}`}
                          data-turn-step-id={turn.step_id}
                          data-turn-index={index}
                          scrollAnchor
                          className="flex min-w-0 flex-col gap-4"
                        >
                          <Message align="end">
                            <MessageContent className="min-w-0">
                              <MessageHeader>{turnActionLabels[turn.action]}</MessageHeader>
                              <Bubble align="end" variant="secondary">
                                <BubbleContent className="whitespace-pre-wrap [overflow-wrap:anywhere]">
                                  {turn.text}
                                </BubbleContent>
                              </Bubble>
                            </MessageContent>
                          </Message>

                          {isLast ? (
                            <LiveReply
                              task={task}
                              turn={turn}
                              showInvestigation={
                                Boolean(task.investigation) &&
                                (anchorMessageIndex === -1 || anchorMessageIndex === index)
                              }
                              mutating={sending || confirming || stopping}
                              confirming={confirming}
                              refreshing={refreshing}
                              cancelling={stopping}
                              downloading={downloading}
                              onAdmit={(candidateId, licenseName, usageNotes) =>
                                void handleAdmit(candidateId, licenseName, usageNotes)
                              }
                              onAcquire={(candidateId, schedule) =>
                                void handleAcquire(candidateId, schedule)
                              }
                              onRefresh={() => void refreshTask(task.id)}
                              onCancel={() => void stop()}
                              onDownload={() => void download()}
                            />
                          ) : (
                            <>
                              {(turn.summary || turn.action === 'message') && (
                                <HistoricalReply
                                  text={turn.summary || turnStatusLabel(turn.status)}
                                />
                              )}
                              {attachInvestigationHere && task.investigation && (
                                <Message className="min-w-0">
                                  <MessageContent className="min-w-0 grow gap-3">
                                    <InvestigationPanel
                                      investigation={task.investigation}
                                      task={task}
                                      busy={confirming || stopping}
                                      cancelling={stopping}
                                      onAdmit={(candidateId, licenseName, usageNotes) =>
                                        void handleAdmit(candidateId, licenseName, usageNotes)
                                      }
                                      onCancel={() => void stop()}
                                    />
                                  </MessageContent>
                                </Message>
                              )}
                            </>
                          )}
                        </MessageScrollerItem>
                      )
                    })}

                  {task && turns.length === 0 && (
                    <MessageScrollerItem messageId={task.step_id} className="flex min-w-0 flex-col gap-4">
                      <LiveReply
                        task={task}
                        showInvestigation={Boolean(task.investigation)}
                        mutating={sending || confirming || stopping}
                        confirming={confirming}
                        refreshing={refreshing}
                        cancelling={stopping}
                        downloading={downloading}
                        onAdmit={(candidateId, licenseName, usageNotes) =>
                          void handleAdmit(candidateId, licenseName, usageNotes)
                        }
                        onAcquire={(candidateId, schedule) =>
                          void handleAcquire(candidateId, schedule)
                        }
                        onRefresh={() => void refreshTask(task.id)}
                        onCancel={() => void stop()}
                        onDownload={() => void download()}
                      />
                    </MessageScrollerItem>
                  )}
                </MessageScrollerContent>
              </MessageScrollerViewport>
              <MessageScrollerButton aria-label="跳到最新消息">
                <ArrowDown />
              </MessageScrollerButton>
            </MessageScroller>
          </MessageScrollerProvider>

          <form
            onSubmit={event => void submit(event)}
            className="flex min-w-0 flex-col gap-2 border-t p-3 sm:p-4"
          >
            {(fetchError || actionError) && (
              <Alert variant="destructive" role="alert">
                <AlertDescription>{actionError || fetchError}</AlertDescription>
              </Alert>
            )}
            {limited && !modelInFlight && (
              <p role="status" className="text-sm text-muted-foreground">
                当前任务已达调用上限，可以新建对话继续。
              </p>
            )}
            {!limited && modelBudgetNotice && !modelInFlight && (
              <p role="status" className="text-sm text-muted-foreground">
                当前任务模型额度已用完，仍可询问获取进度；如需调整取数条件请新建对话。
              </p>
            )}
            <Field>
              <FieldLabel htmlFor="curator-message" className="sr-only">
                输入取数需求
              </FieldLabel>
              <Textarea
                ref={input}
                id="curator-message"
                rows={2}
                maxLength={2000}
                value={draft}
                readOnly={sending || !!pending}
                placeholder={
                  task
                    ? '继续补充时间、字段、用途，或调整条件重新调查…'
                    : '例如：帮我查一份 2026 年 8 月的内部分析用表。'
                }
                onChange={event => setDraft(event.target.value)}
                onKeyDown={event => {
                  if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
                    event.preventDefault()
                    event.currentTarget.form?.requestSubmit()
                  }
                }}
              />
            </Field>
            <div className="flex flex-wrap justify-end gap-2">
              {fetchError && id && (
                <Button
                  type="button"
                  variant="outline"
                  disabled={refreshing}
                  onClick={() => void refreshTask(id)}
                >
                  {refreshing ? '正在查询…' : '重新查询'}
                </Button>
              )}
              {modelInFlight && (
                <Button
                  type="button"
                  variant="outline"
                  disabled={stopping}
                  onClick={() => void stop()}
                >
                  <Square data-icon="inline-start" />
                  {stopping ? '正在停止…' : '停止'}
                </Button>
              )}
              <Button
                type="submit"
                disabled={
                  sending ||
                  confirming ||
                  stopping ||
                  loading ||
                  modelInFlight ||
                  limited ||
                  (!pending && !draft.trim())
                }
              >
                <ArrowUp data-icon="inline-start" />
                {sending ? '发送中…' : pending ? '重试发送' : '发送'}
              </Button>
            </div>
          </form>
        </Card>
      </div>
    </section>
  )
}
