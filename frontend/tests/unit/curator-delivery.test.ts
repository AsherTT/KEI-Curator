import { test } from 'node:test'
import assert from 'node:assert/strict'
import { api, ApiError, curatorEvidenceBlob, curatorEvidencePath } from '../../src/api/client.ts'
import type { CuratorTask } from '../../src/api/client.ts'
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
} from '../../src/features/curator/curator-session-guard.ts'
import type { CuratorRequest } from '../../src/api/client.ts'
import type { CuratorTurnItem } from '../../src/features/curator/curator-session-guard.ts'

const taskId = '11111111-1111-4111-8111-111111111111'
const stepId = '22222222-2222-4222-8222-222222222222'
const otherStepId = '99999999-9999-4999-8999-999999999999'

async function sha256Hex(bytes: Uint8Array<ArrayBuffer>): Promise<string> {
  return Array.from(
    new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)),
    byte => byte.toString(16).padStart(2, '0'),
  ).join('')
}

const payloadBytes = new TextEncoder().encode('{"status":"satisfied","evidence":[]}\n')
const payloadSha = await sha256Hex(payloadBytes)

const altPayloadBytes = new TextEncoder().encode('{"status":"partial","evidence":[]}\n')
const altPayloadSha = await sha256Hex(altPayloadBytes)

const baseTask: CuratorTask = {
  id: taskId,
  step_id: stepId,
  status: 'satisfied',
  remaining_turns: 11,
  remaining_model_calls: 7,
  turns: [],
  evidence_url: `/api/v1/curator/tasks/${taskId}/evidence/${stepId}?sha256=${payloadSha}`,
}

function evidenceHeaders(bytes: Uint8Array, digest: string, length = bytes.byteLength) {
  return {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Disposition': `attachment; filename="kei-curator-${stepId}.json"`,
    'Content-Length': String(length),
    'X-Content-SHA256': digest,
  }
}

test('curatorEvidencePath 接受同任务同轮次小写 sha256 及无摘要旧路径', () => {
  const pinned = curatorEvidencePath(baseTask)
  assert.equal(pinned.path, baseTask.evidence_url)
  assert.equal(pinned.expectedSha256, payloadSha)

  const unpinned = curatorEvidencePath({ ...baseTask, evidence_url: null })
  assert.equal(unpinned.path, `/api/v1/curator/tasks/${taskId}/evidence/${stepId}`)
  assert.equal(unpinned.expectedSha256, null)
})

test('curatorEvidencePath 拒绝跨任务、跨轮次、外部地址与非小写 sha256 参数', () => {
  const badUrls = [
    'https://evil.example/bundle.json',
    `/api/v1/curator/tasks/99999999-9999-4999-8999-999999999999/evidence/${stepId}`,
    `/api/v1/curator/tasks/${taskId}/evidence/${otherStepId}`,
    `/api/v1/curator/tasks/${taskId}/evidence/${stepId}?sha256=not-a-sha`,
    `/api/v1/curator/tasks/${taskId}/evidence/${stepId}?SHA256=${payloadSha}`,
    `/api/v1/curator/tasks/${taskId}/evidence/${stepId}?sha256=${payloadSha.toUpperCase()}`,
  ]
  for (const url of badUrls) {
    assert.throws(
      () => curatorEvidencePath({ ...baseTask, evidence_url: url }),
      (error: unknown) => error instanceof ApiError && error.status === 503,
      `expected 503 for ${url}`,
    )
  }
})

test('curatorEvidenceBlob 在 URL pin 与自洽响应字节不一致时独立拒绝（防止伪造新内容）', async context => {
  context.mock.method(globalThis, 'fetch', async () =>
    // 响应头 X-Content-SHA256 与实际响应字节彼此完全匹配，但与任务 URL 固定的 payloadSha 不一致
    new Response(altPayloadBytes, { headers: evidenceHeaders(altPayloadBytes, altPayloadSha) }),
  )
  await assert.rejects(
    curatorEvidenceBlob(baseTask),
    (error: unknown) => error instanceof ApiError && error.status === 503,
  )
})

test('curatorEvidenceBlob 拒绝长度不符或字节篡改，并放行三值一致的正常固定证据', async context => {
  const tampered = payloadBytes.slice()
  tampered[0] ^= 1
  let mode: 'tampered' | 'bad-length' | 'ok' = 'tampered'
  context.mock.method(globalThis, 'fetch', async () => {
    if (mode === 'tampered') {
      return new Response(tampered, { headers: evidenceHeaders(payloadBytes, payloadSha) })
    }
    if (mode === 'bad-length') {
      return new Response(payloadBytes, { headers: evidenceHeaders(payloadBytes, payloadSha, payloadBytes.byteLength + 1) })
    }
    return new Response(payloadBytes, { headers: evidenceHeaders(payloadBytes, payloadSha) })
  })

  await assert.rejects(
    curatorEvidenceBlob(baseTask),
    (error: unknown) => error instanceof ApiError && error.status === 503,
  )
  mode = 'bad-length'
  await assert.rejects(
    curatorEvidenceBlob(baseTask),
    (error: unknown) => error instanceof ApiError && error.status === 503,
  )
  mode = 'ok'
  const blob = await curatorEvidenceBlob(baseTask)
  assert.equal(await blob.text(), new TextDecoder().decode(payloadBytes))
})

