import { ApiError, errorMessage } from '../../api/client.ts'
import type { CuratorRequest, CuratorTask } from '../../api/client.ts'
import { ACTIVE_ACQUISITION_PHASES, isModelTurnInFlight } from './curator-labels.ts'

export type ReadToken = {
  readonly epoch: number
  readonly turnVersion: number
  readonly seq: number
  readonly signal?: AbortSignal
}

export type MutationToken = {
  readonly epoch: number
  readonly seq: number
}

export class CuratorSessionGuard {
  private epoch = 0
  private turnVersion = 0
  private mutationSeq = 0
  private nextSeq = 0
  private lastAppliedSeq = 0
  private latestRefreshSeq = 0
  private activeMutations = 0
  private readAbort: AbortController | null = null

  currentEpoch(): number {
    return this.epoch
  }

  isEpochCurrent(epoch: number): boolean {
    return epoch === this.epoch
  }

  currentTurnVersion(): number {
    return this.turnVersion
  }

  isTurnCurrent(epoch: number, turnVersion: number): boolean {
    return epoch === this.epoch && turnVersion === this.turnVersion
  }

  isMutating(): boolean {
    return this.activeMutations > 0
  }

  beginMutation(): MutationToken {
    this.activeMutations += 1
    this.mutationSeq += 1
    this.advanceTurn()
    return { epoch: this.epoch, seq: this.mutationSeq }
  }

  isLatestMutation(token: MutationToken): boolean {
    return token.epoch === this.epoch && token.seq === this.mutationSeq
  }

  endMutation(token: MutationToken): void {
    if (token.epoch === this.epoch && this.activeMutations > 0) {
      this.activeMutations -= 1
    }
  }

  beginPoll(signal?: AbortSignal): ReadToken {
    this.nextSeq += 1
    return {
      epoch: this.epoch,
      turnVersion: this.turnVersion,
      seq: this.nextSeq,
      signal,
    }
  }

  beginRead(options?: { trackAsRefresh?: boolean }): ReadToken & { readonly signal: AbortSignal } {
    this.readAbort?.abort()
    const controller = new AbortController()
    this.readAbort = controller
    this.nextSeq += 1
    if (options?.trackAsRefresh) {
      this.latestRefreshSeq = this.nextSeq
    }
    return {
      epoch: this.epoch,
      turnVersion: this.turnVersion,
      seq: this.nextSeq,
      signal: controller.signal,
    }
  }

  canApplyRead(token: ReadToken, signal?: AbortSignal): boolean {
    const activeSignal = signal ?? token.signal
    return (
      !activeSignal?.aborted &&
      token.epoch === this.epoch &&
      token.turnVersion === this.turnVersion &&
      token.seq > this.lastAppliedSeq
    )
  }

  canApplyError(token: ReadToken, signal?: AbortSignal): boolean {
    return this.canApplyRead(token, signal) && token.seq === this.nextSeq
  }

  markReadApplied(token: ReadToken): void {
    if (token.epoch === this.epoch && token.seq > this.lastAppliedSeq) {
      this.lastAppliedSeq = token.seq
    }
  }

  isLatestRefresh(token: Pick<ReadToken, 'epoch' | 'seq'>): boolean {
    return token.epoch === this.epoch && token.seq === this.latestRefreshSeq
  }

  invalidateReads(): number {
    this.readAbort?.abort()
    this.readAbort = null
    this.nextSeq += 1
    this.lastAppliedSeq = this.nextSeq
    return this.lastAppliedSeq
  }

  advanceTurn(): number {
    this.turnVersion += 1
    this.invalidateReads()
    return this.turnVersion
  }

  resetSession(): number {
    this.epoch += 1
    this.mutationSeq += 1
    this.latestRefreshSeq = 0
    this.activeMutations = 0
    this.advanceTurn()
    return this.epoch
  }
}

export function isCuratorMessageLimited(task: CuratorTask | undefined): boolean {
  if (!task) return false
  if (task.remaining_turns === 0) return true
  const hasBoundTask = Boolean(task.acquisition || task.investigation)
  return task.remaining_model_calls === 0 && !hasBoundTask
}

export function isCuratorModelBudgetExhaustedOnBoundTask(
  task: CuratorTask | undefined,
): boolean {
  if (!task) return false
  return (
    task.remaining_turns > 0 &&
    task.remaining_model_calls === 0 &&
    Boolean(task.acquisition || task.investigation)
  )
}

export type CuratorTurnItem = NonNullable<CuratorTask['turns']>[number]

export function failedFollowupSummary(
  task: CuratorTask,
  turn: CuratorTurnItem | undefined,
): string | null {
  if (!turn) return null
  if (turn.action === 'message' && turn.step_id !== task.step_id && turn.status === 'failed') {
    return turn.summary || '本轮追问暂时失败，请稍后再试。'
  }
  return null
}

const PROPOSAL_TURN_STATUSES = new Set<CuratorTurnItem['status']>([
  'needs_authorization',
  'partial',
  'no_results',
])

