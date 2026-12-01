import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { ArrowDown, ArrowUp, Download, MessageSquarePlus, Sparkles, Square } from 'lucide-react'
import { ApiError, api, downloadCuratorEvidence, errorMessage } from '@/api/client'
import type { CuratorRequest, CuratorTask } from '@/api/client'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Bubble, BubbleContent } from '@/components/ui/bubble'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Field, FieldLabel } from '@/components/ui/field'
import { Message, MessageContent, MessageHeader } from '@/components/ui/message'
import { MessageScroller, MessageScrollerButton, MessageScrollerContent, MessageScrollerItem, MessageScrollerProvider, MessageScrollerViewport } from '@/components/ui/message-scroller'
import { Textarea } from '@/components/ui/textarea'
import { EvidenceCard } from './EvidenceCard'

const STORAGE_KEY = 'kei.curator.task.v1'
const statusText: Record<CuratorTask['status'], string> = {
  processing: '正在查找已有发布…',
  satisfied: '已找到符合条件的发布。',
  partial: '已找到部分符合条件的证据。',
  needs_clarification: '请补充取数条件。',
  needs_authorization: '当前用途需要授权。',
  no_results: '当前没有可交付的匹配结果。',
  failed: '本轮取数失败。',
  cancelled: '已停止本轮取数。',
}

type Turn = { step: string; message: string; reply?: string }

function rememberTask(id: string | null) {
  if (id) sessionStorage.setItem(STORAGE_KEY, id)
  else sessionStorage.removeItem(STORAGE_KEY)
}

function replyFor(task: CuratorTask) {
  return task.result?.question || task.reason || statusText[task.status]
}

function Reply({ text, task, download, downloading }: {
  text: string; task?: CuratorTask; download: () => void; downloading: boolean
}) {
  const evidence = task?.result?.evidence ?? []
  return <Message className="min-w-0">
    <MessageContent className="min-w-0 grow">
      <MessageHeader>Curator</MessageHeader>
      <Bubble variant="ghost" className="max-w-full">
        <BubbleContent className="whitespace-pre-wrap [overflow-wrap:anywhere]" role={task ? 'status' : undefined}>{text}</BubbleContent>
      </Bubble>
      {!!task?.result?.gaps?.length && <ul className="ms-5 list-disc text-sm text-muted-foreground">
        {task.result.gaps.map(gap => <li key={gap}>{gap}</li>)}
      </ul>}
      {evidence.map(item => <EvidenceCard key={item.kind === 'document' ? item.citation.id : item.result.result_sha256} evidence={item} />)}
      {task?.evidence_url && <Button type="button" variant="outline" size="sm" className="w-fit" disabled={downloading} onClick={download}>
        <Download data-icon="inline-start" />{downloading ? '校验下载中…' : '下载固定证据'}
      </Button>}
    </MessageContent>
  </Message>
}

