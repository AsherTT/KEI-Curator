import { useId, useState } from 'react'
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

export function AttemptReview({ state, attempt, run, sourceId }: { state: AttemptReleaseState; attempt: ProcessingAttemptRead; run: ProcessingRunRead; sourceId: string }) {
  const id = useId()
  const client = useQueryClient()
  const keyForReview = useRequestKey()
  const keyForPublish = useRequestKey()
  const [reviewer, setReviewer] = useState('')
  const [note, setNote] = useState('')
  const [scope, setScope] = useState<ScopeInput[]>([{ id: crypto.randomUUID(), artifact: '', locator: '', note: '' }])
  const [confirmed, setConfirmed] = useState<string[]>([])
  const [validation, setValidation] = useState('')
  const [notice, setNotice] = useState('')
  const [publishing, setPublishing] = useState(false)
  // 每次打开确认清单都重新读取来源，不能把预填许可或旧页面缓存当作批准依据。
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources(), enabled: publishing, staleTime: 0 })
  const source = sources.data?.find(item => item.id === sourceId)
  const sourceAllowsPublish = sources.isSuccess && !sources.isFetching && Boolean(source?.approved_for_use && source.license_name?.trim())
  const latest = state.reviews.reduce<typeof state.reviews[number] | undefined>((best, item) => !best || item.revision > best.revision ? item : best, undefined)
  const complete = state.requirements.every(requirement => confirmed.includes(requirement.id))
  const approved = latest?.decision === 'approved' && latest.evidence_sha256 === state.evidence_sha256 && state.requirements.every(requirement => latest.confirmed_items.includes(requirement.id))
  const hardBlocked = state.automatic_status !== 'passed'
  const frozen = Boolean(state.release)
  const review = useMutation({
    mutationFn: (input: ReviewRequest) => api.reviewAttempt(attempt.id, input, keyForReview({ attempt: attempt.id, input })),
    onSuccess: async result => { setNotice(result.decision === 'approved' ? '核对通过已记录' : '驳回决定已记录'); await refreshProcessing(client) },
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

  function editScope(row: string, update: Partial<ScopeInput>) { setScope(items => items.map(item => item.id === row ? { ...item, ...update } : item)) }

  return <div className="space-y-5">
    <Alert variant={hardBlocked ? 'destructive' : 'default'}><AlertTitle>{hardBlocked ? '自动检查阻断发布' : '自动检查通过，仍需人工核对'}</AlertTitle><AlertDescription>{hardBlocked ? <><p>人工决定不能解除硬失败；可以记录驳回与具体范围，再修正输入或配置重新加工。</p><ul className="list-disc space-y-1 pl-5">{state.blockers.map((blocker, index) => <li key={index}>{blocker}</li>)}</ul></> : '一次通过决定必须覆盖当前尝试的全部必需项；多条决定不拼接放行。未发布时可追加决定纠正误驳回，发布后本次核对冻结。'}</AlertDescription></Alert>
    <p className="text-xs text-muted-foreground break-all">当前证据 SHA-256：{state.evidence_sha256}</p>
    {notice && <p role="status" className="text-sm font-medium">{notice}</p>}
    {validation && <p role="alert" className="text-sm text-destructive">{validation}</p>}
    {review.isError && <ReadError error={review.error} />}
    {!frozen && <form onSubmit={event => { event.preventDefault(); submit('approved') }} className="space-y-5">
      <FieldSet disabled={review.isPending || publish.isPending}><FieldLegend>本次必需核对项 · {confirmed.filter(item => state.requirements.some(requirement => requirement.id === item)).length} / {state.requirements.length}</FieldLegend>
        <p className="text-sm text-muted-foreground">核对前请打开你保存的原件，并按以下位置对照提取结果；确认实际内容后逐项勾选。勾选项只用于当前尝试，不解除原件隔离。</p>
        {state.requirements.length === 0 ? <p className="text-sm text-muted-foreground">服务端未登记必需核对项；自动阻断信息仍然有效。</p> : state.requirements.map((requirement, index) => <div key={requirement.id} className="space-y-2 rounded-md border p-3"><Field orientation="horizontal"><Checkbox id={`${id}-requirement-${index}`} checked={confirmed.includes(requirement.id)} onCheckedChange={checked => setConfirmed(items => checked === true ? [...new Set([...items, requirement.id])] : items.filter(item => item !== requirement.id))} /><FieldLabel htmlFor={`${id}-requirement-${index}`} className="break-words">{requirement.detail}</FieldLabel></Field><p className="text-xs text-muted-foreground break-all">{requirement.id}</p><PositionSummary label={`必需项位置 ${requirement.id}`} value={requirement.location} /></div>)}
      </FieldSet>
      <FieldGroup>
        <Field><FieldLabel htmlFor={`${id}-reviewer`}>核对人（本机填写）</FieldLabel><Input id={`${id}-reviewer`} required maxLength={200} value={reviewer} disabled={review.isPending} onChange={event => setReviewer(event.target.value)} /><FieldDescription>此字段是本机填写的记录，不是登录身份或授权认证。</FieldDescription></Field>
        <FieldSet disabled={review.isPending}><FieldLegend>核对范围</FieldLegend>{scope.map((item, index) => <div key={item.id} className="space-y-4 rounded-md border p-3"><p className="text-sm font-medium">范围 {index + 1}</p><Field><FieldLabel htmlFor={`${id}-artifact-${item.id}`}>核对产物</FieldLabel><NativeSelect id={`${id}-artifact-${item.id}`} value={item.artifact} onChange={event => editScope(item.id, { artifact: event.target.value })}><NativeSelectOption value="">当前尝试的整体证据</NativeSelectOption>{attempt.artifacts.map(artifact => <NativeSelectOption key={artifact.id} value={artifact.id}>{artifact.name}</NativeSelectOption>)}</NativeSelect></Field><Field><FieldLabel htmlFor={`${id}-locator-${item.id}`}>核对位置与范围</FieldLabel><Textarea id={`${id}-locator-${item.id}`} required rows={3} maxLength={2000} value={item.locator} placeholder="例如：Semantics!A1:A16；单位万元；核对公式缓存和已知缺项" onChange={event => editScope(item.id, { locator: event.target.value })} /><FieldDescription>写明实际核对的位置与范围，例如第 2 页 b12–18，或 images/train/scene.png 中的指定标注。</FieldDescription></Field><Field><FieldLabel htmlFor={`${id}-scope-${item.id}`}>核对范围说明</FieldLabel><Textarea id={`${id}-scope-${item.id}`} required maxLength={2000} value={item.note} onChange={event => editScope(item.id, { note: event.target.value })} /></Field>{scope.length > 1 && <Button type="button" variant="outline" size="sm" onClick={() => setScope(items => items.filter(row => row.id !== item.id))}>移除此范围</Button>}</div>)}<Button type="button" variant="outline" className="self-start" disabled={scope.length >= 100} onClick={() => setScope(items => [...items, { id: crypto.randomUUID(), artifact: '', locator: '', note: '' }])}>添加核对范围</Button></FieldSet>
        <Field><FieldLabel htmlFor={`${id}-note`}>核对说明</FieldLabel><Textarea id={`${id}-note`} required maxLength={2000} rows={3} disabled={review.isPending} value={note} onChange={event => setNote(event.target.value)} /><FieldDescription>记录判断依据与结论；不要仅填写“已阅”。</FieldDescription></Field>
      </FieldGroup>
      <div className="flex flex-wrap gap-2"><Button type="submit" disabled={review.isPending || hardBlocked || !complete}>{review.isPending ? '正在记录…' : '通过全部必需项'}</Button><Button type="button" variant="outline" disabled={review.isPending} onClick={() => submit('rejected')}>驳回本次范围</Button></div>
    </form>}
    <div className="space-y-3 rounded-lg border p-4"><h3 className="text-sm font-medium">发布状态</h3>{frozen ? <><p className="text-sm">{state.release?.withdrawn_at ? '此发布已永久撤回，不能复活。' : '已发布固定清单，人工核对决定已冻结。'} 请在资产的“派生发布与历史”查看和获取。</p>{state.release?.withdrawn_at && <p className="text-sm">撤回于 {formatDate(state.release.withdrawn_at)} · 原因：{state.release.withdrawal_reason}</p>}<p className="text-xs text-muted-foreground break-all">发布 {state.release?.id} · 绑定决定 {state.release?.review_id}</p></> : <><p className="text-sm text-muted-foreground">{approved ? `最新完整通过决定：第 ${latest?.revision} 次；发布绑定这一次决定及当前证据。` : '尚无当前证据的最新完整通过决定，不能发布。'}</p><Button disabled={!approved || hardBlocked || publish.isPending} onClick={() => setPublishing(true)}>核对发布清单</Button></>}</div>
    <section className="space-y-3" aria-label="人工核对历史"><h3 className="text-sm font-medium">人工核对历史</h3>{state.reviews.length === 0 ? <p className="text-sm text-muted-foreground">尚无人工核对决定。</p> : [...state.reviews].sort((a, b) => b.revision - a.revision).map(item => <details key={item.id} className="rounded-md border p-3"><summary className="cursor-pointer text-sm">第 {item.revision} 次 · {item.decision === 'approved' ? '通过' : '驳回'} · {item.reviewer} · {formatDate(item.created_at)} {latest?.id === item.id && '· 最新决定'}</summary><div className="mt-3 space-y-3"><p className="text-sm whitespace-pre-wrap">{item.note}</p><p className="text-xs break-all text-muted-foreground">决定 {item.id} · 策略 {item.policy_version} · 证据 {item.evidence_sha256}</p><JsonBlock label="已核对范围" value={item.scope} /><JsonBlock label="本次已确认项" value={item.confirmed_items} /></div></details>)}</section>
    {publishing && <DialogShell title="固定派生发布清单" subtitle="发布绑定当前尝试、最新完整通过决定与以下全部登记产物。" onClose={() => setPublishing(false)} busy={publish.isPending}>
      <Alert><AlertTitle>派生交付与原件独立</AlertTitle><AlertDescription>ZIP 含全部登记产物及 manifest，不含原件二进制或输入 ZIP；不冒称完整训练数据包。发布时服务端重新核对证据、人工决定和来源许可。</AlertDescription></Alert>
      <section className="space-y-3 rounded-md border p-4" aria-label="固定输入与核对依据"><h3 className="text-sm font-medium">固定输入与核对依据</h3><dl className="grid gap-3 text-sm sm:grid-cols-2"><div><dt className="text-muted-foreground">输入版本</dt><dd className="break-all">{run.version_id}</dd></div><div><dt className="text-muted-foreground">处理器与规则</dt><dd className="break-all">{run.processor_name}@{run.processor_version} / {run.rule_version}</dd></div><div className="sm:col-span-2"><dt className="text-muted-foreground">输入 SHA-256</dt><dd className="break-all">{run.input_sha256}</dd></div><div><dt className="text-muted-foreground">最新通过决定的核对人</dt><dd>{latest?.reviewer}</dd></div><div><dt className="text-muted-foreground">核对时间</dt><dd>{formatDate(latest?.created_at)}</dd></div><div className="sm:col-span-2"><dt className="text-muted-foreground">核对说明</dt><dd className="whitespace-pre-wrap break-words">{latest?.note}</dd></div></dl><ul className="space-y-3">{latest?.scope.map((item, index) => <li key={index} className="space-y-1 border-t pt-3 text-sm"><p className="font-medium">范围 {index + 1} · {item.artifact_id ? attempt.artifacts.find(artifact => artifact.id === item.artifact_id)?.name ?? item.artifact_id : '当前尝试的整体证据'}</p>{typeof item.locator.description === 'string' ? <p className="whitespace-pre-wrap break-words">{item.locator.description}</p> : <details><summary className="cursor-pointer">查看已记录位置</summary><JsonBlock value={item.locator} /></details>}<p className="whitespace-pre-wrap break-words text-muted-foreground">{item.note}</p></li>)}</ul></section>
      <section className="space-y-3 rounded-md border p-4" aria-label="当前来源许可"><h3 className="text-sm font-medium">当前来源许可</h3>{sources.isFetching ? <Skeleton className="h-20 w-full" /> : sources.isError ? <ReadError error={sources.error} retry={() => void sources.refetch()} /> : source ? <><p className="text-sm">{source.name} · 许可：{source.license_name || '未登记'}</p><p className="text-sm">{source.approved_for_use ? '本机已确认可用' : '本机未批准或已撤销使用'}</p>{source.usage_notes && <p className="text-sm whitespace-pre-wrap text-muted-foreground">{source.usage_notes}</p>}{!sourceAllowsPublish && <p className="text-sm text-destructive">来源需要有效许可与本机可用确认，当前不能发布。</p>}</> : <p className="text-sm text-destructive">未读取到此资产的来源记录，当前不能发布。</p>}<Button variant="outline" size="sm" onClick={() => void sources.refetch()} disabled={sources.isFetching || publish.isPending}>刷新来源许可</Button></section>
      <p className="text-xs break-all">尝试 {attempt.id} · 核对决定 {latest?.id}</p><ul className="space-y-2">{attempt.artifacts.map(artifact => <li className="rounded-md border p-3" key={artifact.id}><p className="text-sm font-medium">{artifact.name} <Badge variant="outline">{formatBytes(artifact.byte_size)}</Badge></p><p className="mt-1 text-xs break-all text-muted-foreground">{artifact.content_sha256}</p></li>)}</ul>
      {publish.isError && <ReadError error={publish.error} />}<Button disabled={publish.isPending || hardBlocked || !approved || frozen || !sourceAllowsPublish} onClick={() => publish.mutate()}>{publish.isPending ? '正在发布…' : '确认发布派生结果'}</Button>
    </DialogShell>}
  </div>
}