test('admitDataSource 与 submitDataAcquisition 命中受控确认端点并原样发送载荷', async context => {
  const calls: Array<{ url: string; method: string | undefined; body: unknown }> = []
  context.mock.method(globalThis, 'fetch', async (input: string, init?: RequestInit) => {
    calls.push({
      url: input,
      method: init?.method,
      body: init?.body ? JSON.parse(String(init.body)) : null,
    })
    return Response.json(baseTask, { status: 200 })
  })

  const admitStep = '33333333-3333-4333-8333-333333333333'
  await api.admitDataSource(taskId, {
    step_id: admitStep,
    candidate_id: 'official:govuk-road',
    proposal_sha256: 'a'.repeat(64),
    license_name: 'Open Government Licence v3.0',
    usage_notes: '内部分析',
  })

  const acquireStep = '44444444-4444-4444-8444-444444444444'
  await api.submitDataAcquisition(taskId, {
    step_id: acquireStep,
    candidate_id: 'official:govuk-road',
    proposal_sha256: 'a'.repeat(64),
    schedule: 'manual',
  })

  assert.equal(calls.length, 2)
  assert.equal(calls[0].url, `/api/v1/curator/tasks/${taskId}/admit`)
  assert.equal(calls[0].method, 'POST')
  assert.deepEqual(calls[0].body, {
    step_id: admitStep,
    candidate_id: 'official:govuk-road',
    proposal_sha256: 'a'.repeat(64),
    license_name: 'Open Government Licence v3.0',
    usage_notes: '内部分析',
  })
  assert.equal(calls[1].url, `/api/v1/curator/tasks/${taskId}/acquire`)
  assert.equal(calls[1].method, 'POST')
  assert.deepEqual(calls[1].body, {
    step_id: acquireStep,
    candidate_id: 'official:govuk-road',
    proposal_sha256: 'a'.repeat(64),
    schedule: 'manual',
  })
})

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function makeTask(overrides: Partial<CuratorTask> = {}): CuratorTask {
  return {
    ...baseTask,
    ...overrides,
  }
}

test('活动任务自动轮询与手动刷新重叠时，丢弃旧回包但持续调度下一轮轮询', async () => {
  const guard = new CuratorSessionGuard()
  const queuedTask = makeTask({
    status: 'processing',
    evidence_url: null,
    acquisition: {
      phase: 'queued_check',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '受控检查已排队。',
    },
  })
  const discoveredTask = makeTask({
    status: 'processing',
    evidence_url: null,
    acquisition: {
      phase: 'discovered',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '已发现固定版本。',
    },
  })

  let currentTask: CuratorTask | undefined = queuedTask
  let refreshing = false
  let fetchError: string | null = null
  const scheduledDelays: number[] = []
  const poll1 = deferred<CuratorTask>()
  const manual = deferred<CuratorTask>()
  const poll2 = deferred<CuratorTask>()
  const responses = [poll1.promise, manual.promise, poll2.promise]
  let callIndex = 0
  const getDataTask = () => responses[callIndex++]

  const setTask = (
    updater: CuratorTask | undefined | ((cur: CuratorTask | undefined) => CuratorTask | undefined),
  ) => {
    currentTask = typeof updater === 'function' ? updater(currentTask) : updater
  }

  const controller = new AbortController()
  // 1) 自动轮询 GET #1 发出并挂起
  const poll1Job = executeCuratorPollTick({
    guard,
    taskId,
    epoch: guard.currentEpoch(),
    modelInFlight: false,
    signal: controller.signal,
    getDataTask,
    setTask,
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    scheduleNext: delayMs => scheduledDelays.push(delayMs),
  })

  // 2) 手动刷新发出并先返回相同的 queued_check
  const manualJob = executeCuratorRefresh({
    guard,
    taskId,
    getDataTask,
    setTask,
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    setRefreshing: value => { refreshing = value },
    setActionError: () => {},
  })
  manual.resolve(queuedTask)
  await manualJob
  assert.equal(refreshing, false)
  assert.equal(currentTask?.acquisition?.phase, 'queued_check')

  // 3) 较早的自动轮询 GET #1 返回：虽然序号已过期不覆盖状态，但必须继续安排下一轮定时
  poll1.resolve(makeTask({ ...queuedTask, reason: 'stale_poll_payload' }))
  await poll1Job
  assert.equal(currentTask?.reason, undefined)
  assert.deepEqual(scheduledDelays, [2000])
  assert.equal(fetchError, null)

  // 4) 下一轮自动轮询发出并推进到 discovered
  const poll2Job = executeCuratorPollTick({
    guard,
    taskId,
    epoch: guard.currentEpoch(),
    modelInFlight: false,
    signal: controller.signal,
    getDataTask,
    setTask,
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    scheduleNext: delayMs => scheduledDelays.push(delayMs),
  })
  poll2.resolve(discoveredTask)
  await poll2Job
  assert.equal(currentTask?.acquisition?.phase, 'discovered')
  assert.deepEqual(scheduledDelays, [2000, 2000])
})

test('同一对话推进新轮次后，旧证据下载失败与回查不会覆盖新轮次', async () => {
  const guard = new CuratorSessionGuard()
  const oldTask = makeTask({ step_id: stepId, status: 'satisfied' })
  const nextTask = makeTask({ step_id: otherStepId, status: 'satisfied', evidence_url: null })

  let currentTask: CuratorTask = oldTask
  let downloading = false
  let actionError: string | null = null
  let fallbackGetCalls = 0
  const pendingDownload = deferred<void>()

  const downloadJob = executeCuratorDownload({
    guard,
    snapshot: oldTask,
    downloadEvidence: () => pendingDownload.promise,
    getDataTask: async () => {
      fallbackGetCalls += 1
      throw new ApiError(503, 'fallback failed')
    },
    setTask: value => { currentTask = value },
    setDownloading: value => { downloading = value },
    setActionError: value => { actionError = value },
  })
  assert.equal(downloading, true)

  // 同一对话发送新消息并成功写入新轮次（未重置 epoch，但推进 turnVersion 并重置下载态）
  guard.advanceTurn()
  downloading = false
  guard.advanceTurn()
  currentTask = nextTask

  // 旧下载随后失败，不得触发回查、不得覆盖新轮次、也不得误改后续轮次的下载状态
  pendingDownload.reject(new ApiError(409, '旧固定证据已失效'))
  await downloadJob

  assert.equal(fallbackGetCalls, 0)
  assert.equal(currentTask.step_id, otherStepId)
  assert.equal(currentTask.status, 'satisfied')
  assert.equal(actionError, null)
  assert.equal(downloading, false)
})