export function investigationAnchorIndex(task: CuratorTask | undefined): number {
  const turns = task?.turns ?? []
  if (!task || !task.investigation || turns.length === 0) return -1

  const exactMessage = turns.findIndex(
    item => item.action === 'message' && item.step_id === task.step_id,
  )
  if (exactMessage !== -1) return exactMessage

  const anchorLimit = turns.findIndex(item => item.step_id === task.step_id)
  const searchEnd = anchorLimit === -1 ? turns.length - 1 : anchorLimit - 1
  const investigationSummary = task.investigation.summary

  if (investigationSummary) {
    for (let i = searchEnd; i >= 0; i -= 1) {
      const item = turns[i]
      if (
        item.action === 'message' &&
        PROPOSAL_TURN_STATUSES.has(item.status) &&
        item.summary === investigationSummary
      ) {
        return i
      }
    }
  }

  for (let i = searchEnd; i >= 0; i -= 1) {
    const item = turns[i]
    if (item.action === 'message' && PROPOSAL_TURN_STATUSES.has(item.status)) {
      return i
    }
  }

  for (let i = searchEnd; i >= 0; i -= 1) {
    const item = turns[i]
    if (item.action === 'message' && item.status !== 'failed') {
      return i
    }
  }

  for (let i = searchEnd; i >= 0; i -= 1) {
    if (turns[i].action === 'message') return i
  }

  return turns.reduce((found, item, index) => (item.action === 'message' ? index : found), -1)
}

export async function executeCuratorSubmit(params: {
  guard: CuratorSessionGuard
  taskId: string | null
  body: CuratorRequest
  openCuratorSession: () => Promise<unknown>
  requestData: (body: CuratorRequest) => Promise<CuratorTask>
  setPending: (body: CuratorRequest | null) => void
  setSending: (value: boolean) => void
  setRefreshing: (value: boolean) => void
  setDownloading: (value: boolean) => void
  setActionError: (message: string | null) => void
  setFetchError: (message: string | null) => void
  setTask: (task: CuratorTask) => void
  syncTaskId: (taskId: string) => void
  setDraft: (value: string) => void
  clearPendingAction: () => void
  focusInput?: () => void
}): Promise<void> {
  const {
    guard,
    taskId,
    body,
    openCuratorSession,
    requestData,
    setPending,
    setSending,
    setRefreshing,
    setDownloading,
    setActionError,
    setFetchError,
    setTask,
    syncTaskId,
    setDraft,
    clearPendingAction,
    focusInput,
  } = params
  const token = guard.beginMutation()
  setPending(body)
  setSending(true)
  setRefreshing(false)
  setDownloading(false)
  setActionError(null)
  setFetchError(null)
  try {
    if (!taskId) await openCuratorSession()
    const next = await requestData(body)
    if (!guard.isLatestMutation(token)) return
    guard.advanceTurn()
    setRefreshing(false)
    setDownloading(false)
    setActionError(null)
    setFetchError(null)
    setTask(next)
    syncTaskId(next.id)
    setDraft('')
    setPending(null)
    clearPendingAction()
    focusInput?.()
  } catch (error) {
    if (!guard.isLatestMutation(token)) return
    if (error instanceof ApiError && error.status < 500) setPending(null)
    setActionError(errorMessage(error))
  } finally {
    guard.endMutation(token)
    if (guard.isLatestMutation(token)) setSending(false)
  }
}

export async function executeCuratorCancel(params: {
  guard: CuratorSessionGuard
  snapshot: CuratorTask
  cancelDataTask: (task: CuratorTask) => Promise<CuratorTask>
  refreshTask: (taskId: string) => Promise<void> | void
  setStopping: (value: boolean) => void
  setSending: (value: boolean) => void
  setPending: (body: CuratorRequest | null) => void
  setRefreshing: (value: boolean) => void
  setDownloading: (value: boolean) => void
  setActionError: (message: string | null) => void
  setFetchError: (message: string | null) => void
  setTask: (task: CuratorTask) => void
  clearPendingAction: () => void
}): Promise<void> {
  const {
    guard,
    snapshot,
    cancelDataTask,
    refreshTask,
    setStopping,
    setSending,
    setPending,
    setRefreshing,
    setDownloading,
    setActionError,
    setFetchError,
    setTask,
    clearPendingAction,
  } = params
  const token = guard.beginMutation()
  setStopping(true)
  setSending(false)
  setPending(null)
  setRefreshing(false)
  setDownloading(false)
  setActionError(null)
  try {
    const next = await cancelDataTask(snapshot)
    if (!guard.isLatestMutation(token)) return
    guard.advanceTurn()
    setRefreshing(false)
    setDownloading(false)
    setActionError(null)
    setTask(next)
    clearPendingAction()
    setFetchError(null)
  } catch (error) {
    if (!guard.isLatestMutation(token)) return
    setActionError(errorMessage(error))
    if (error instanceof ApiError && error.status === 409) {
      void refreshTask(snapshot.id)
    }
  } finally {
    guard.endMutation(token)
    if (guard.isLatestMutation(token)) setStopping(false)
  }
}

