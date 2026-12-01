import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, ChevronRight, Download, FileText, FolderOpen, RefreshCw, Search } from 'lucide-react'
import { Link, useSearchParams } from 'react-router'
import { api, ApiError, downloadCitation, errorMessage } from '@/api/client'
import type { CitationRead, IndexBuild } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from '@/components/ui/empty'
import { Field, FieldGroup, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { useIsMobile } from '@/hooks/use-mobile'
import { DatasetWorkspace, FixedDatasetDelivery } from './KnowledgeDatasets'
import { FixedTableDelivery, TableWorkspace } from './KnowledgeTables'
import { readFixedDelivery, rememberVisit, saveFixedDelivery } from '@/features/portal/workbench-state'
import type { FixedDelivery } from '@/features/portal/workbench-state'
import './knowledge.css'

const dateFormat = new Intl.DateTimeFormat('zh-CN', { dateStyle: 'medium', timeStyle: 'short' })
const readOptions = { retry: false, staleTime: 0, gcTime: 0, refetchOnWindowFocus: 'always' } as const
const noLongerAvailable = (error: unknown) =>
  error instanceof ApiError && (error.status === 404 || error.status === 409)
const deliveryDescriptions = {
  citation: '按固定版本、来源与引用位置交付。',
  table: '按固定版本、工作表、筛选与页范围交付。',
  dataset: '按固定发布和筛选条件交付匹配的图片。',
} as const

function locationLabel({ location }: CitationRead) {
  return location.page ? `第 ${location.page} 页 · 文本块 ${location.block}` : `第 ${location.paragraph} 段`
}

function CitationFacts({ citation }: { citation: CitationRead }) {
  return <dl className="knowledge-facts">
    <dt>固定版本</dt><dd>v{citation.version_number}</dd>
    <dt>来源</dt><dd>{citation.source_name}</dd>
    <dt>许可</dt><dd>{citation.license_name}{citation.usage_notes ? <p>{citation.usage_notes}</p> : null}</dd>
    <dt>质量</dt><dd>{citation.derived_review_id ? '派生内容经人工核对发布' : citation.original_quality.scope}</dd>
    <dt>发布日期</dt><dd>{dateFormat.format(new Date(citation.published_at))}</dd>
  </dl>
}

function ReadError({ error, retry, fixed = false }: { error: unknown; retry: () => void; fixed?: boolean }) {
  return <Alert variant="destructive">
    <AlertTitle>{fixed && noLongerAvailable(error) ? '固定引用已不可用' : '操作未完成'}</AlertTitle>
    <AlertDescription>
      <p>{errorMessage(error)}</p>
      <Button variant="outline" onClick={retry}>重试</Button>
    </AlertDescription>
  </Alert>
}

function Loading({ label }: { label: string }) {
  return <div role="status" className="grid gap-3">
    <span>{label}</span>
    <Skeleton className="h-3 w-3/4" aria-hidden />
    <Skeleton className="h-3 w-1/2" aria-hidden />
  </div>
}

function BuildNotice({ result }: { result: IndexBuild }) {
  return <p role="status" className="text-sm text-muted-foreground">
    已更新 {result.indexed_documents} 个可定位文档
    {result.unlocated_documents > 0 ? `，另有 ${result.unlocated_documents} 个文档缺少可核实定位` : null}。
  </p>
}

export function KnowledgePage() {
  const mobile = useIsMobile()
  const queryClient = useQueryClient()
  const [params, setParams] = useSearchParams()
  const fixedLink = params.get('citation')
  const selectedView = params.get('view')
  const view = !fixedLink && (selectedView === 'tables' || selectedView === 'datasets') ? selectedView : 'documents'
  const submitted = params.get('q')?.trim() ?? ''
  const deliveryLink = params.get('delivery') === '1'
  const [keyword, setKeyword] = useState(submitted)
  const [selected, setSelected] = useState<string | null>(null)
  const [mobileDetail, setMobileDetail] = useState(false)
  const [pinned, setPinned] = useState(readFixedDelivery)
  const [deliveryOpen, setDeliveryOpen] = useState(deliveryLink)
  const [saveFailed, setSaveFailed] = useState(false)
  useEffect(() => {
    setKeyword(submitted)
    setSelected(null)
    setMobileDetail(false)
  }, [submitted])
  useEffect(() => {
    if (deliveryLink) setDeliveryOpen(true)
  }, [deliveryLink])
  const inputRef = useRef<HTMLInputElement>(null)
  const detailHeading = useRef<HTMLHeadingElement>(null)
  const resultList = useRef<HTMLUListElement>(null)
  const returnResultId = useRef<string | null>(null)
  const deliveryTrigger = useRef<HTMLButtonElement>(null)
  const deliveryToolbar = useRef<HTMLButtonElement>(null)
  const returnFocus = useRef(false)
  const pinnedCitation = pinned?.kind === 'citation' ? pinned.id : null

  const search = useQuery({
    ...readOptions, queryKey: ['knowledge', 'search', submitted],
    queryFn: ({ signal }) => api.searchDocuments(submitted, signal), enabled: view === 'documents' && Boolean(submitted),
  })
  const fixed = useQuery({
    ...readOptions, queryKey: ['knowledge', 'delivery', pinnedCitation],
    queryFn: ({ signal }) => api.citation(pinnedCitation!, signal),
    enabled: deliveryOpen && Boolean(pinnedCitation),
  })
  const download = useMutation({ mutationFn: downloadCitation })
  const deniedId = deliveryOpen && (noLongerAvailable(fixed.error) || noLongerAvailable(download.error)) ? pinnedCitation : null
  const results = search.isFetching || search.isError ? undefined : search.data?.results.filter(result => result.id !== deniedId)
  const activeId = fixedLink ?? selected ?? results?.[0]?.id
  const showMobileDetail = mobile && (mobileDetail || Boolean(fixedLink))
  const citation = useQuery({
    ...readOptions, queryKey: ['knowledge', 'citation', activeId],
    queryFn: ({ signal }) => api.citation(activeId!, signal),
    enabled: view === 'documents' && Boolean(activeId && (!mobile || showMobileDetail)),
  })
  const rebuild = useMutation({
    mutationFn: api.rebuildDocumentIndex,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['knowledge'] }),
  })

  useEffect(() => {
    if (deniedId) {
      void queryClient.invalidateQueries({ queryKey: ['knowledge', 'search'] })
      void queryClient.invalidateQueries({ queryKey: ['knowledge', 'citation'] })
    }
  }, [deniedId, queryClient])

  useEffect(() => {
    if (showMobileDetail) detailHeading.current?.focus()
    else if (returnFocus.current) {
      returnFocus.current = false
      const id = returnResultId.current
      const result = id ? resultList.current?.querySelector<HTMLButtonElement>(`[data-citation-id="${CSS.escape(id)}"]`) : null
      if (result) result.focus()
      else inputRef.current?.focus()
    }
  }, [showMobileDetail])

  function clearLink() {
    if (fixedLink) setParams(previous => {
      const next = new URLSearchParams(previous)
      next.delete('citation')
      return next
    }, { replace: true })
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const query = keyword.trim()
    if (!query) return
    setSelected(null)
    if (submitted === query) {
      clearLink()
      void search.refetch()
    } else {
      const next = new URLSearchParams(params)
      next.delete('citation')
      next.set('q', query)
      setParams(next)
    }
  }

  function backToResults() {
    returnFocus.current = true
    clearLink()
    setMobileDetail(false)
  }

  function chooseView(nextView: string) {
    setMobileDetail(false)
    setParams(previous => {
      const next = new URLSearchParams(previous)
      next.delete('citation')
      if (nextView === 'tables' || nextView === 'datasets') next.set('view', nextView)
      else next.delete('view')
      return next
    }, { replace: true })
  }

  function openDelivery(trigger: HTMLButtonElement, selection?: FixedDelivery) {
    deliveryTrigger.current = trigger
    download.reset()
    if (selection) {
      setPinned(selection)
      setSaveFailed(!saveFixedDelivery(selection))
    }
    setDeliveryOpen(true)
  }

  function changeDeliveryOpen(open: boolean) {
    setDeliveryOpen(open)
    if (!open && deliveryLink) {
      const next = new URLSearchParams(params)
      next.delete('delivery')
      setParams(next, { replace: true })
    }
  }

  const detail = citation.isFetching || citation.isError || activeId === deniedId ? undefined : citation.data
  const fixedCitation = fixed.isFetching || fixed.isError || noLongerAvailable(download.error) ? undefined : fixed.data
  const visibleCitationId = (deliveryOpen ? fixedCitation : detail)?.id
  useEffect(() => {
    if (visibleCitationId) rememberVisit('/portal/knowledge', new URLSearchParams({ citation: visibleCitationId }))
  }, [visibleCitationId])

  return <section className="knowledge-page workspace-page" onKeyDown={event => {
    if (event.key === 'Escape' && view === 'documents' && showMobileDetail && !deliveryOpen) backToResults()
  }}>
    <Tabs value={view} onValueChange={chooseView} className="min-w-0 gap-4">
    <div className="knowledge-toolbar">
      <TabsList aria-label="资料类型">
        <TabsTrigger value="documents">文档检索</TabsTrigger>
        <TabsTrigger value="tables">表格查询</TabsTrigger>
        <TabsTrigger value="datasets">图片与数据集</TabsTrigger>
      </TabsList>
      <div className="knowledge-toolbar-actions">
        {view === 'documents' ? <Button variant="outline" disabled={rebuild.isPending} onClick={() => rebuild.mutate()}>
          <RefreshCw data-icon="inline-start" />{rebuild.isPending ? '正在更新索引…' : '更新索引'}
        </Button> : null}
        <Button ref={deliveryToolbar} onClick={event => openDelivery(event.currentTarget)}>
          <FolderOpen data-icon="inline-start" />交付清单{pinned ? '（1）' : ''}
        </Button>
      </div>
    </div>

    <TabsContent value="documents" className="min-w-0 gap-4 data-[state=active]:grid">
    <h2 className="sr-only">文档检索</h2>
    {rebuild.isError ? <ReadError error={rebuild.error} retry={() => rebuild.mutate()} /> : null}
    {rebuild.isSuccess ? <BuildNotice result={rebuild.data} /> : null}

    {showMobileDetail ? <Button variant="secondary" className="self-start" onClick={backToResults}>
      <ArrowLeft data-icon="inline-start" />返回检索结果
    </Button> : <form className="knowledge-search" onSubmit={submit} role="search">
      <FieldGroup>
        <Field>
          <FieldLabel htmlFor="knowledge-keyword" className="sr-only">文档关键词</FieldLabel>
          <Input ref={inputRef} id="knowledge-keyword" type="search" value={keyword} maxLength={80} autoComplete="off"
            onChange={event => setKeyword(event.target.value)} placeholder="输入文档关键词" />
        </Field>
      </FieldGroup>
      <Button type="submit" disabled={!keyword.trim()}>
        <Search data-icon="inline-start" />搜索文档
      </Button>
    </form>}

    <div className="knowledge-grid" data-detail={Boolean(activeId)}>
      {!showMobileDetail ? <Card className="knowledge-card" aria-label="检索结果">
        <CardHeader className="knowledge-card-header">
          <CardTitle>检索结果</CardTitle>
          {results && search.data?.index ? <span role="status" className="text-xs text-muted-foreground">显示 {results.length} 处引用</span> : null}
        </CardHeader>
        <CardContent className={results?.length ? 'p-0' : undefined}>
          {!submitted ? <Empty><EmptyHeader><EmptyTitle>输入关键词查看已发布文档</EmptyTitle></EmptyHeader></Empty> :
            search.isFetching ? <Loading label="正在检索文档…" /> :
            search.isError ? <ReadError error={search.error} retry={() => { void search.refetch() }} /> :
            !search.data?.index ? <Empty>
              <EmptyHeader><EmptyTitle>尚未构建文档索引</EmptyTitle><EmptyDescription>更新索引以纳入已经发布的文档。</EmptyDescription></EmptyHeader>
              <EmptyContent><Button variant="outline" disabled={rebuild.isPending} onClick={() => rebuild.mutate()}>构建索引</Button></EmptyContent>
            </Empty> :
            !results?.length ? <Empty><EmptyHeader>
              <EmptyTitle>没有匹配的引用</EmptyTitle><EmptyDescription>试试文档中的关键词，或更新索引纳入最新发布。</EmptyDescription>
            </EmptyHeader></Empty> :
            <ul className="knowledge-results" ref={resultList}>
              {results.map(result => <li key={result.id}>
                <button type="button" className="knowledge-result" data-citation-id={result.id} aria-pressed={activeId === result.id} onClick={() => {
                  returnResultId.current = result.id
                  clearLink()
                  setSelected(result.id)
                  if (mobile) setMobileDetail(true)
                  if (activeId === result.id) void citation.refetch()
                }}>
                  <span className="knowledge-file-icon"><FileText aria-hidden size={18} /></span>
                  <span className="min-w-0">
                    <strong className="knowledge-result-title">{result.title}</strong>
                    <span className="knowledge-result-meta"><Badge variant="secondary">v{result.version_number}</Badge>{locationLabel(result)} · {result.source_name}</span>
                    <span className="knowledge-result-excerpt">{result.excerpt}</span>
                  </span>
                  <ChevronRight size={16} aria-hidden />
                </button>
              </li>)}
            </ul>}
        </CardContent>
      </Card> : null}

      {activeId && (!mobile || showMobileDetail) ? <Card className="knowledge-card" aria-label="引用定位">
        <CardHeader className="knowledge-card-header">
          <h3 ref={detailHeading} tabIndex={-1} className="font-semibold">引用定位</h3>
          {detail ? <Badge variant="secondary">已发布</Badge> : null}
        </CardHeader>
        <CardContent className="grid gap-4">
          {citation.isFetching ? <Loading label="正在核对引用…" /> : citation.isError ?
            <ReadError fixed error={citation.error} retry={() => { void citation.refetch() }} /> : detail ? <>
              <div className="min-w-0 break-all">
                <h4 className="font-semibold">{detail.title}</h4>
                <p className="text-xs text-muted-foreground">{detail.filename} · {locationLabel(detail)}</p>
              </div>
              <blockquote className="knowledge-excerpt">{detail.excerpt}</blockquote>
              <CitationFacts citation={detail} />
            </> : null}
        </CardContent>
        {detail ? <CardFooter className="knowledge-footer">
          <Button asChild variant="outline"><Link to={`/portal/assets?asset=${detail.asset_id}&version=${detail.version_id}`}>查看来源版本</Link></Button>
          <Button onClick={event => openDelivery(event.currentTarget, { kind: 'citation', id: detail.id })}>固定此引用</Button>
        </CardFooter> : null}
      </Card> : null}
    </div>
    </TabsContent>
    <TabsContent value="tables" className="min-w-0 gap-4 data-[state=active]:grid">
      <h2 className="sr-only">表格查询</h2>
      <TableWorkspace onPin={(trigger, selection) => openDelivery(trigger, { kind: 'table', selection })} />
    </TabsContent>
    <TabsContent value="datasets" className="min-w-0 gap-4 data-[state=active]:grid">
      <h2 className="sr-only">图片与数据集</h2>
      <DatasetWorkspace onPin={(trigger, selection) => openDelivery(trigger, { kind: 'dataset', selection })} />
    </TabsContent>
    </Tabs>

    <Dialog open={deliveryOpen} onOpenChange={changeDeliveryOpen}>
      <DialogContent className={pinned?.kind === 'table' || pinned?.kind === 'dataset' ? 'knowledge-table-delivery' : undefined} onCloseAutoFocus={event => {
        event.preventDefault()
        const trigger = deliveryTrigger.current
        if (trigger?.isConnected) trigger.focus()
        else deliveryToolbar.current?.focus()
      }}>
        <DialogHeader>
          <DialogTitle>固定版本交付</DialogTitle>
          <DialogDescription>{pinned ? deliveryDescriptions[pinned.kind] : '从文档、表格或图片结果中固定一份交付。'}</DialogDescription>
        </DialogHeader>
        {saveFailed && <p role="status" className="text-sm text-muted-foreground">浏览器暂时无法保存，下次打开时可能需要重新固定。</p>}
        {pinned?.kind === 'dataset' ? <FixedDatasetDelivery key={pinned.selection.request.expected_sha256} fixed={pinned.selection} /> :
          pinned?.kind === 'table' ? <FixedTableDelivery fixed={pinned.selection} /> : <>
        {fixed.isFetching ? <Loading label="正在重新核对固定版本…" /> : fixed.isError ?
          <ReadError fixed error={fixed.error} retry={() => { download.reset(); void fixed.refetch() }} /> :
          noLongerAvailable(download.error) ? <ReadError fixed error={download.error} retry={() => { download.reset(); void fixed.refetch() }} /> :
          fixedCitation ? <div className="grid gap-3">
            <h3 className="font-semibold break-all">{fixedCitation.title}</h3>
            <p className="text-sm text-muted-foreground">{locationLabel(fixedCitation)}</p>
            <CitationFacts citation={fixedCitation} />
          </div> : null}
        {download.isError && !noLongerAvailable(download.error) ? <Alert variant="destructive">
          <AlertTitle>清单下载失败</AlertTitle><AlertDescription>{errorMessage(download.error)}</AlertDescription>
        </Alert> : null}
        {fixedCitation ? <DialogFooter>
          <Button disabled={download.isPending} onClick={() => download.mutate(fixedCitation.id)}>
            <Download data-icon="inline-start" />{download.isPending ? '正在下载…' : '下载引用清单'}
          </Button>
        </DialogFooter> : null}
        </>}
      </DialogContent>
    </Dialog>
  </section>
}