test('下载失败回查抢占手动刷新时，刷新与下载控件均正确恢复可用', async () => {
  const guard = new CuratorSessionGuard()
  const publishedTask = makeTask({ status: 'satisfied' })
  const blockedTask = makeTask({
    status: 'no_results',
    evidence_url: null,
    reason: '派生发布已撤回。',
  })

  let currentTask: CuratorTask | undefined = publishedTask
  let refreshing = false
  let downloading = false
  let actionError: string | null = null
  let fetchError: string | null = null
  const manualSignalDeferred = deferred<CuratorTask>()
  const fallbackDeferred = deferred<CuratorTask>()
  const downloadDeferred = deferred<void>()

  // 1) 手动刷新先启动并挂起，监听 signal 中止
  const refreshJob = executeCuratorRefresh({
    guard,
    taskId,
    getDataTask: (_id, signal) =>
      new Promise<CuratorTask>((resolve, reject) => {
        signal?.addEventListener('abort', () => reject(new DOMException('aborted', 'AbortError')))
        void manualSignalDeferred.promise.then(resolve, reject)
      }),
    setTask: updater => {
      currentTask = typeof updater === 'function' ? updater(currentTask) : updater
    },
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    setRefreshing: value => { refreshing = value },
    setActionError: value => { actionError = value },
  })
  assert.equal(refreshing, true)

  // 2) 下载失败并触发回查 GET，抢占并中止手动刷新
  const downloadJob = executeCuratorDownload({
    guard,
    snapshot: publishedTask,
    downloadEvidence: () => downloadDeferred.promise,
    getDataTask: () => fallbackDeferred.promise,
    setTask: value => { currentTask = value },
    setDownloading: value => { downloading = value },
    setActionError: value => { actionError = value },
  })
  downloadDeferred.reject(new ApiError(409, '该轮固定证据当前不可交付。'))
  fallbackDeferred.resolve(blockedTask)

  await Promise.all([refreshJob, downloadJob])
  assert.equal(refreshing, false)
  assert.equal(downloading, false)
  assert.equal(fetchError, null)
  assert.equal(actionError, '该轮固定证据当前不可交付。')
  assert.equal(currentTask?.reason, '派生发布已撤回。')
})

test('executeCuratorRefresh 在新对话或取消后返回的旧响应均被丢弃且清理刷新态', async () => {
  const guard = new CuratorSessionGuard()
  let currentTask: CuratorTask | undefined = makeTask({ status: 'processing' })
  let refreshing = false
  let fetchError: string | null = null

  // 场景 A：慢刷新期间点击「新对话」
  const slowA = deferred<CuratorTask>()
  const jobA = executeCuratorRefresh({
    guard,
    taskId,
    getDataTask: () => slowA.promise,
    setTask: updater => {
      currentTask = typeof updater === 'function' ? updater(currentTask) : updater
    },
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    setRefreshing: value => { refreshing = value },
    setActionError: () => {},
  })
  assert.equal(refreshing, true)
  guard.resetSession()
  currentTask = undefined
  refreshing = false
  slowA.resolve(makeTask({ status: 'processing', reason: 'stale_after_reset' }))
  await jobA
  assert.equal(currentTask, undefined)
  assert.equal(refreshing, false)
  assert.equal(fetchError, null)

  // 场景 B：慢刷新期间执行取消
  currentTask = makeTask({ status: 'processing' })
  const slowB = deferred<CuratorTask>()
  const jobB = executeCuratorRefresh({
    guard,
    taskId,
    getDataTask: () => slowB.promise,
    setTask: updater => {
      currentTask = typeof updater === 'function' ? updater(currentTask) : updater
    },
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    setRefreshing: value => { refreshing = value },
    setActionError: () => {},
  })
  assert.equal(refreshing, true)
  guard.advanceTurn()
  currentTask = makeTask({ status: 'cancelled', reason: '已停止本次 Curator 流程。' })
  slowB.resolve(makeTask({ status: 'processing', reason: 'stale_before_cancel' }))
  await jobB
  assert.equal(currentTask?.status, 'cancelled')
  assert.equal(refreshing, false)
  assert.equal(fetchError, null)
})

test('早发手动/可见性刷新晚于较新轮询返回时，不得把已发布界面退回待质检', async () => {
  const guard = new CuratorSessionGuard()
  const queuedTask = makeTask({
    status: 'processing',
    evidence_url: null,
    acquisition: {
      phase: 'queued_check',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '受控检查已排队。',
    },
  })
  const pendingReviewTask = makeTask({
    status: 'processing',
    evidence_url: null,
    acquisition: {
      phase: 'pending_quality_review',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '原件已取回，待质量核对发布。',
    },
  })
  const publishedTask = makeTask({
    status: 'satisfied',
    evidence_url: baseTask.evidence_url,
    acquisition: {
      phase: 'published_deliverable',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '已核对正式发布和固定证据，可下载。',
    },
  })

  let currentTask: CuratorTask | undefined = queuedTask
  let refreshing = false
  let fetchError: string | null = null
  const scheduledDelays: number[] = []
  const earlyRefresh = deferred<CuratorTask>()
  const newerPoll = deferred<CuratorTask>()

  const setTask = (
    updater: CuratorTask | undefined | ((cur: CuratorTask | undefined) => CuratorTask | undefined),
  ) => {
    currentTask = typeof updater === 'function' ? updater(currentTask) : updater
  }

  // 1) 早发手动/可见性刷新先启动并挂起
  const refreshJob = executeCuratorRefresh({
    guard,
    taskId,
    getDataTask: () => earlyRefresh.promise,
    setTask,
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    setRefreshing: value => { refreshing = value },
    setActionError: () => {},
  })
  assert.equal(refreshing, true)

  // 2) 稍后自动轮询启动并先返回 published_deliverable（已发布）
  const pollController = new AbortController()
  const pollJob = executeCuratorPollTick({
    guard,
    taskId,
    epoch: guard.currentEpoch(),
    modelInFlight: false,
    signal: pollController.signal,
    getDataTask: () => newerPoll.promise,
    setTask,
    setFetchError: value => { fetchError = value },
    clearSession: () => { currentTask = undefined },
    scheduleNext: delayMs => scheduledDelays.push(delayMs),
  })
  newerPoll.resolve(publishedTask)
  await pollJob
  assert.equal(currentTask?.acquisition?.phase, 'published_deliverable')
  assert.equal(currentTask?.evidence_url, baseTask.evidence_url)
  assert.deepEqual(scheduledDelays, [])

  // 3) 早发刷新随后携旧 pending_quality_review 返回，必须被拒绝，不得覆盖已发布态
  earlyRefresh.resolve(pendingReviewTask)
  await refreshJob
  assert.equal(currentTask?.acquisition?.phase, 'published_deliverable')
  assert.equal(currentTask?.evidence_url, baseTask.evidence_url)
  assert.equal(refreshing, false)
  assert.equal(fetchError, null)
})

