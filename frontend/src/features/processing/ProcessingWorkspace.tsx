import { useId, useState } from 'react'
import type { ReactNode } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router'
import { api } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { Skeleton } from '@/components/ui/skeleton'
import { formatBytes, formatDate, statusNames } from '@/features/catalog/format'
import { todoReturn } from '@/features/portal/workbench-state'
import { CreateRunDialog, processingFormat } from './CreateRunDialog'
import { ReleaseList } from './ReleaseList'
import { RunDetail } from './RunDetail'
import { attemptNames, ReadError } from './shared'
import './workbench.css'

function AssetProcessing({ assetId, sourceId, initialVersionId, assetControls }: {
  assetId: string
  sourceId: string
  initialVersionId?: string
  assetControls?: ReactNode
}) {
  const id = useId()
  const [params] = useSearchParams()
  const releaseId = initialVersionId ? params.get('release') : null
  // 版本、来源许可与资产派生历史相互独立地读取，避免串行等待。
  const versions = useQuery({ queryKey: ['versions', assetId], queryFn: () => api.versions(assetId) })
  const sources = useQuery({ queryKey: ['sources'], queryFn: () => api.sources(), staleTime: 0 })
  const [versionId, setVersionId] = useState(initialVersionId ?? '')
  const pinnedRun = initialVersionId && versionId === initialVersionId ? params.get('run') : null
  const pinnedAttempt = pinnedRun ? params.get('attempt') : null
  const [runId, setRunId] = useState<string | null>(null)
  const [creating, setCreating] = useState(false)
  const [notice, setNotice] = useState('')
  const version = versionId ? versions.data?.find(item => item.id === versionId) : versions.data?.[0]
  const source = sources.data?.find(item => item.id === sourceId)
  const canRead = !sources.isError && !sources.isFetching && Boolean(source?.approved_for_use && source.license_name?.trim())
  const runs = useQuery({ queryKey: ['processing-runs', version?.id], queryFn: ({ signal }) => api.processingRuns(version!.id, signal), enabled: Boolean(version), refetchInterval: query => query.state.data?.some(item => item.status === 'queued' || item.status === 'running') ? 3000 : false })
  const requestedRun = runId ?? pinnedRun
  const selectedRun = requestedRun ? runs.data?.find(run => run.id === requestedRun)?.id : runs.data?.[0]?.id
  function refresh() { void versions.refetch(); void sources.refetch(); void runs.refetch() }
  if (releaseId && initialVersionId) {
    return <ReleaseList assetId={assetId} fixed={{ id: releaseId, versionId: initialVersionId }} />
  }
  const context = <>
      {assetControls}
      {versions.isPending ? <Skeleton className="h-24 w-full" /> :
        versions.isError ? <ReadError error={versions.error} retry={() => void versions.refetch()} /> : version ? <>
          <div className="processing-version-toolbar">
            <Field>
              <FieldLabel htmlFor={id}>固定输入版本</FieldLabel>
              <NativeSelect id={id} value={version.id} onChange={event => {
                setVersionId(event.target.value)
                setRunId(null)
              }}>
                {versions.data?.map(item => <NativeSelectOption key={item.id} value={item.id}>
                  v{item.number} · {item.original_filename} · 原件{statusNames[item.status]}
                </NativeSelectOption>)}
              </NativeSelect>
            </Field>
            <div className="flex flex-wrap gap-2">
              <Button variant="outline" onClick={refresh} disabled={runs.isFetching || versions.isFetching || sources.isFetching}>刷新加工记录</Button>
              <Button disabled={!processingFormat(version.original_filename)} onClick={() => setCreating(true)}>新建加工</Button>
            </div>
          </div>
          <div className="processing-task-picker" aria-label="固定版本的加工任务">
            {runs.isPending ? <Skeleton className="h-16 w-full" /> :
              runs.isError ? <ReadError error={runs.error} retry={() => void runs.refetch()} /> :
              runs.data?.length ? <Field>
                <FieldLabel htmlFor={id + '-run'}>加工任务</FieldLabel>
                <NativeSelect id={id + '-run'} value={selectedRun ?? ''} onChange={event => setRunId(event.target.value)}>
                  {runs.data.map(run => <NativeSelectOption key={run.id} value={run.id}>
                    {run.processor_name}@{run.processor_version} · {attemptNames[run.status]} · {formatDate(run.created_at)} · {run.id}
                  </NativeSelectOption>)}
                </NativeSelect>
              </Field> : <p className="text-sm text-muted-foreground">此固定版本暂无加工任务。</p>}
          </div>
        </> : <p className="text-sm text-muted-foreground">{versionId ? '此资产没有指定的输入版本。' : '此资产尚无输入版本，请先在资产库导入资料。'}</p>}
      {runs.isSuccess && requestedRun && !selectedRun && <p role="status" className="text-sm text-muted-foreground">此输入版本找不到指定加工任务。</p>}
      {notice && <p role="status" className="text-sm">{notice}</p>}
  </>
  return <div className="processing-input-workspace">
    {selectedRun && version
      ? <RunDetail inline key={selectedRun} runId={selectedRun}
          initialAttemptId={selectedRun === pinnedRun ? pinnedAttempt ?? undefined : undefined}
          filename={version.original_filename} versionNumber={version.number}
          context={context} sourceId={sourceId} canRead={canRead}
          onRefreshSource={() => void sources.refetch()} onClose={() => setRunId(null)} />
      : <details className="processing-context" open>
          <summary>加工上下文</summary>
          <div className="processing-context-controls">{context}</div>
        </details>}
    {creating && version && <CreateRunDialog key={version.id} version={version} onClose={() => setCreating(false)}
      onCreated={run => { setCreating(false); setNotice('任务已加入加工队列，等待本机执行。'); setRunId(run.id) }} />}
    {version && <details className="processing-input-detail">
      <summary><Badge variant={version.status === 'quarantined' ? 'destructive' : 'outline'}>原件{statusNames[version.status]}</Badge> 固定输入 · {formatBytes(version.byte_size)} · 查看原件状态</summary>
      <p className="mt-3 text-xs text-muted-foreground break-all">SHA-256 {version.content_sha256}</p>
      <p className="mt-2 text-sm text-muted-foreground">
        {version.status === 'quarantined' ? '原件仍处于隔离状态。受支持格式的派生内容另行核对和发布。' : '原件在资产详情核对；派生结果按本页记录交付。'}
      </p>
      {!processingFormat(version.original_filename) && <p className="text-sm text-muted-foreground">此入口支持 PDF、XLSX 与 COCO / YOLO 标注 ZIP。其它原件使用资产库。</p>}
    </details>}
    <details className="processing-release-history">
      <summary>派生发布与历史 · 获取固定 ZIP 或查看撤回依据</summary>
      <ReleaseList assetId={assetId} />
    </details>
  </div>
}

