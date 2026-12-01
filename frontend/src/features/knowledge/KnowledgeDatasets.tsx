import { useEffect, useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Download, FolderOpen, Search } from 'lucide-react'
import { Link, useSearchParams } from 'react-router'
import { api, ApiError, datasetMemberUrl, downloadDataset, downloadDatasetMember, errorMessage } from '@/api/client'
import type { DatasetDelivery, DatasetFilter, DatasetMember, DatasetResult, PublishedDataset } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { DialogFooter } from '@/components/ui/dialog'
import { Empty, EmptyHeader, EmptyTitle } from '@/components/ui/empty'
import { Field, FieldGroup, FieldLabel } from '@/components/ui/field'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { rememberVisit } from '@/features/portal/workbench-state'
import './datasets.css'

const readOptions = { retry: false, staleTime: 0, gcTime: 0, refetchOnWindowFocus: 'always' } as const
const initialFilters: DatasetFilter = { category: null, split: null }
const pageSize = 12
const memberName = (member: DatasetMember) => member.path.split('/').at(-1) || member.path
const denied = (error: unknown) => error instanceof ApiError && (error.status === 404 || error.status === 409)

export type FixedDataset = { target: string; request: DatasetDelivery }
type PinDataset = (trigger: HTMLButtonElement, selection: FixedDataset) => void

function Failed({ title, error, retry }: { title: string; error: unknown; retry?: () => void }) {
  return <Alert variant="destructive">
    <AlertTitle>{title}</AlertTitle>
    <AlertDescription>
      <p>{errorMessage(error)}</p>
      {retry ? <Button variant="outline" onClick={retry}>重试</Button> : null}
    </AlertDescription>
  </Alert>
}

function DatasetFacts({ dataset }: { dataset: PublishedDataset }) {
  return <dl className="knowledge-facts">
    <dt>发布版本</dt><dd>v{dataset.version_number}</dd>
    <dt>来源</dt><dd>{dataset.source_name}</dd>
    <dt>许可</dt><dd>{dataset.license_name}{dataset.usage_notes ? <p>{dataset.usage_notes}</p> : null}</dd>
    <dt>质量</dt><dd>已人工核对发布。{dataset.quality.scope}</dd>
  </dl>
}

function DatasetPaginator({ result, onPage }: { result: DatasetResult; onPage: (offset: number) => void }) {
  if (result.total <= result.limit) return null
  const { offset, limit, total } = result
  return <nav className="knowledge-dataset-pages" aria-label="图片分页">
    <Button variant="outline" disabled={offset === 0} onClick={() => onPage(Math.max(0, offset - limit))}>上一页</Button>
    <span>{offset + 1}–{Math.min(offset + limit, total)} / {total}</span>
    <Button variant="outline" disabled={offset + limit >= total} onClick={() => onPage(offset + limit)}>下一页</Button>
  </nav>
}

function DatasetImage({ target, member }: { target: string; member: DatasetMember }) {
  const [failed, setFailed] = useState(false)
  return <div className="knowledge-dataset-image">
    {failed ? <span className="text-sm text-muted-foreground">预览不可用</span> :
      <img src={datasetMemberUrl(target, member.id)} alt={memberName(member)} loading="lazy" onError={() => setFailed(true)} />}
  </div>
}

function DatasetMembers({ result, preview }: { result: DatasetResult; preview?: boolean }) {
  const { dataset, members } = result
  const download = useMutation({ mutationFn: (member: DatasetMember) => downloadDatasetMember(dataset.id, member) })
  return <>
    {download.isError ? <Failed title="图片下载失败" error={download.error} /> : null}
    <ul className={preview ? 'knowledge-dataset-cards' : 'knowledge-dataset-list'}>
      {members.map(member => {
        const ids = new Set(member.annotations.map(annotation => annotation.category_id))
        const labels = (dataset.splits[member.split] ?? []).filter(label => ids.has(label.id)).map(label => label.name)
        return <li key={member.id} className="knowledge-dataset-member">
          {preview ? <DatasetImage target={dataset.id} member={member} /> : null}
          <div className="knowledge-dataset-member-details">
            <p className="font-medium break-all">{memberName(member)}</p>
            <p className="text-sm text-muted-foreground break-words">{member.split} · {labels.length ? labels.join('、') : '无标注'} · {member.width}×{member.height}</p>
            <Button variant="outline" size="sm" disabled={download.isPending}
              aria-label={`下载图片 ${memberName(member)}`} onClick={() => download.mutate(member)}>
              <Download data-icon="inline-start" />下载图片
            </Button>
          </div>
        </li>
      })}
    </ul>
  </>
}

