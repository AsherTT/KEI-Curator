import { useEffect, useRef, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '@/api/client'
import type { AttemptReleaseState, ProcessingAttemptRead, ProcessingRunRead, ReviewRequest, ReviewScope } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Checkbox } from '@/components/ui/checkbox'
import { Field, FieldDescription, FieldGroup, FieldLabel, FieldLegend, FieldSet } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { Textarea } from '@/components/ui/textarea'
import { Skeleton } from '@/components/ui/skeleton'
import { DialogShell } from '@/features/catalog/DialogShell'
import { formatBytes, formatDate } from '@/features/catalog/format'
import { JsonBlock, PositionSummary, ReadError, refreshProcessing, useRequestKey } from './shared'

type ScopeInput = { id: string; artifact: string; locator: string; note: string }
export type ReviewDraft = { reviewer: string; note: string; scope: ScopeInput[]; confirmed: string[] }
export const emptyReviewDraft: ReviewDraft = {
  reviewer: '', note: '', confirmed: [],
  scope: [{ id: 'initial', artifact: '', locator: '', note: '' }],
}

export function AttemptReview({ id, state, attempt, run, sourceId, draft, onEdit, canLocate, onLocate, scrollPosition, onScroll }: {
  id: string
  state: AttemptReleaseState
  attempt: ProcessingAttemptRead
  run: ProcessingRunRead
  sourceId: string
  draft: ReviewDraft
  onEdit: (update: (previous: ReviewDraft) => ReviewDraft) => void
  canLocate: boolean
  onLocate: (id: string, label: string, returnId: string) => void
  scrollPosition: number
  onScroll: (position: number) => void
}) {
  const client = useQueryClient()
  const keyForReview = useRequestKey()
  const keyForPublish = useRequestKey()
  const { reviewer, note, scope, confirmed } = draft
  const [editing, setEditing] = useState(false)
  const [validation, setValidation] = useState('')
  const [notice, setNotice] = useState('')
  const [publishing, setPublishing] = useState(false)
  const list = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (list.current) list.current.scrollTop = scrollPosition
  }, [scrollPosition])
  // 每次打开确认清单都重新读取来源，不能把预填许可或旧页面缓存当作批准依据。
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources(), enabled: publishing, staleTime: 0 })
  const source = sources.data?.find(item => item.id === sourceId)
  const sourceAllowsPublish = sources.isSuccess && !sources.isFetching && Boolean(source?.approved_for_use && source.license_name?.trim())
  const latest = state.reviews.reduce<typeof state.reviews[number] | undefined>((best, item) => !best || item.revision > best.revision ? item : best, undefined)
  const complete = state.requirements.every(requirement => confirmed.includes(requirement.id))
  const count = state.requirements.filter(requirement => confirmed.includes(requirement.id)).length
  const approved = latest?.decision === 'approved' && latest.evidence_sha256 === state.evidence_sha256 && state.requirements.every(requirement => latest.confirmed_items.includes(requirement.id))
  const hardBlocked = state.automatic_status !== 'passed'
  const frozen = Boolean(state.release)
  const release = state.release
  const signed = state.reviews.find(record => record.id === release?.review_id)
  const download = useMutation({ mutationFn: (item: NonNullable<typeof release>) => api.downloadDerived(item) })
  const review = useMutation({
    mutationFn: (input: ReviewRequest) => api.reviewAttempt(attempt.id, input, keyForReview({ attempt: attempt.id, input })),
    onSuccess: async result => {
      setEditing(false)
      setNotice(result.decision === 'approved' ? '核对通过已记录' : '驳回决定已记录')
      await refreshProcessing(client)
    },
  })
  const publish = useMutation({
    mutationFn: () => {
      if (!latest) throw new Error('缺少核对决定。')
      const input = { review_id: latest.id, expected_evidence_sha256: state.evidence_sha256 }
      return api.publishAttempt(attempt.id, input, keyForPublish({ attempt: attempt.id, input }))
    },
    onSuccess: async () => { setPublishing(false); setNotice('派生结果已发布'); await refreshProcessing(client) },
  })

  function submit(decision: ReviewRequest['decision']) {
    setValidation(''); setNotice('')
    try {
      if (!reviewer.trim() || !note.trim()) throw new Error('请明确填写本机核对人和核对说明。')
      if (decision === 'approved' && (hardBlocked || !complete)) throw new Error('自动硬失败或必需项缺失时不能通过。')
      const parsed: ReviewScope[] = scope.map(item => {
        if (!item.locator.trim()) throw new Error('每条范围都需要填写具体核对位置与范围。')
        const locator = { description: item.locator.trim() }
        if (!item.note.trim()) throw new Error('每条范围都需要具体核对范围说明。')
        if (item.artifact && !attempt.artifacts.some(artifact => artifact.id === item.artifact)) throw new Error('核对产物不属于当前尝试。')
        return { artifact_id: item.artifact || null, locator, note: item.note.trim() }
      })
      review.mutate({ expected_evidence_sha256: state.evidence_sha256, decision, reviewer: reviewer.trim(), scope: parsed, confirmed_items: confirmed, note: note.trim() })
    } catch (error) { setValidation(error instanceof Error ? error.message : '请核对填写内容。') }
  }

  function editScope(row: string, update: Partial<ScopeInput>) {
    onEdit(previous => ({ ...previous, scope: previous.scope.map(item => item.id === row ? { ...item, ...update } : item) }))
  }

  const shownCount = frozen
    ? state.requirements.filter(requirement => signed?.confirmed_items.includes(requirement.id)).length
    : count
  return <div className="processing-review">
    <div className="processing-review-progress">
      <div className="flex items-center justify-between gap-3">
        <h3>核对进度</h3>
        <span className="text-xs tabular-nums text-muted-foreground">{shownCount} / {state.requirements.length}</span>
      </div>
      <progress aria-label="必需项核对进度" value={shownCount} max={state.requirements.length || 1} className="processing-progress-bar" />
    </div>
    <div ref={list} className="processing-review-scroll" aria-label="逐项核对与历史" tabIndex={0}
      onScroll={event => onScroll(event.currentTarget.scrollTop)}>
      {release && <Alert><AlertTitle>{release.withdrawn_at ? '派生发布已撤回' : '派生结果已发布'}</AlertTitle>
        <AlertDescription>
          <p>{signed && (signed.reviewer + ' 于 ' + formatDate(signed.created_at) + ' 完成核对。')}发布于 {formatDate(release.published_at)}。</p>
          <Button variant="outline" size="sm" disabled={!release.download_allowed || download.isPending} onClick={() => download.mutate(release)}>获取固定交付包</Button>
          {release.blocked_reasons.map(reason => <p key={reason}>{reason}</p>)}
          {download.isError && <ReadError error={download.error} />}
        </AlertDescription></Alert>}
      {!frozen && hardBlocked && <Alert variant="destructive"><AlertTitle>自动检查阻断发布</AlertTitle>
        <AlertDescription><ul className="list-disc pl-5">{state.blockers.map((item, index) => <li key={index}>{item}</li>)}</ul></AlertDescription>
      </Alert>}
      {notice && <p role="status" className="text-sm font-medium">{notice}</p>}
      <ul className="processing-checklist" aria-label="本次必需核对项">
        {state.requirements.map((item, index) => {
          const checkbox = id + '-requirement-' + index
          const trigger = id + '-locate-' + index
          const checked = (frozen ? signed?.confirmed_items : confirmed)?.includes(item.id) ?? false
          return <li key={item.id} className="processing-checklist-item">
            <Field orientation="horizontal">
              <Checkbox id={checkbox} checked={checked} disabled={frozen || review.isPending || publish.isPending}
                onCheckedChange={value => onEdit(previous => ({
                  ...previous,
                  confirmed: value === true
                    ? [...new Set([...previous.confirmed, item.id])]
                    : previous.confirmed.filter(existing => existing !== item.id),
                }))} />
              <FieldLabel htmlFor={checkbox} className="min-w-0 break-words">{item.detail}</FieldLabel>
            </Field>
            <div className="processing-checklist-location">
              <PositionSummary label={'必需项位置 ' + item.id} value={item.location} />
              <Button id={trigger} variant="ghost" size="sm" disabled={!canLocate}
                onClick={() => onLocate(item.id, item.detail, trigger)}>定位结构化证据</Button>
            </div>
          </li>
        })}
      </ul>
      {state.requirements.length === 0 && <p className="text-sm text-muted-foreground">当前没有登记的必需核对项。</p>}
      <details className="rounded-md border p-3">
        <summary>发布状态与固定证据</summary>
        <p className="mt-2 text-xs break-all">证据 SHA-256 {state.evidence_sha256}</p>
        {frozen ? <>
          <p className="mt-2 text-sm">{release?.withdrawn_at ? '此发布已永久撤回。' : '已发布固定清单，人工核对决定已冻结。'}</p>
          {release?.withdrawn_at && <p className="text-sm">撤回于 {formatDate(release.withdrawn_at)} · 原因 {release.withdrawal_reason}</p>}
          <p className="text-xs break-all">发布 {release?.id} · 绑定决定 {release?.review_id}</p>
        </> : <p className="mt-2 text-sm">{approved ? '最新完整核对通过，发布将绑定这一次决定。' : '发布需要针对当前证据的完整通过决定。'}</p>}
      </details>
      <details className="rounded-md border p-3" aria-label="人工核对历史">
        <summary>人工核对历史 · {state.reviews.length} 条</summary>
        <div className="mt-3 grid gap-3">
          {state.reviews.length === 0 ? <p className="text-sm text-muted-foreground">尚无人工核对决定。</p> :
            [...state.reviews].sort((a, b) => b.revision - a.revision).map(item => <details key={item.id} className="rounded-md border p-3">
              <summary>第 {item.revision} 次 · {item.decision === 'approved' ? '通过' : '驳回'} · {item.reviewer} · {formatDate(item.created_at)}{latest?.id === item.id && ' · 最新决定'}</summary>
              <div className="mt-3 grid gap-3">
                <p className="text-sm whitespace-pre-wrap break-words">{item.note}</p>
                <p className="text-xs break-all">决定 {item.id} · {item.policy_version} · {item.evidence_sha256}</p>
                <JsonBlock label="已核对范围" value={item.scope} />
                <JsonBlock label="本次已确认项" value={item.confirmed_items} />
              </div>
            </details>)}
        </div>
      </details>
    </div>
    <div className="processing-review-actions">
      <span className="text-xs text-muted-foreground">{frozen ? '核对已冻结' : hardBlocked ? '发布已阻断' : approved ? '已核对，待发布' : '待人工核对'}</span>
      {!frozen && <div className="flex flex-wrap justify-end gap-2">
        <Button size="sm" variant={approved ? 'outline' : 'default'} onClick={() => { setValidation(''); setEditing(true) }}>填写核对记录</Button>
        {approved && <Button size="sm" disabled={hardBlocked || publish.isPending} onClick={() => setPublishing(true)}>核对发布清单</Button>}
      </div>}
    </div>
    {editing && !frozen && <DialogShell title="填写核对记录" subtitle={'已确认 ' + count + ' / ' + state.requirements.length + ' 项'}
      onClose={() => setEditing(false)} busy={review.isPending} className="processing-review-editor sm:max-w-[810px]">
      <form onSubmit={event => { event.preventDefault(); submit('approved') }}>
        <FieldGroup className="processing-editor-body">
          <Field>
            <FieldLabel htmlFor={id + '-reviewer'}>核对人（本机填写）</FieldLabel>
            <Input id={id + '-reviewer'} required maxLength={200} value={reviewer} disabled={review.isPending}
              onChange={event => {
                const reviewer = event.currentTarget.value
                onEdit(previous => ({ ...previous, reviewer }))
              }} />
          </Field>
          <FieldSet disabled={review.isPending}>
            <FieldLegend>核对范围</FieldLegend>
            {scope.map((item, index) => <div key={item.id} className="grid gap-3 rounded-md border p-3">
              <p className="text-sm font-medium">范围 {index + 1}</p>
              <Field>
                <FieldLabel htmlFor={id + '-artifact-' + item.id}>核对产物</FieldLabel>
                <NativeSelect id={id + '-artifact-' + item.id} value={item.artifact} onChange={event => editScope(item.id, { artifact: event.target.value })}>
                  <NativeSelectOption value="">当前尝试的整体证据</NativeSelectOption>
                  {attempt.artifacts.map(artifact => <NativeSelectOption key={artifact.id} value={artifact.id}>{artifact.name}</NativeSelectOption>)}
                </NativeSelect>
              </Field>
              <div className="grid min-w-0 gap-3 sm:grid-cols-2">
                <Field>
                  <FieldLabel htmlFor={id + '-locator-' + item.id}>核对位置与范围</FieldLabel>
                  <Textarea id={id + '-locator-' + item.id} required rows={3} maxLength={2000} value={item.locator}
                    placeholder="例如 Semantics!A13:A17" onChange={event => editScope(item.id, { locator: event.target.value })} />
                </Field>
                <Field>
                  <FieldLabel htmlFor={id + '-scope-' + item.id}>核对范围说明</FieldLabel>
                  <Textarea id={id + '-scope-' + item.id} required rows={3} maxLength={2000} value={item.note}
                    onChange={event => editScope(item.id, { note: event.target.value })} />
                </Field>
              </div>
              {scope.length > 1 && <Button type="button" variant="outline" size="sm" className="justify-self-start"
                onClick={() => onEdit(previous => ({ ...previous, scope: previous.scope.filter(row => row.id !== item.id) }))}>移除此范围</Button>}
            </div>)}
            <Button type="button" variant="outline" className="self-start" disabled={scope.length >= 100}
              onClick={() => {
                const row = { id: crypto.randomUUID(), artifact: '', locator: '', note: '' }
                onEdit(previous => ({ ...previous, scope: [...previous.scope, row] }))
              }}>添加核对范围</Button>
          </FieldSet>
          <Field>
            <FieldLabel htmlFor={id + '-note'}>核对说明</FieldLabel>
            <Textarea id={id + '-note'} required maxLength={2000} rows={3} disabled={review.isPending} value={note}
              onChange={event => {
                const note = event.currentTarget.value
                onEdit(previous => ({ ...previous, note }))
              }} />
            <FieldDescription>记录判断依据和结论。</FieldDescription>
          </Field>
        </FieldGroup>
        {validation && <p role="alert" className="pb-2 text-sm text-destructive">{validation}</p>}
        {review.isError && <ReadError error={review.error} />}
        <div className="processing-editor-actions">
          <Button type="button" variant="outline" disabled={review.isPending} onClick={() => setEditing(false)}>返回对照</Button>
          <div className="flex flex-wrap gap-2">
            <Button type="button" variant="outline" disabled={review.isPending} onClick={() => submit('rejected')}>驳回本次范围</Button>
            <Button type="submit" disabled={review.isPending || hardBlocked || !complete}>{review.isPending ? '正在记录…' : '通过全部必需项'}</Button>
          </div>
        </div>
      </form>
    </DialogShell>}
    {publishing && <DialogShell title="固定派生发布清单" subtitle="发布绑定当前尝试、最新完整通过决定与以下全部登记产物。" onClose={() => setPublishing(false)} busy={publish.isPending}>
      <Alert><AlertTitle>派生交付与原件独立</AlertTitle><AlertDescription>ZIP 含全部登记产物及 manifest，不含原件二进制或输入 ZIP；不冒称完整训练数据包。发布时服务端重新核对证据、人工决定和来源许可。</AlertDescription></Alert>
      <section className="space-y-3 rounded-md border p-4" aria-label="固定输入与核对依据"><h3 className="text-sm font-medium">固定输入与核对依据</h3><dl className="grid gap-3 text-sm sm:grid-cols-2"><div><dt className="text-muted-foreground">输入版本</dt><dd className="break-all">{run.version_id}</dd></div><div><dt className="text-muted-foreground">处理器与规则</dt><dd className="break-all">{run.processor_name}@{run.processor_version} / {run.rule_version}</dd></div><div className="sm:col-span-2"><dt className="text-muted-foreground">输入 SHA-256</dt><dd className="break-all">{run.input_sha256}</dd></div><div><dt className="text-muted-foreground">最新通过决定的核对人</dt><dd>{latest?.reviewer}</dd></div><div><dt className="text-muted-foreground">核对时间</dt><dd>{formatDate(latest?.created_at)}</dd></div><div className="sm:col-span-2"><dt className="text-muted-foreground">核对说明</dt><dd className="whitespace-pre-wrap break-words">{latest?.note}</dd></div></dl><ul className="space-y-3">{latest?.scope.map((item, index) => <li key={index} className="space-y-1 border-t pt-3 text-sm"><p className="font-medium">范围 {index + 1} · {item.artifact_id ? attempt.artifacts.find(artifact => artifact.id === item.artifact_id)?.name ?? item.artifact_id : '当前尝试的整体证据'}</p>{typeof item.locator.description === 'string' ? <p className="whitespace-pre-wrap break-words">{item.locator.description}</p> : <details><summary className="cursor-pointer">查看已记录位置</summary><JsonBlock value={item.locator} /></details>}<p className="whitespace-pre-wrap break-words text-muted-foreground">{item.note}</p></li>)}</ul></section>
      <section className="space-y-3 rounded-md border p-4" aria-label="当前来源许可"><h3 className="text-sm font-medium">当前来源许可</h3>{sources.isFetching ? <Skeleton className="h-20 w-full" /> : sources.isError ? <ReadError error={sources.error} retry={() => void sources.refetch()} /> : source ? <><p className="text-sm">{source.name} · 许可：{source.license_name || '未登记'}</p><p className="text-sm">{source.approved_for_use ? '本机已确认可用' : '本机未批准或已撤销使用'}</p>{source.usage_notes && <p className="text-sm whitespace-pre-wrap text-muted-foreground">{source.usage_notes}</p>}{!sourceAllowsPublish && <p className="text-sm text-destructive">来源需要有效许可与本机可用确认，当前不能发布。</p>}</> : <p className="text-sm text-destructive">未读取到此资产的来源记录，当前不能发布。</p>}<Button variant="outline" size="sm" onClick={() => void sources.refetch()} disabled={sources.isFetching || publish.isPending}>刷新来源许可</Button></section>
      <p className="text-xs break-all">尝试 {attempt.id} · 核对决定 {latest?.id}</p><ul className="space-y-2">{attempt.artifacts.map(artifact => <li className="rounded-md border p-3" key={artifact.id}><p className="text-sm font-medium">{artifact.name} <Badge variant="outline">{formatBytes(artifact.byte_size)}</Badge></p><p className="mt-1 text-xs break-all text-muted-foreground">{artifact.content_sha256}</p></li>)}</ul>
      {publish.isError && <ReadError error={publish.error} />}<Button disabled={publish.isPending || hardBlocked || !approved || frozen || !sourceAllowsPublish} onClick={() => publish.mutate()}>{publish.isPending ? '正在发布…' : '确认发布派生结果'}</Button>
    </DialogShell>}
  </div>
}