test('写请求挂起期间阻止旧轮次下载启动，且先刷新-回查-再刷新三段重叠不提前清空刷新态', async () => {
  const guard = new CuratorSessionGuard()

  // 1) 写请求发起后（即便在同一 React 批次尚未重渲染）isMutating 立即为 true，阻断旧下载
  const mutEpoch = guard.beginMutation()
  assert.equal(guard.isMutating(), true)
  guard.advanceTurn()
  guard.endMutation(mutEpoch)
  assert.equal(guard.isMutating(), false)

  // 2) 第一刷新 -> 下载回查 -> 第二刷新依次重叠，旧刷新与旧回查不得提前把 refreshing 清为 false
  const publishedTask = makeTask({ status: 'satisfied' })
  const latestTask = makeTask({ status: 'satisfied', reason: 'second_refresh_ok' })
  let currentTask: CuratorTask | undefined = publishedTask
  let refreshing = false
  let downloading = false
  const r1 = deferred<CuratorTask>()
  const fb = deferred<CuratorTask>()
  const r2 = deferred<CuratorTask>()
  const dl = deferred<void>()
  const setTask = (
    updater: CuratorTask | undefined | ((cur: CuratorTask | undefined) => CuratorTask | undefined),
  ) => {
    currentTask = typeof updater === 'function' ? updater(currentTask) : updater
  }

  const jobR1 = executeCuratorRefresh({
    guard,
    taskId,
    getDataTask: () => r1.promise,
    setTask,
    setFetchError: () => {},
    clearSession: () => {},
    setRefreshing: value => { refreshing = value },
    setActionError: () => {},
  })
  const jobDl = executeCuratorDownload({
    guard,
    snapshot: publishedTask,
    downloadEvidence: () => dl.promise,
    getDataTask: () => fb.promise,
    setTask: value => { currentTask = value },
    setDownloading: value => { downloading = value },
    setActionError: () => {},
  })
  dl.reject(new ApiError(409, 'old download failed'))
  await Promise.resolve()

  const jobR2 = executeCuratorRefresh({
    guard,
    taskId,
    getDataTask: () => r2.promise,
    setTask,
    setFetchError: () => {},
    clearSession: () => {},
    setRefreshing: value => { refreshing = value },
    setActionError: () => {},
  })

  r1.resolve(makeTask({ reason: 'stale_r1' }))
  await jobR1
  assert.equal(refreshing, true)

  fb.resolve(makeTask({ reason: 'stale_fb' }))
  await jobDl
  assert.equal(refreshing, true)
  assert.equal(downloading, false)

  r2.resolve(latestTask)
  await jobR2
  assert.equal(refreshing, false)
  assert.equal(currentTask?.reason, 'second_refresh_ok')
})