function DatasetSelection({ dataset, onPin }: { dataset: PublishedDataset; onPin: PinDataset }) {
  const [filters, setFilters] = useState<DatasetFilter>(initialFilters)
  const [applied, setApplied] = useState<DatasetFilter>(initialFilters)
  const [offset, setOffset] = useState(0)
  const selection = useQuery({
    ...readOptions,
    queryKey: ['knowledge', 'datasets', dataset.id, applied, offset],
    queryFn: ({ signal }) => api.datasetQuery(dataset.id, { ...applied, offset, limit: pageSize }, signal),
  })
  const result = selection.isError || selection.isFetching ? undefined : selection.data
  return <>
    <form className="knowledge-dataset-form" onSubmit={event => {
      event.preventDefault()
      if (offset === 0 && filters.category === applied.category && filters.split === applied.split) void selection.refetch()
      else { setOffset(0); setApplied(filters) }
    }}>
      <FieldGroup className="knowledge-dataset-filter">
        <Field>
          <FieldLabel htmlFor="dataset-category">类别</FieldLabel>
          <NativeSelect id="dataset-category" value={filters.category ?? ''} onChange={event => setFilters({ ...filters, category: event.target.value || null })}>
            <NativeSelectOption value="">全部类别</NativeSelectOption>
            {dataset.categories.map(category => <NativeSelectOption key={category} value={category}>{category}</NativeSelectOption>)}
          </NativeSelect>
        </Field>
        <Field>
          <FieldLabel htmlFor="dataset-split">数据划分</FieldLabel>
          <NativeSelect id="dataset-split" value={filters.split ?? ''} onChange={event => setFilters({ ...filters, split: event.target.value || null })}>
            <NativeSelectOption value="">全部划分</NativeSelectOption>
            {Object.keys(dataset.splits).map(split => <NativeSelectOption key={split} value={split}>{split}</NativeSelectOption>)}
          </NativeSelect>
        </Field>
      </FieldGroup>
      <Button type="submit" disabled={selection.isFetching}><Search data-icon="inline-start" />筛选图片</Button>
    </form>
    <div className="knowledge-dataset-workspace">
      <Card className="knowledge-card">
        <CardHeader className="knowledge-card-header">
          <CardTitle>筛选结果</CardTitle>
          {result ? <p role="status" className="text-sm text-muted-foreground">共 {result.total} 张图片</p> : null}
        </CardHeader>
        <CardContent className="grid gap-4 min-w-0">
          {selection.isFetching ? <p role="status">正在读取已发布图片…</p> : null}
          {selection.isError ? <Failed title="图片筛选失败" error={selection.error} retry={() => { void selection.refetch() }} /> : null}
          {result && result.total === 0 ? <Empty><EmptyHeader><EmptyTitle>没有匹配的图片</EmptyTitle></EmptyHeader></Empty> : null}
          {result && result.total > 0 ? <>
            <DatasetMembers key={result.result_sha256} result={result} preview />
            <DatasetPaginator result={result} onPage={setOffset} />
          </> : null}
        </CardContent>
      </Card>
      <Card className="knowledge-card">
        <CardHeader className="knowledge-card-header"><CardTitle>数据集版本</CardTitle><Badge variant="secondary">COCO</Badge></CardHeader>
        <CardContent className="grid gap-4">
          <h3 className="font-semibold break-words">{dataset.title}</h3>
          <DatasetFacts dataset={result?.dataset ?? dataset} />
          <Button className="justify-self-start" disabled={!result?.total} onClick={event => {
            if (result) onPin(event.currentTarget, { target: dataset.id, request: { ...result.scope, expected_sha256: result.result_sha256 } })
          }}><FolderOpen data-icon="inline-start" />固定筛选结果</Button>
        </CardContent>
      </Card>
    </div>
  </>
}