export type CuratorReadHooks = {
  guard: CuratorSessionGuard
  getDataTask: (taskId: string, signal?: AbortSignal) => Promise<CuratorTask>
  setTask: (
    updater: CuratorTask | undefined | ((current: CuratorTask | undefined) => CuratorTask | undefined),
  ) => void
  syncTaskId?: (taskId: string) => void
  setFetchError: (message: string | null) => void
  clearSession: () => void
}

export async function executeCuratorPollTick(
  params: CuratorReadHooks & {
    taskId: string
    epoch: number
    modelInFlight: boolean
    signal: AbortSignal
    scheduleNext: (delayMs: number) => void
  },
): Promise<void> {
  const {
    guard,
    getDataTask,
    setTask,
    syncTaskId,
    setFetchError,
    clearSession,
    taskId,
    epoch,
    modelInFlight,
    signal,
    scheduleNext,
  } = params
  const token = guard.beginPoll(signal)
  try {
    const next = await getDataTask(taskId, signal)
    if (signal.aborted || !guard.isEpochCurrent(epoch)) return
    if (!guard.canApplyRead(token, signal)) {
      scheduleNext(modelInFlight ? 350 : 2000)
      return
    }
    guard.markReadApplied(token)
    syncTaskId?.(next.id)
    setTask(current =>
      current &&
      current.step_id === next.step_id &&
      current.status === 'cancelled' &&
      next.status === 'processing'
        ? current
        : next,
    )
    const nextModelInFlight = isModelTurnInFlight(next)
    const nextActiveAcq = Boolean(
      next.acquisition && ACTIVE_ACQUISITION_PHASES.has(next.acquisition.phase),
    )
    if (nextModelInFlight || nextActiveAcq) {
      scheduleNext(nextModelInFlight ? 350 : 2000)
    }
  } catch (error) {
    if (signal.aborted || !guard.isEpochCurrent(epoch)) return
    if (!guard.canApplyError(token, signal)) {
      scheduleNext(modelInFlight ? 350 : 2000)
      return
    }
    guard.markReadApplied(token)
    setFetchError(errorMessage(error))
    if (error instanceof ApiError && (error.status === 401 || error.status === 404)) {
      clearSession()
    }
  }
}

export async function executeCuratorRefresh(
  params: CuratorReadHooks & {
    taskId: string
    setRefreshing: (value: boolean) => void
    setActionError: (message: string | null) => void
  },
): Promise<void> {
  const {
    guard,
    getDataTask,
    setTask,
    syncTaskId,
    setFetchError,
    clearSession,
    taskId,
    setRefreshing,
    setActionError,
  } = params
  const token = guard.beginRead({ trackAsRefresh: true })
  setRefreshing(true)
  setActionError(null)
  try {
    const next = await getDataTask(taskId, token.signal)
    if (!guard.canApplyRead(token, token.signal)) return
    guard.markReadApplied(token)
    syncTaskId?.(next.id)
    setTask(next)
    setFetchError(null)
  } catch (error) {
    if (!guard.canApplyError(token, token.signal)) return
    guard.markReadApplied(token)
    setFetchError(errorMessage(error))
    if (error instanceof ApiError && (error.status === 401 || error.status === 404)) {
      clearSession()
    }
  } finally {
    if (guard.isLatestRefresh(token)) {
      setRefreshing(false)
    }
  }
}

export async function executeCuratorDownload(params: {
  guard: CuratorSessionGuard
  snapshot: CuratorTask
  downloadEvidence: (task: CuratorTask) => Promise<void>
  getDataTask: (taskId: string, signal?: AbortSignal) => Promise<CuratorTask>
  setTask: (task: CuratorTask) => void
  setDownloading: (value: boolean) => void
  setActionError: (message: string | null) => void
}): Promise<void> {
  const {
    guard,
    snapshot,
    downloadEvidence,
    getDataTask,
    setTask,
    setDownloading,
    setActionError,
  } = params
  const epoch = guard.currentEpoch()
  const turnVersion = guard.currentTurnVersion()
  setDownloading(true)
  setActionError(null)
  try {
    await downloadEvidence(snapshot)
  } catch (error) {
    if (!guard.isTurnCurrent(epoch, turnVersion)) return
    setActionError(errorMessage(error))
    const token = guard.beginRead()
    try {
      const next = await getDataTask(snapshot.id, token.signal)
      if (guard.canApplyRead(token, token.signal)) {
        guard.markReadApplied(token)
        setTask(next)
      }
    } catch {
      if (guard.canApplyRead(token, token.signal)) {
        guard.markReadApplied(token)
        setTask({
          ...snapshot,
          status: 'failed',
          result: null,
          evidence_url: null,
          reason: '固定证据当前不可访问。',
        })
      }
    }
  } finally {
    if (guard.isTurnCurrent(epoch, turnVersion)) {
      setDownloading(false)
    }
  }
}