test('旧轮询先返 401/404 而较新刷新随后成功时，不丢失任务 ID 且继续轮询；单独有效 401/404 正常清理会话', async () => {
  for (const status of [401, 404] as const) {
    const guard = new CuratorSessionGuard()
    const queuedTask = makeTask({
      status: 'processing',
      evidence_url: null,
      acquisition: {
        phase: 'queued_check',
        proposal_sha256: 'a'.repeat(64),
        status_detail: '受控检查已排队。',
      },
    })
    const discoveredTask = makeTask({
      status: 'processing',
      evidence_url: null,
      acquisition: {
        phase: 'discovered',
        proposal_sha256: 'a'.repeat(64),
        status_detail: '已发现固定版本。',
      },
    })

    let storedId: string | null = taskId
    let currentTask: CuratorTask | undefined = queuedTask
    let refreshing = false
    let fetchError: string | null = null
    let clearCalls = 0
    const scheduledDelays: number[] = []
    const oldPoll = deferred<CuratorTask>()
    const newerRefresh = deferred<CuratorTask>()
    const setTask = (
      updater: CuratorTask | undefined | ((cur: CuratorTask | undefined) => CuratorTask | undefined),
    ) => {
      currentTask = typeof updater === 'function' ? updater(currentTask) : updater
    }

    // 1) 自动轮询先发并挂起，随后手动刷新发出并挂起
    const pollController = new AbortController()
    const pollJob = executeCuratorPollTick({
      guard,
      taskId,
      epoch: guard.currentEpoch(),
      modelInFlight: false,
      signal: pollController.signal,
      getDataTask: () => oldPoll.promise,
      setTask,
      syncTaskId: id => { storedId = id },
      setFetchError: value => { fetchError = value },
      clearSession: () => {
        clearCalls += 1
        storedId = null
        currentTask = undefined
      },
      scheduleNext: delayMs => scheduledDelays.push(delayMs),
    })

    const refreshJob = executeCuratorRefresh({
      guard,
      taskId,
      getDataTask: () => newerRefresh.promise,
      setTask,
      syncTaskId: id => { storedId = id },
      setFetchError: value => { fetchError = value },
      clearSession: () => {
        clearCalls += 1
        storedId = null
        currentTask = undefined
      },
      setRefreshing: value => { refreshing = value },
      setActionError: () => {},
    })

    // 2) 旧轮询先返回 401/404：因已有更新的刷新在途，不得清理会话，且保留轮询续排
    oldPoll.reject(new ApiError(status, `stale ${status}`))
    await pollJob
    assert.equal(clearCalls, 0)
    assert.equal(storedId, taskId)
    assert.equal(fetchError, null)
    assert.deepEqual(scheduledDelays, [2000])

    // 3) 较新刷新随后返回 200 discovered：保留原任务 ID、更新阶段并清刷新态
    newerRefresh.resolve(discoveredTask)
    await refreshJob
    assert.equal(storedId, taskId)
    assert.equal(currentTask?.acquisition?.phase, 'discovered')
    assert.equal(refreshing, false)
    assert.equal(fetchError, null)

    // 4) 单独收到有效 401/404（无更新读在途）仍正常清理会话且不再续排
    const soloFail = deferred<CuratorTask>()
    const soloDelays: number[] = []
    const soloJob = executeCuratorPollTick({
      guard,
      taskId,
      epoch: guard.currentEpoch(),
      modelInFlight: false,
      signal: new AbortController().signal,
      getDataTask: () => soloFail.promise,
      setTask,
      syncTaskId: id => { storedId = id },
      setFetchError: value => { fetchError = value },
      clearSession: () => {
        clearCalls += 1
        storedId = null
        currentTask = undefined
      },
      scheduleNext: delayMs => soloDelays.push(delayMs),
    })
    soloFail.reject(new ApiError(status, `valid ${status}`))
    await soloJob
    assert.equal(clearCalls, 1)
    assert.equal(storedId, null)
    assert.equal(currentTask, undefined)
    assert.equal(fetchError, `valid ${status}`)
    assert.deepEqual(soloDelays, [])
  }
})

