import { useEffect, useState } from 'react'
import { useIsMutating, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router'
import { Database, Plus } from 'lucide-react'
import { api, errorMessage } from '@/api/client'
import type { AssetRead, CatalogFilters, CatalogItem } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Field, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { Skeleton } from '@/components/ui/skeleton'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { AssetDetail } from '@/features/catalog/AssetDetail'
import { ImportDialog } from '@/features/catalog/ImportDialog'
import { SourceManager } from '@/features/catalog/SourceManager'
import { statusNames as versionStatusNames } from '@/features/catalog/format'
import { AssetTable, kindNames } from './AssetTable'
import { rememberVisit, todoReturn } from './workbench-state'

const statusNames = { ...versionStatusNames, empty: '待导入' }
const statusValues = ['ready', 'quarantined', 'published', 'withdrawn', 'empty'] as const
const PAGE_SIZE = 12

export function AssetLibraryPage() {
  const queryClient = useQueryClient()
  const [params, setParams] = useSearchParams()
  const [search, setSearch] = useState('')
  const [q, setQ] = useState('')
  const [kind, setKind] = useState<CatalogFilters['kind']>()
  const status = statusValues.find(value => value === params.get('status'))
  const [offset, setOffset] = useState(0)
  const [dialog, setDialog] = useState<'sources' | 'import' | null>(null)
  const [selected, setSelected] = useState<CatalogItem | null>(null)
  const [notice, setNotice] = useState('')
  const pinnedId = params.get('asset')
  const pinnedVersion = params.get('version') ?? undefined
  const returnTo = todoReturn(params.get('back'))
  const selectionBusy = useIsMutating({ mutationKey: ['version-action'] }) > 0
  useEffect(() => {
    const openImport = params.get('import') === '1'
    const focusSearch = params.get('focus') === 'search'
    if (!openImport && !focusSearch) return
    if (openImport) setDialog('import')
    if (focusSearch) document.getElementById('asset-search')?.focus({ preventScroll: true })
    const next = new URLSearchParams(params)
    if (openImport) next.delete('import')
    if (focusSearch) next.delete('focus')
    setParams(next, { replace: true })
  }, [params, setParams])
  useEffect(() => {
    const timer = setTimeout(() => { setQ(search.trim()); setOffset(0) }, 250)
    return () => clearTimeout(timer)
  }, [search])
  useEffect(() => { setOffset(0) }, [status])
  const filters: CatalogFilters = { q, kind, status, limit: PAGE_SIZE, offset }
  const catalog = useQuery({ queryKey: ['catalog', filters], queryFn: ({ signal }) => api.catalog(filters, signal) })
  useEffect(() => {
    if (catalog.data && offset > 0 && offset >= catalog.data.total) {
      setOffset(Math.max(0, Math.ceil(catalog.data.total / PAGE_SIZE) - 1) * PAGE_SIZE)
    }
  }, [catalog.data, offset])
  const pinned = useQuery({
    queryKey: ['catalog', { asset_id: pinnedId, limit: 1 }],
    queryFn: ({ signal }) => api.catalog({ asset_id: pinnedId!, limit: 1 }, signal),
    enabled: Boolean(pinnedId),
  })
  const currentSelection = pinnedId
    ? pinned.data?.items[0] ?? null
    : selected ? (catalog.data?.items.find(item => item.asset.id === selected.asset.id) ?? selected) : null
  function clearPin() {
    if (!pinnedId) return
    const next = new URLSearchParams(params)
    next.delete('asset')
    next.delete('version')
    setParams(next, { replace: true })
  }
  const filtered = Boolean(q || kind || status)
  const total = catalog.data?.total ?? 0
  const setStatusFilter = (value: string) => {
    const next = new URLSearchParams(params)
    const valid = statusValues.find(status => status === value)
    if (valid) next.set('status', valid)
    else next.delete('status')
    if (next.toString() !== params.toString()) setParams(next)
    setOffset(0)
  }
  const clearFilters = (closePin = false) => {
    setSearch(''); setQ(''); setKind(undefined); setOffset(0)
    const next = new URLSearchParams(params)
    next.delete('status')
    if (closePin) { next.delete('asset'); next.delete('version') }
    if (next.toString() !== params.toString()) setParams(next)
  }

  async function imported(asset: AssetRead) {
    setDialog(null)
    clearFilters(true)
    setNotice(`「${asset.name}」的导入结果已保存，请打开资料查看质量与版本。`)
    void queryClient.invalidateQueries({ queryKey: ['catalog'] })
    try {
      const [sources, versions] = await Promise.all([api.sources(), api.versions(asset.id)])
      const source = sources.find(item => item.id === asset.source_id)
      if (source) setSelected({ asset, source, latest_version: versions[0] ?? null, deliverable_version: versions.find(version => version.download_allowed) ?? null })
    } catch (error) {
      setNotice(`导入结果已保存。暂时无法打开详情：${errorMessage(error)}`)
    }
  }

  return <div className="workspace-page assets-page">
    <header className="workspace-heading assets-heading"><div><h2>全部资产</h2><p className="workspace-muted">核对资料、版本与来源。</p></div><div className="assets-actions">{returnTo && <Button asChild variant="outline"><Link to={returnTo}>返回待办</Link></Button>}<Button variant="outline" onClick={() => setDialog('sources')}>来源与许可</Button><Button onClick={() => setDialog('import')}><Plus data-icon="inline-start" />导入资料</Button></div></header>
    <div className="assets-viewbar"><ToggleGroup type="single" value={kind ?? 'all'} onValueChange={value => { if (value) { setKind(value === 'all' ? undefined : value as AssetRead['kind']); setOffset(0) } }} className="assets-types" aria-label="按资料类型筛选"><ToggleGroupItem value="all">全部</ToggleGroupItem>{Object.entries(kindNames).map(([value, label]) => <ToggleGroupItem key={value} value={value}>{label}</ToggleGroupItem>)}</ToggleGroup></div>
    <div className="assets-toolbar">
      <Field className="assets-search"><FieldLabel htmlFor="asset-search" className="sr-only">搜索资料名称</FieldLabel><Input id="asset-search" type="search" maxLength={200} value={search} onChange={event => setSearch(event.target.value)} placeholder="搜索资料名称" autoComplete="off" /></Field>
      <Field className="assets-status"><FieldLabel htmlFor="asset-status" className="sr-only">最新状态</FieldLabel><NativeSelect id="asset-status" aria-label="按最新版本状态筛选" value={status ?? ''} onChange={event => setStatusFilter(event.target.value)}><NativeSelectOption value="">全部状态</NativeSelectOption>{Object.entries(statusNames).map(([value, label]) => <NativeSelectOption key={value} value={value}>{label}</NativeSelectOption>)}</NativeSelect></Field>
      <p className="assets-count" aria-live="polite">{catalog.data ? `${filtered ? '找到' : '共'} ${total} 份资料` : '正在读取资料'}</p>
    </div>
    {notice && <Alert role="status"><AlertTitle>导入提示</AlertTitle><AlertDescription><p>{notice}</p><Button variant="ghost" size="sm" onClick={() => setNotice('')}>关闭提示</Button></AlertDescription></Alert>}
    {pinnedId && (pinned.isError || (pinned.isSuccess && !currentSelection)) && <Alert variant="destructive"><AlertTitle>无法打开指定资产</AlertTitle><AlertDescription><p>{pinned.isError ? errorMessage(pinned.error) : '该资产不在当前目录中。'}</p><Button size="sm" variant="outline" onClick={clearPin}>返回资产列表</Button></AlertDescription></Alert>}
    <div className="assets-library-layout" data-inspector={Boolean(currentSelection)}>
    <div className="assets-library-main">
    <div aria-busy={catalog.isFetching}>
      {catalog.isPending && <div className="flex flex-col gap-3" role="status"><span className="sr-only">正在整理资料列表</span><Skeleton className="h-10 w-full" /><Skeleton className="h-64 w-full" /></div>}
      {catalog.isError && <Alert variant="destructive"><AlertTitle role="heading" aria-level={2}>暂时读不到资料</AlertTitle><AlertDescription><p>{errorMessage(catalog.error)}</p><Button variant="outline" onClick={() => void catalog.refetch()}>重新读取</Button></AlertDescription></Alert>}
      {catalog.isSuccess && catalog.data.items.length === 0 && <Empty className="border"><EmptyHeader><EmptyMedia variant="icon"><Database /></EmptyMedia><EmptyTitle role="heading" aria-level={2}>{filtered ? '没有找到匹配的资料' : '把第一份资料放进来'}</EmptyTitle><EmptyDescription>{filtered ? '试试其他名称，或清除类型与状态筛选。' : '先登记来源与许可，再导入文本、表格或静态图片。'}</EmptyDescription></EmptyHeader><EmptyContent>{filtered ? <><Button variant="outline" onClick={() => clearFilters()}>清除筛选</Button>{q && Array.from(q).length <= 80 && <Button asChild><Link to={'/portal/knowledge?' + new URLSearchParams({ q })}>到正文中搜索「{q}」</Link></Button>}</> : <Button onClick={() => setDialog('import')}>导入第一份资料</Button>}</EmptyContent></Empty>}
      {catalog.isSuccess && catalog.data.items.length > 0 && <AssetTable items={catalog.data.items} selectedId={currentSelection?.asset.id} disabled={selectionBusy} onOpen={item => {
        clearPin()
        setSelected(item)
        rememberVisit('/portal/assets', new URLSearchParams({ asset: item.asset.id, ...(item.latest_version ? { version: item.latest_version.id } : {}) }))
      }} />}
    </div>
    {catalog.isSuccess && <nav className="assets-list-footer" aria-label="资料分页"><span>{total ? `显示 ${offset + 1}–${Math.min(offset + PAGE_SIZE, total)} / ${total} 份资料` : '0 份资料'}</span><div className="assets-pagination"><Button variant="ghost" size="sm" disabled={offset === 0 || catalog.isFetching} onClick={() => setOffset(value => Math.max(0, value - PAGE_SIZE))}>上一页</Button><span>第 {total ? Math.floor(offset / PAGE_SIZE) + 1 : 0} / {Math.ceil(total / PAGE_SIZE)} 页</span><Button variant="ghost" size="sm" disabled={offset + PAGE_SIZE >= total || catalog.isFetching} onClick={() => setOffset(value => value + PAGE_SIZE)}>下一页</Button></div></nav>}
    </div>
    {currentSelection && <AssetDetail key={`${currentSelection.asset.id}:${pinnedId ? pinnedVersion ?? '' : ''}`} item={currentSelection} initialVersionId={pinnedId ? pinnedVersion : undefined} presentation="inspector" onClose={() => { clearPin(); setSelected(null) }} />}
    </div>
    <p className="assets-footnote">基础检查通过后，经来源许可批准方可发布。获取操作始终核对服务器的最新状态。</p>
    {dialog === 'sources' && <SourceManager onClose={() => setDialog(null)} />}
    {dialog === 'import' && <ImportDialog onClose={() => setDialog(null)} onImported={imported} />}
  </div>
}
