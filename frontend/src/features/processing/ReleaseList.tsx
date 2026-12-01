import { useId, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router'
import { api } from '@/api/client'
import type { ReleaseRead } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Field, FieldDescription, FieldLabel } from '@/components/ui/field'
import { Textarea } from '@/components/ui/textarea'
import { Skeleton } from '@/components/ui/skeleton'
import { DialogShell } from '@/features/catalog/DialogShell'
import { formatBytes, formatDate } from '@/features/catalog/format'
import { ReadError, refreshProcessing } from './shared'

function WithdrawDialog({ release, onClose, onDone }: { release: ReleaseRead; onClose: () => void; onDone: () => void }) {
  const id = useId()
  const client = useQueryClient()
  const [reason, setReason] = useState('')
  const withdraw = useMutation({ mutationFn: () => api.withdrawDerived(release.id, reason.trim()), onSuccess: async () => { await refreshProcessing(client); onDone() } })
  return <DialogShell title="撤回派生发布" subtitle={release.id} onClose={onClose} busy={withdraw.isPending}>
    <p className="text-sm text-muted-foreground">撤回立即停止该派生包的获取，并保留原因与时间。撤回后永久不可恢复；重新加工与核对会生成独立记录。</p>
    <form className="space-y-4" onSubmit={event => { event.preventDefault(); if (reason.trim()) withdraw.mutate() }}>
      <Field><FieldLabel htmlFor={id}>撤回原因</FieldLabel><Textarea id={id} required maxLength={2000} value={reason} onChange={event => setReason(event.target.value)} /><FieldDescription>请写明具体问题与影响范围。</FieldDescription></Field>
      {withdraw.isError && <ReadError error={withdraw.error} />}
      <div className="flex flex-wrap justify-end gap-2"><Button type="button" variant="outline" disabled={withdraw.isPending} onClick={onClose}>取消</Button><Button variant="destructive" type="submit" disabled={!reason.trim() || withdraw.isPending}>{withdraw.isPending ? '正在撤回…' : '确认撤回派生发布'}</Button></div>
    </form>
  </DialogShell>
}

export function ReleaseList({ assetId, fixed }: { assetId: string; fixed?: { id: string; versionId: string } }) {
  const [params] = useSearchParams()
  const back = params.get('back')
  const query = useQuery({ queryKey: ['derived-releases', assetId], queryFn: ({ signal }) => api.derivedReleases(assetId, signal) })
  const [withdrawing, setWithdrawing] = useState<ReleaseRead | null>(null)
  const [notice, setNotice] = useState('')
  const download = useMutation({ mutationFn: (release: ReleaseRead) => api.downloadDerived(release), onSuccess: () => setNotice('派生包已校验并交给浏览器保存。') })
  const records = fixed ? query.data?.filter(release => release.id === fixed.id && release.version_id === fixed.versionId) : query.data
  return <Card><CardHeader><div className="flex flex-wrap justify-between gap-2"><div><CardTitle role="heading" aria-level={3}>派生发布与历史</CardTitle><CardDescription className="mt-1">旧的可用发布需明确选择。新版加工失败不会替代旧发布；每次获取均由服务端重新检查许可。</CardDescription></div><Button variant="outline" size="sm" onClick={() => void query.refetch()} disabled={query.isFetching}>刷新派生历史</Button></div></CardHeader>
    <CardContent className="space-y-4">
      <p className="text-sm text-muted-foreground">派生 ZIP 仅含结构化结果、检查与定位文件、manifest；不含原始二进制图片或输入 ZIP，不代表完整训练包。原件获取请到资产详情。</p>
      {notice && <p role="status" className="text-sm">{notice}</p>}
      {download.isError && <ReadError error={download.error} />}
      {query.isPending ? <Skeleton className="h-32 w-full" /> : query.isError ? <ReadError error={query.error} retry={() => void query.refetch()} /> : !records?.length ? <p className="py-5 text-sm text-muted-foreground">{fixed ? '无法找到指定的派生发布。' : '此资产尚无派生发布。加工完成并通过本次全部必需项核对后，才可发布固定清单。'}</p> : <ul className="space-y-3">{records.map(release => <li key={release.id} className="space-y-3 rounded-lg border p-4">
        <div className="flex flex-wrap justify-between gap-2"><div className="min-w-0"><p className="text-sm font-medium break-all">派生发布 {release.id}</p><p className="mt-1 text-xs text-muted-foreground">发布时间 {formatDate(release.published_at)} · {formatBytes(release.zip_byte_size)}</p></div><Badge variant={release.withdrawn_at ? 'secondary' : release.download_allowed ? 'outline' : 'destructive'}>{release.withdrawn_at ? '已撤回 · 永久停用' : release.download_allowed ? '当前可获取' : '当前获取受限'}</Badge></div>
        <dl className="grid gap-2 text-xs sm:grid-cols-2"><div><dt className="text-muted-foreground">输入版本</dt><dd className="break-all">{release.version_id}</dd></div><div><dt className="text-muted-foreground">固定尝试 / 核对决定</dt><dd className="break-all">{release.attempt_id} / {release.review_id}</dd></div><div><dt className="text-muted-foreground">Manifest SHA-256</dt><dd className="break-all">{release.manifest_sha256}</dd></div><div><dt className="text-muted-foreground">ZIP SHA-256</dt><dd className="break-all">{release.zip_sha256}</dd></div></dl>
        {release.blocked_reasons.length > 0 && <p className="text-sm text-destructive">{release.blocked_reasons.join('；')}</p>}
        {release.withdrawn_at && <p className="text-sm">撤回于 {formatDate(release.withdrawn_at)} · 原因：{release.withdrawal_reason}</p>}
        <div className="flex flex-wrap gap-2">
          <Button asChild size="sm" variant="outline"><Link to={{
            pathname: '/portal/quality',
            search: new URLSearchParams({
              asset: assetId, version: release.version_id, run: release.run_id, attempt: release.attempt_id,
              ...(back ? { back } : {}),
            }).toString(),
          }}>查看发布任务</Link></Button>
          <Button size="sm" aria-label={`获取派生包 ${release.id}`} disabled={Boolean(release.withdrawn_at) || !release.download_allowed || download.isPending} onClick={() => { setNotice(''); download.mutate(release) }}>{download.isPending && download.variables?.id === release.id ? '正在校验派生包…' : '获取派生包'}</Button>
          {!release.withdrawn_at && <Button size="sm" variant="outline" aria-label={`撤回派生发布 ${release.id}`} onClick={() => setWithdrawing(release)}>撤回派生发布</Button>}
        </div>
      </li>)}</ul>}
    </CardContent>
    {withdrawing && <WithdrawDialog release={withdrawing} onClose={() => setWithdrawing(null)} onDone={() => { setWithdrawing(null); setNotice('派生发布已撤回') }} />}
  </Card>
}