export function DatasetWorkspace({ onPin }: { onPin: PinDataset }) {
  const [params, setParams] = useSearchParams()
  const datasetId = params.get('dataset')
  const list = useQuery({ ...readOptions, queryKey: ['knowledge', 'datasets'], queryFn: ({ signal }) => api.publishedDatasets(signal) })
  const datasets = list.data ?? []
  const dataset = datasetId ? datasets.find(item => item.id === datasetId) : datasets[0]
  const visibleDataset = list.isSuccess && !list.isFetching ? dataset?.id : undefined
  useEffect(() => {
    if (visibleDataset) rememberVisit('/portal/knowledge', new URLSearchParams({ view: 'datasets', dataset: visibleDataset }))
  }, [visibleDataset])
  if (list.isPending) return <p role="status">正在读取已发布数据集…</p>
  if (list.isError) return <Failed title="数据集加载失败" error={list.error} retry={() => { void list.refetch() }} />
  if (datasetId && !dataset) return <Empty><EmptyHeader><EmptyTitle>上次查看的数据集当前不可用</EmptyTitle></EmptyHeader><Button variant="outline" asChild><Link to="/portal/knowledge?view=datasets">查看可用数据集</Link></Button></Empty>
  if (!dataset) return <Empty><EmptyHeader><EmptyTitle>暂无可用的 COCO 发布</EmptyTitle></EmptyHeader></Empty>
  return <>
    <Field className="knowledge-dataset-select">
      <FieldLabel htmlFor="published-dataset">已发布数据集</FieldLabel>
      <NativeSelect id="published-dataset" value={dataset.id} onChange={event => {
        const next = new URLSearchParams(params)
        next.set('dataset', event.target.value)
        setParams(next, { replace: true })
      }}>
        {datasets.map(item => <NativeSelectOption key={item.id} value={item.id}>{item.title} · v{item.version_number}</NativeSelectOption>)}
      </NativeSelect>
    </Field>
    <DatasetSelection key={dataset.id} dataset={dataset} onPin={onPin} />
  </>
}

export function FixedDatasetDelivery({ fixed }: { fixed: FixedDataset }) {
  const [offset, setOffset] = useState(0)
  const selection = useQuery({
    ...readOptions,
    queryKey: ['knowledge', 'datasets', 'fixed', fixed, offset],
    queryFn: ({ signal }) => api.datasetQuery(fixed.target, { ...fixed.request, offset, limit: pageSize }, signal),
  })
  const download = useMutation({ mutationFn: () => downloadDataset(fixed.target, fixed.request) })
  const failure = selection.error ?? download.error
  const retry = () => { download.reset(); void selection.refetch() }
  if (selection.isFetching) return <p role="status">正在核对固定数据集…</p>
  if (selection.isError || denied(download.error)) return <Failed title={denied(failure) ? '固定数据集已不可用' : '无法核对固定数据集'} error={failure} retry={retry} />
  const result = selection.data
  if (!result) return null
  return <>
    <h3 className="font-semibold break-words">{result.dataset.title}</h3>
    <DatasetFacts dataset={result.dataset} />
    <p>当前清单固定 {result.total} 张图片</p>
    <p className="text-sm text-muted-foreground break-words">{result.scope.category ?? '全部类别'} · {result.scope.split ?? '全部划分'}</p>
    <DatasetMembers key={fixed.request.expected_sha256} result={result} />
    <DatasetPaginator result={result} onPage={setOffset} />
    {download.isError ? <Failed title="清单下载失败" error={download.error} /> : null}
    <DialogFooter>
      <Button disabled={download.isPending} onClick={() => download.mutate()}>
        <Download data-icon="inline-start" />{download.isPending ? '正在下载…' : '下载数据集清单'}
      </Button>
    </DialogFooter>
  </>
}