export function ProcessingWorkspace() {
  const [params] = useSearchParams()
  const asset = params.get('asset')
  const version = params.get('version')
  return asset && version ? <PinnedProcessing key={[asset, version, params.get('run'), params.get('attempt')].join(':')} assetId={asset} versionId={version} returnTo={todoReturn(params.get('back'))} /> : <CatalogProcessing />
}

function PinnedProcessing({ assetId, versionId, returnTo }: { assetId: string; versionId: string; returnTo: string | null }) {
  const catalog = useQuery({
    queryKey: ['catalog', { asset_id: assetId, limit: 1 }],
    queryFn: ({ signal }) => api.catalog({ asset_id: assetId, limit: 1 }, signal),
  })
  const item = catalog.data?.items[0]
  return <section className="workspace-section processing-workspace min-w-0" aria-label="固定版本加工">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <h2 className="break-words text-base font-medium">{item?.asset.name ?? '固定版本加工'}</h2>
      <Button variant="outline" asChild><Link to={returnTo ?? "/portal/quality"}>{returnTo ? "返回待办" : "返回加工资产列表"}</Link></Button>
    </div>
    {catalog.isPending ? <Skeleton className="h-32 w-full" /> : catalog.isError ? <ReadError error={catalog.error} retry={() => void catalog.refetch()} /> : item
      ? <AssetProcessing assetId={item.asset.id} sourceId={item.source.id} initialVersionId={versionId} />
      : <p className="py-5 text-sm text-muted-foreground">未找到指定资产。</p>}
  </section>
}

function CatalogProcessing() {
  const id = useId()
  const [search, setSearch] = useState('')
  const [query, setQuery] = useState('')
  const [offset, setOffset] = useState(0)
  const [assetId, setAssetId] = useState('')
  const filters = { q: query, limit: 12, offset }
  const catalog = useQuery({ queryKey: ['catalog', 'processing', filters], queryFn: ({ signal }) => api.catalog(filters, signal) })
  const selected = catalog.data?.items.find(item => item.asset.id === assetId) ?? catalog.data?.items[0]
  const controls = <>
    <form className="flex flex-wrap items-end gap-2" onSubmit={event => {
      event.preventDefault()
      setQuery(search.trim())
      setOffset(0)
      setAssetId('')
    }}>
      <Field className="min-w-40 flex-1">
        <FieldLabel htmlFor={id + '-search'}>搜索加工资产</FieldLabel>
        <Input id={id + '-search'} type="search" value={search} onChange={event => setSearch(event.target.value)} placeholder="资产名称或原文件名" />
      </Field>
      <Button variant="outline" type="submit">搜索资产</Button>
    </form>
    {catalog.data?.items.length ? <>
      <Field>
        <FieldLabel htmlFor={id + '-asset'}>选择加工资产</FieldLabel>
        <NativeSelect id={id + '-asset'} value={selected?.asset.id ?? ''} onChange={event => setAssetId(event.target.value)}>
          {catalog.data.items.map(item => <NativeSelectOption key={item.asset.id} value={item.asset.id}>
            {item.asset.name} · {item.latest_version?.original_filename ?? '无输入版本'}
          </NativeSelectOption>)}
        </NativeSelect>
      </Field>
      <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-muted-foreground">
        <p>第 {offset + 1}–{offset + catalog.data.items.length} 份，共 {catalog.data.total} 份资产</p>
        <div className="flex gap-2">
          <Button size="sm" variant="outline" disabled={offset === 0} onClick={() => { setOffset(value => Math.max(0, value - 12)); setAssetId('') }}>上一页</Button>
          <Button size="sm" variant="outline" disabled={offset + 12 >= catalog.data.total} onClick={() => { setOffset(value => value + 12); setAssetId('') }}>下一页</Button>
        </div>
      </div>
    </> : null}
  </>
  return <section className="workspace-section processing-workspace" aria-labelledby={id + '-heading'}>
    <h2 id={id + '-heading'} className="sr-only">加工记录</h2>
    {selected ? <AssetProcessing key={selected.asset.id} assetId={selected.asset.id} sourceId={selected.source.id} assetControls={controls} /> :
      <div className="processing-context-controls">{controls}
        {catalog.isPending ? <Skeleton className="h-24 w-full" /> : catalog.isError ? <ReadError error={catalog.error} retry={() => void catalog.refetch()} /> :
          <p className="py-4 text-sm text-muted-foreground">未找到资产，请调整搜索或先在资产库导入。</p>}
      </div>}
  </section>
}