test('模型额度用尽但已绑定获取时仍允许状态追问，且确认后真实不同 step_id 下调查锚点与失败摘要均正确', () => {
  const proposalStepId = '11111111-aaaa-4111-8111-111111111111'
  const admitStepId = '55555555-5555-4555-8555-555555555555'
  const acquireStepId = '66666666-6666-4666-8666-666666666666'
  const preAdmitFollowupId = '77777777-7777-4777-8777-777777777777'
  const scopeChangeStepId = '88888888-8888-4888-8888-888888888888'
  const scopeAdmitStepId = '99999999-aaaa-4999-8999-999999999999'
  const scopeAcquireStepId = 'aaaaaaaa-bbbb-4aaa-8aaa-aaaaaaaaaaaa'
  const summary1 = '已找到可供人工确认的受控来源。请先核对候选的覆盖和许可。'
  const summary2 = '已根据新月份找到受控来源。'

  const baseInvestigation = {
    proposal_sha256: 'a'.repeat(64),
    summary: summary1,
    candidates: [],
  }

  // 真实服务端行为：admit/acquire 后 task.step_id 已更新为 acquireStepId（不再等于首条 message 的 proposalStepId）
  const boundTask = makeTask({
    step_id: acquireStepId,
    remaining_turns: 3,
    remaining_model_calls: 0,
    investigation: baseInvestigation,
    acquisition: {
      phase: 'queued_check',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '受控检查已排队。',
    },
    turns: [
      {
        step_id: proposalStepId,
        action: 'message',
        text: '请找英国商业人口统计表',
        status: 'needs_authorization',
        summary: summary1,
        created_at: '2026-12-02T00:00:00Z',
      },
      {
        step_id: admitStepId,
        action: 'admit',
        text: '确认来源准入',
        status: 'source_admitted',
        summary: '来源准入已确认。',
        created_at: '2026-12-02T00:00:10Z',
      },
      {
        step_id: acquireStepId,
        action: 'acquire',
        text: '提交受控获取',
        status: 'queued_check',
        summary: '受控检查已排队。',
        created_at: '2026-12-02T00:00:20Z',
      },
      {
        step_id: otherStepId,
        action: 'message',
        text: '再随便查点别的',
        status: 'failed',
        summary: '模型输出解析失败，请稍后重试。',
        created_at: '2026-12-02T00:00:30Z',
      },
    ],
  })

  assert.equal(isCuratorMessageLimited(boundTask), false)
  assert.equal(isCuratorModelBudgetExhaustedOnBoundTask(boundTask), true)
  assert.equal(
    isCuratorMessageLimited({ ...boundTask, remaining_turns: 0 }),
    true,
  )
  assert.equal(
    isCuratorMessageLimited(makeTask({ remaining_model_calls: 0, remaining_turns: 5 })),
    true,
  )
  assert.equal(
    isCuratorModelBudgetExhaustedOnBoundTask(makeTask({ remaining_model_calls: 0, remaining_turns: 5 })),
    false,
  )

  const boundTurns = boundTask.turns ?? []
  assert.equal(
    failedFollowupSummary(boundTask, boundTurns[3]),
    '模型输出解析失败，请稍后重试。',
  )
  assert.equal(
    failedFollowupSummary(boundTask, { ...boundTurns[3], status: 'queued_check' }),
    null,
  )
  assert.equal(
    failedFollowupSummary(boundTask, { ...boundTurns[2], action: 'message', status: 'failed' }),
    null,
  )

  // 确认后 + 失败追问后仍锚定在原需求轮次 0（不漂移到索引 3）
  assert.equal(investigationAnchorIndex(boundTask), 0)

  // 确认前存在同摘要的待准入进度追问（status='awaiting_admission' 且 summary 与原调查摘要逐字相同）：
  // 准入、获取、失败追问与序列化重载后，锚点必须始终停留在原需求轮次 0（不得移至索引 1）
  const preAdmitProgressTurn: CuratorTurnItem = {
    step_id: preAdmitFollowupId,
    action: 'message',
    text: '现在到哪一步了',
    status: 'awaiting_admission',
    summary: summary1,
    created_at: '2026-12-02T00:00:05Z',
  }
  const preAdmitBeforeConfirm = makeTask({
    step_id: proposalStepId,
    investigation: baseInvestigation,
    acquisition: {
      phase: 'awaiting_admission',
      proposal_sha256: 'a'.repeat(64),
      status_detail: summary1,
    },
    turns: [boundTurns[0], preAdmitProgressTurn],
  })
  assert.equal(investigationAnchorIndex(preAdmitBeforeConfirm), 0)

  const preAdmitAfterAdmit = makeTask({
    ...boundTask,
    step_id: admitStepId,
    turns: [boundTurns[0], preAdmitProgressTurn, boundTurns[1]],
  })
  assert.equal(investigationAnchorIndex(preAdmitAfterAdmit), 0)

  const withPreAdmitFollowup = makeTask({
    ...boundTask,
    step_id: acquireStepId,
    turns: [
      boundTurns[0],
      preAdmitProgressTurn,
      boundTurns[1],
      boundTurns[2],
      boundTurns[3],
      {
        step_id: 'bbbbbbbb-cccc-4bbb-8bbb-bbbbbbbbbbbb',
        action: 'message',
        text: '任务进度怎么样',
        status: 'queued_check',
        summary: '受控检查已排队。',
        created_at: '2026-12-02T00:00:35Z',
      },
    ],
  })
  assert.equal(investigationAnchorIndex(withPreAdmitFollowup), 0)
  assert.equal(
    investigationAnchorIndex(JSON.parse(JSON.stringify(withPreAdmitFollowup)) as CuratorTask),
    0,
  )

  // 真实范围变更产生新提案：新提案前先问进度（同 summary2 且 status='awaiting_admission'），随后准入/获取/再追问，仍锚定 3（不移至 4）
  const scopeChangedBeforeAdmit = makeTask({
    step_id: scopeChangeStepId,
    investigation: { proposal_sha256: 'b'.repeat(64), summary: summary2, candidates: [] },
    turns: [
      boundTurns[0],
      boundTurns[1],
      boundTurns[2],
      {
        step_id: scopeChangeStepId,
        action: 'message',
        text: '改找 2026-09 月表',
        status: 'needs_authorization',
        summary: summary2,
        created_at: '2026-12-02T00:01:00Z',
      },
    ],
  })
  assert.equal(investigationAnchorIndex(scopeChangedBeforeAdmit), 3)

  const scopeChangedAfterAdmit = makeTask({
    ...scopeChangedBeforeAdmit,
    step_id: scopeAdmitStepId,
    turns: [
      ...(scopeChangedBeforeAdmit.turns ?? []),
      {
        step_id: preAdmitFollowupId,
        action: 'message',
        text: '现在到哪一步了',
        status: 'awaiting_admission',
        summary: summary2,
        created_at: '2026-12-02T00:01:05Z',
      },
      {
        step_id: scopeAdmitStepId,
        action: 'admit',
        text: '确认新提案准入',
        status: 'source_admitted',
        summary: '来源准入已确认。',
        created_at: '2026-12-02T00:01:10Z',
      },
    ],
  })
  assert.equal(investigationAnchorIndex(scopeChangedAfterAdmit), 3)

  const scopeChangedAfterAcquire = makeTask({
    ...scopeChangedAfterAdmit,
    step_id: scopeAcquireStepId,
    turns: [
      ...(scopeChangedAfterAdmit.turns ?? []),
      {
        step_id: scopeAcquireStepId,
        action: 'acquire',
        text: '提交新提案获取',
        status: 'queued_check',
        summary: '受控检查已排队。',
        created_at: '2026-12-02T00:01:20Z',
      },
      {
        step_id: otherStepId,
        action: 'message',
        text: '任务进度怎么样',
        status: 'queued_check',
        summary: '受控检查已排队。',
        created_at: '2026-12-02T00:01:30Z',
      },
    ],
  })
  assert.equal(investigationAnchorIndex(scopeChangedAfterAcquire), 3)
  assert.equal(
    investigationAnchorIndex(JSON.parse(JSON.stringify(scopeChangedAfterAcquire)) as CuratorTask),
    3,
  )
})