export function CuratorPage() {
  const input = useRef<HTMLTextAreaElement>(null)
  const [id, setId] = useState(() => sessionStorage.getItem(STORAGE_KEY))
  const [task, setTask] = useState<CuratorTask | undefined>()
  const [turns, setTurns] = useState<Turn[]>([])
  const [draft, setDraft] = useState('')
  const [pending, setPending] = useState<CuratorRequest | null>(null)
  const [sending, setSending] = useState(false)
  const [stopping, setStopping] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const [fetchError, setFetchError] = useState<string | null>(null)
  const [actionError, setActionError] = useState<string | null>(null)
  const status = task?.status
  const waiting = !!id && (!task || status === 'processing')
  const limited = task?.remaining_model_calls === 0 || task?.remaining_turns === 0

  useEffect(() => {
    if (!id || (status && status !== 'processing') || fetchError) return
    const controller = new AbortController()
    let timer: number | undefined
    async function poll(taskId: string) {
      try {
        const next = await api.getDataTask(taskId, controller.signal)
        if (controller.signal.aborted) return
        setTask(current => current && current.step_id === next.step_id && current.status !== 'processing' ? current : next)
        if (next.status === 'processing') timer = window.setTimeout(() => void poll(taskId), 350)
      } catch (error) {
        if (controller.signal.aborted) return
        setFetchError(errorMessage(error))
        if (error instanceof ApiError && (error.status === 401 || error.status === 404)) {
          setId(null)
          setTask(undefined)
          rememberTask(null)
        }
      }
    }
    void poll(id)
    return () => { controller.abort(); window.clearTimeout(timer) }
  }, [id, status, fetchError])

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (sending || waiting || limited || (!pending && !draft.trim())) return
    const body = pending ?? { step_id: crypto.randomUUID(), task_id: id, message: draft.trim() }
    setPending(body)
    setSending(true)
    setActionError(null)
    setFetchError(null)
    try {
      if (!id) await api.openCuratorSession()
      const next = await api.requestData(body)
      setTurns(current => [
        ...current.map(turn => task?.step_id === turn.step ? { ...turn, reply: replyFor(task) } : turn),
        { step: body.step_id, message: body.message ?? '' },
      ])
      setTask(next)
      setId(next.id)
      rememberTask(next.id)
      setDraft('')
      setPending(null)
      input.current?.focus()
    } catch (error) {
      if (error instanceof ApiError && error.status < 500) setPending(null)
      setActionError(errorMessage(error))
    } finally {
      setSending(false)
    }
  }

  async function stop() {
    if (!task || stopping) return
    setStopping(true)
    setActionError(null)
    try { setTask(await api.cancelDataTask(task)); setFetchError(null) }
    catch (error) { setActionError(errorMessage(error)) }
    finally { setStopping(false) }
  }

  async function download() {
    if (!task || downloading) return
    setDownloading(true)
    setActionError(null)
    try { await downloadCuratorEvidence(task) }
    catch (error) {
      setActionError(errorMessage(error))
      try { setTask(await api.getDataTask(task.id)) }
      catch { setTask({ ...task, status: 'failed', result: null, evidence_url: null, reason: '固定证据当前不可访问。' }) }
    } finally { setDownloading(false) }
  }

  function reset() {
    setId(null)
    setTask(undefined)
    setTurns([])
    setDraft('')
    setPending(null)
    setFetchError(null)
    setActionError(null)
    rememberTask(null)
    input.current?.focus()
  }

  const detachedReply = task && !turns.some(turn => turn.step === task.step_id)
  return <section className="workspace-page mx-auto w-full max-w-5xl" aria-labelledby="curator-heading">
    <div className="workspace-heading flex items-start justify-between gap-3">
      <div><h2 id="curator-heading">对话取数</h2><p>查询已发布的资料，核对来源、质量和固定版本。</p></div>
      <Button type="button" variant="outline" className="shrink-0" onClick={reset} disabled={waiting || sending || downloading}>
        <MessageSquarePlus data-icon="inline-start" />新对话
      </Button>
    </div>
    <Card className="grid min-w-0 grid-rows-[minmax(0,1fr)_auto] gap-0 overflow-hidden p-0 [height:clamp(29rem,70dvh,52rem)]">
      <MessageScrollerProvider autoScroll>
        <MessageScroller>
          <MessageScrollerViewport aria-label="取数对话" tabIndex={0}>
            <MessageScrollerContent className="gap-5 p-4 sm:p-6">
              {!turns.length && !task && <MessageScrollerItem messageId="welcome" className="flex flex-1 flex-col justify-center">
                <Empty><EmptyHeader><EmptyMedia variant="icon"><Sparkles /></EmptyMedia>
                  <EmptyTitle>{waiting ? '正在读取对话' : '需要查找什么数据？'}</EmptyTitle>
                  <EmptyDescription>告诉我主题、时间范围和用途。可以检索文档、表格或 COCO 标注。</EmptyDescription>
                </EmptyHeader></Empty>
              </MessageScrollerItem>}
              {turns.map(turn => <MessageScrollerItem key={turn.step} messageId={turn.step} scrollAnchor className="flex flex-col gap-4">
                <Message align="end"><MessageContent className="min-w-0"><MessageHeader>你</MessageHeader>
                  <Bubble align="end" variant="secondary"><BubbleContent className="whitespace-pre-wrap [overflow-wrap:anywhere]">{turn.message}</BubbleContent></Bubble>
                </MessageContent></Message>
                {task?.step_id === turn.step
                  ? <Reply text={replyFor(task)} task={task} download={() => void download()} downloading={downloading} />
                  : turn.reply && <Reply text={turn.reply} download={() => void download()} downloading={downloading} />}
              </MessageScrollerItem>)}
              {detachedReply && <MessageScrollerItem messageId={task.step_id}>
                <Reply text={replyFor(task)} task={task} download={() => void download()} downloading={downloading} />
              </MessageScrollerItem>}
            </MessageScrollerContent>
          </MessageScrollerViewport>
          <MessageScrollerButton aria-label="跳到最新消息"><ArrowDown /></MessageScrollerButton>
        </MessageScroller>
      </MessageScrollerProvider>
      <form onSubmit={event => void submit(event)} className="flex min-w-0 flex-col gap-2 border-t p-3 sm:p-4">
        {(fetchError || actionError) && <Alert variant="destructive" role="alert"><AlertDescription>{actionError || fetchError}</AlertDescription></Alert>}
        {limited && !waiting && <p role="status" className="text-sm text-muted-foreground">当前任务已达调用上限，可以新建对话继续。</p>}
        <Field>
          <FieldLabel htmlFor="curator-message" className="sr-only">输入取数需求</FieldLabel>
          <Textarea ref={input} id="curator-message" rows={2} maxLength={2000} value={draft} readOnly={sending || !!pending}
            placeholder={task ? '继续补充时间、字段或用途…' : '例如：帮我查一份 2026 年 8 月的内部分析用表。'}
            onChange={event => setDraft(event.target.value)} onKeyDown={event => {
              if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
                event.preventDefault()
                event.currentTarget.form?.requestSubmit()
              }
            }} />
        </Field>
        <div className="flex flex-wrap justify-end gap-2">
          {fetchError && id && <Button type="button" variant="outline" onClick={() => setFetchError(null)}>重新查询</Button>}
          {status === 'processing' && <Button type="button" variant="outline" disabled={stopping} onClick={() => void stop()}>
            <Square data-icon="inline-start" />{stopping ? '正在停止…' : '停止'}
          </Button>}
          <Button type="submit" disabled={sending || waiting || limited || (!pending && !draft.trim())}>
            <ArrowUp data-icon="inline-start" />{sending ? '发送中…' : pending ? '重试发送' : '发送'}
          </Button>
        </div>
      </form>
    </Card>
  </section>
}