test('先发状态追问再点击取消时，晚到的追问成功或失败响应均不能覆盖已取消态或恢复进度/下载入口', async () => {
  const pendingReviewTask = makeTask({
    step_id: stepId,
    status: 'processing',
    evidence_url: null,
    acquisition: {
      phase: 'pending_quality_review',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '原件已取回并隔离，须经加工质检与人工核对后发布派生版本。',
    },
  })
  const publishedTask = makeTask({
    step_id: stepId,
    status: 'satisfied',
    evidence_url: baseTask.evidence_url,
    acquisition: {
      phase: 'published_deliverable',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '已核对正式发布和固定证据，可下载。',
    },
  })
  const cancelledTask = makeTask({
    step_id: stepId,
    status: 'cancelled',
    evidence_url: null,
    reason: '已停止本次 Curator 流程。已提交的 M4 作业仍按原有规则处理。',
    acquisition: {
      phase: 'cancelled',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '已停止本次 Curator 流程。已提交的 M4 作业仍按原有规则处理。',
    },
  })

  // 场景 A：取消先成功，较早的进度追问随后返回 pending_quality_review（以及 published_deliverable）
  for (const staleReply of [pendingReviewTask, publishedTask]) {
    const guard = new CuratorSessionGuard()
    let currentTask: CuratorTask = pendingReviewTask
    let storedId: string | null = taskId
    let draft = '任务进度怎么样'
    let pending: CuratorRequest | null = null
    let sending = false
    let stopping = false
    let refreshing = false
    let downloading = false
    let actionError: string | null = null
    let fetchError: string | null = null
    const submitReq = deferred<CuratorTask>()
    const cancelReq = deferred<CuratorTask>()

    const submitJob = executeCuratorSubmit({
      guard,
      taskId,
      body: { step_id: otherStepId, task_id: taskId, message: draft },
      openCuratorSession: async () => {},
      requestData: () => submitReq.promise,
      setPending: v => { pending = v },
      setSending: v => { sending = v },
      setRefreshing: v => { refreshing = v },
      setDownloading: v => { downloading = v },
      setActionError: v => { actionError = v },
      setFetchError: v => { fetchError = v },
      setTask: v => { currentTask = v },
      syncTaskId: v => { storedId = v },
      setDraft: v => { draft = v },
      clearPendingAction: () => {},
    })
    assert.equal(sending, true)

    const cancelJob = executeCuratorCancel({
      guard,
      snapshot: pendingReviewTask,
      cancelDataTask: () => cancelReq.promise,
      refreshTask: () => {},
      setStopping: v => { stopping = v },
      setSending: v => { sending = v },
      setPending: v => { pending = v },
      setRefreshing: v => { refreshing = v },
      setDownloading: v => { downloading = v },
      setActionError: v => { actionError = v },
      setFetchError: v => { fetchError = v },
      setTask: v => { currentTask = v },
      clearPendingAction: () => {},
    })
    assert.equal(stopping, true)
    assert.equal(sending, false)
    assert.equal(pending, null)

    cancelReq.resolve(cancelledTask)
    await cancelJob
    assert.equal(currentTask.status, 'cancelled')
    assert.equal(currentTask.acquisition?.phase, 'cancelled')
    assert.equal(currentTask.evidence_url, null)
    assert.equal(stopping, false)

    // 较早的状态追问回包晚到：不得覆盖取消状态、不得恢复进度卡或旧下载链接
    submitReq.resolve(staleReply)
    await submitJob
    assert.equal(currentTask.status, 'cancelled')
    assert.equal(currentTask.acquisition?.phase, 'cancelled')
    assert.equal(currentTask.evidence_url, null)
    assert.equal(storedId, taskId)
    assert.equal(sending, false)
    assert.equal(stopping, false)
    assert.equal(refreshing, false)
    assert.equal(downloading, false)
    assert.equal(actionError, null)
    assert.equal(fetchError, null)
    assert.equal(pending, null)
  }

  // 场景 B：取消先成功，较早的状态追问晚到且失败：不得污染错误条或 pending 重试态
  {
    const guard = new CuratorSessionGuard()
    let currentTask: CuratorTask = pendingReviewTask
    let pending: CuratorRequest | null = null
    let sending = false
    let stopping = false
    let actionError: string | null = null
    const submitReq = deferred<CuratorTask>()
    const cancelReq = deferred<CuratorTask>()

    const submitJob = executeCuratorSubmit({
      guard,
      taskId,
      body: { step_id: otherStepId, task_id: taskId, message: '任务进度怎么样' },
      openCuratorSession: async () => {},
      requestData: () => submitReq.promise,
      setPending: v => { pending = v },
      setSending: v => { sending = v },
      setRefreshing: () => {},
      setDownloading: () => {},
      setActionError: v => { actionError = v },
      setFetchError: () => {},
      setTask: v => { currentTask = v },
      syncTaskId: () => {},
      setDraft: () => {},
      clearPendingAction: () => {},
    })
    const cancelJob = executeCuratorCancel({
      guard,
      snapshot: pendingReviewTask,
      cancelDataTask: () => cancelReq.promise,
      refreshTask: () => {},
      setStopping: v => { stopping = v },
      setSending: v => { sending = v },
      setPending: v => { pending = v },
      setRefreshing: () => {},
      setDownloading: () => {},
      setActionError: v => { actionError = v },
      setFetchError: () => {},
      setTask: v => { currentTask = v },
      clearPendingAction: () => {},
    })
    cancelReq.resolve(cancelledTask)
    await cancelJob
    submitReq.reject(new ApiError(500, 'late followup error'))
    await submitJob

    assert.equal(currentTask.status, 'cancelled')
    assert.equal(actionError, null)
    assert.equal(pending, null)
    assert.equal(sending, false)
    assert.equal(stopping, false)
  }

  // 场景 C：取消发出后尚在途，较早追问先返回 published_deliverable：已被新写序号作废，不得抢先恢复下载入口
  {
    const guard = new CuratorSessionGuard()
    let currentTask: CuratorTask = pendingReviewTask
    let stopping = false
    const submitReq = deferred<CuratorTask>()
    const cancelReq = deferred<CuratorTask>()

    const submitJob = executeCuratorSubmit({
      guard,
      taskId,
      body: { step_id: otherStepId, task_id: taskId, message: '任务进度怎么样' },
      openCuratorSession: async () => {},
      requestData: () => submitReq.promise,
      setPending: () => {},
      setSending: () => {},
      setRefreshing: () => {},
      setDownloading: () => {},
      setActionError: () => {},
      setFetchError: () => {},
      setTask: v => { currentTask = v },
      syncTaskId: () => {},
      setDraft: () => {},
      clearPendingAction: () => {},
    })
    const cancelJob = executeCuratorCancel({
      guard,
      snapshot: pendingReviewTask,
      cancelDataTask: () => cancelReq.promise,
      refreshTask: () => {},
      setStopping: v => { stopping = v },
      setSending: () => {},
      setPending: () => {},
      setRefreshing: () => {},
      setDownloading: () => {},
      setActionError: () => {},
      setFetchError: () => {},
      setTask: v => { currentTask = v },
      clearPendingAction: () => {},
    })

    submitReq.resolve(publishedTask)
    await submitJob
    assert.equal(currentTask.evidence_url, null)
    assert.equal(currentTask.acquisition?.phase, 'pending_quality_review')

    cancelReq.resolve(cancelledTask)
    await cancelJob
    assert.equal(currentTask.status, 'cancelled')
    assert.equal(stopping, false)
  }
})

test('同一授权 step 的进度追问 POST 与较旧 GET 交叠时，保留全部历史轮次、续排活动轮询并维持固定下载', async () => {
  const guard = new CuratorSessionGuard()
  const baseTurns: CuratorTurnItem[] = [
    {
      step_id: stepId,
      action: 'message',
      text: '请找 Iris 数据集',
      status: 'needs_authorization',
      summary: '已找到受控来源。',
      created_at: '2026-12-02T00:00:00Z',
    },
    {
      step_id: '55555555-5555-4555-8555-555555555555',
      action: 'admit',
      text: '确认来源准入',
      status: 'source_admitted',
      summary: '来源准入已确认。',
      created_at: '2026-12-02T00:00:10Z',
    },
    {
      step_id: '66666666-6666-4666-8666-666666666666',
      action: 'acquire',
      text: '提交受控获取',
      status: 'queued_check',
      summary: '受控检查已排队。',
      created_at: '2026-12-02T00:00:20Z',
    },
  ]
  const followupTurn: CuratorTurnItem = {
    step_id: otherStepId,
    action: 'message',
    text: '任务进度怎么样',
    status: 'queued_check',
    summary: '受控检查已排队。',
    created_at: '2026-12-02T00:00:25Z',
  }

  const queuedBeforeFollowup = makeTask({
    step_id: stepId,
    status: 'processing',
    evidence_url: null,
    turns: baseTurns,
    acquisition: {
      phase: 'queued_check',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '受控检查已排队。',
    },
  })
  const queuedAfterFollowup = makeTask({
    step_id: stepId,
    status: 'processing',
    evidence_url: null,
    turns: [...baseTurns, followupTurn],
    acquisition: {
      phase: 'queued_check',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '受控检查已排队。',
    },
  })
  const publishedAfterFollowup = makeTask({
    step_id: stepId,
    status: 'satisfied',
    evidence_url: baseTask.evidence_url,
    turns: [...baseTurns, followupTurn],
    acquisition: {
      phase: 'published_deliverable',
      proposal_sha256: 'a'.repeat(64),
      status_detail: '已核对正式发布和固定证据，可下载。',
    },
  })

  let currentTask: CuratorTask | undefined = queuedBeforeFollowup
  const scheduledDelays: number[] = []
  const olderPoll = deferred<CuratorTask>()
  const nextPoll = deferred<CuratorTask>()
  const setTask = (
    updater: CuratorTask | undefined | ((cur: CuratorTask | undefined) => CuratorTask | undefined),
  ) => {
    currentTask = typeof updater === 'function' ? updater(currentTask) : updater
  }

  // 1) 较旧 GET 轮询先发出并挂起（只含 3 条历史轮次）
  const pollController = new AbortController()
  const olderPollJob = executeCuratorPollTick({
    guard,
    taskId,
    epoch: guard.currentEpoch(),
    modelInFlight: false,
    signal: pollController.signal,
    getDataTask: () => olderPoll.promise,
    setTask,
    setFetchError: () => {},
    clearSession: () => { currentTask = undefined },
    scheduleNext: delayMs => scheduledDelays.push(delayMs),
  })

  // 2) 同一授权 step 发起进度追问 POST 并先返回（仍为 stepId，但 turns 已增至 4 条）
  const mutEpoch = guard.beginMutation()
  guard.advanceTurn()
  currentTask = queuedAfterFollowup
  guard.endMutation(mutEpoch)

  // 3) 较旧 GET 返回：必须丢弃不覆盖 4 条 turns，同时必须续排下一轮 2000ms 轮询
  olderPoll.resolve(queuedBeforeFollowup)
  await olderPollJob
  assert.equal(currentTask?.step_id, stepId)
  assert.equal(currentTask?.turns?.length, 4)
  assert.equal(currentTask?.acquisition?.phase, 'queued_check')
  assert.deepEqual(scheduledDelays, [2000])

  // 4) 下一轮 GET 推进到 published_deliverable，固定下载按同一授权 step 成功完成
  const nextPollJob = executeCuratorPollTick({
    guard,
    taskId,
    epoch: guard.currentEpoch(),
    modelInFlight: false,
    signal: pollController.signal,
    getDataTask: () => nextPoll.promise,
    setTask,
    setFetchError: () => {},
    clearSession: () => { currentTask = undefined },
    scheduleNext: delayMs => scheduledDelays.push(delayMs),
  })
  nextPoll.resolve(publishedAfterFollowup)
  await nextPollJob
  assert.equal(currentTask?.acquisition?.phase, 'published_deliverable')
  assert.equal(currentTask?.turns?.length, 4)
  assert.equal(currentTask?.evidence_url, baseTask.evidence_url)

  let downloadedStep: string | null = null
  let downloading = false
  let actionError: string | null = null
  await executeCuratorDownload({
    guard,
    snapshot: currentTask!,
    downloadEvidence: async snapshot => {
      downloadedStep = snapshot.step_id
    },
    getDataTask: async () => currentTask!,
    setTask: value => { currentTask = value },
    setDownloading: value => { downloading = value },
    setActionError: value => { actionError = value },
  })
  assert.equal(downloadedStep, stepId)
  assert.equal(downloading, false)
  assert.equal(actionError, null)
})
