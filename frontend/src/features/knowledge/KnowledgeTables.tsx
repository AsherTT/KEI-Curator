import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Download, Search } from 'lucide-react'
import { Link, useSearchParams } from 'react-router'
import { api, ApiError, downloadTable, errorMessage } from '@/api/client'
import type { PublishedTable, TableCell, TableFilter, TableQuery, TableResult } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { DialogFooter } from '@/components/ui/dialog'
import { Empty, EmptyHeader, EmptyTitle } from '@/components/ui/empty'
import { Field, FieldGroup, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { NativeSelect, NativeSelectOption } from '@/components/ui/native-select'
import { Table, TableBody, TableCell as Cell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { rememberVisit } from '@/features/portal/workbench-state'

export type FixedTable = { target: string; query: TableQuery }

const read = { retry: false, staleTime: 0, gcTime: 0, refetchOnWindowFocus: 'always' } as const
const firstPage = { offset: 0, limit: 25 }
const noAccess = (error: unknown) => error instanceof ApiError && (error.status === 404 || error.status === 409)
const initialFilters = (): TableFilter[] => Array.from({ length: 2 }, () => ({ column: '', operator: 'equals', value: '' }))

function Failure({ error, retry, fixed = false }: { error: unknown; retry: () => void; fixed?: boolean }) {
  return <Alert variant="destructive">
    <AlertTitle>{fixed && noAccess(error) ? '固定表格已不可用' : '表格操作未完成'}</AlertTitle>
    <AlertDescription><p>{errorMessage(error)}</p><Button variant="outline" onClick={retry}>重试</Button></AlertDescription>
  </Alert>
}

function TableFacts({ result }: { result: TableResult }) {
  const { table, context, scope } = result
  return <dl className="knowledge-facts">
    <dt>固定版本</dt><dd>v{table.version_number}</dd>
    {scope.sheet ? <><dt>工作表</dt><dd>{scope.sheet}</dd></> : null}
    {(['unit', 'period'] as const).map(key => {
      const declaration = context.declared?.[key]
      const hints = context.candidates?.[key] ?? []
      if (!declaration && !hints.length) return null
      return <div key={key} className="contents">
        <dt>{key === 'unit' ? '单位' : '期间'}</dt>
        <dd>{declaration}{hints.map(hint => <p key={hint.cell} className="text-muted-foreground">线索 {hint.value ?? '缺失'}（{hint.value_cell}）</p>)}</dd>
      </div>
    })}
    <dt>来源</dt><dd>{table.source_name}</dd>
    <dt>许可</dt><dd>{table.license_name}{table.usage_notes ? <p>{table.usage_notes}</p> : null}</dd>
    <dt>质量</dt><dd>{table.derived_review_id ? '派生内容经人工核对发布' : table.original_quality.scope}</dd>
  </dl>
}

function cellText(cell: TableCell | undefined) {
  if (cell?.kind === 'missing_cache') return '无公式缓存'
  if (cell?.value == null) return '缺失'
  return cell.value === '' ? '空字符串' : cell.value
}

function TableContents({ result }: { result: TableResult }) {
  if (!result.rows.length) return <Empty><EmptyHeader><EmptyTitle>没有匹配的行</EmptyTitle></EmptyHeader></Empty>
  return <div className="knowledge-table-scroll" tabIndex={0} role="region" aria-label="表格查询结果">
    <Table>
      <TableHeader><TableRow>
        <TableHead scope="col">源行</TableHead>
        {result.columns.map(col => <TableHead scope="col" key={col.key} title={`${col.key} 列`}>
          {col.label} <span className="text-xs text-muted-foreground">{col.key}</span>
        </TableHead>)}
      </TableRow></TableHeader>
      <TableBody>{result.rows.map(row => <TableRow key={row.source_row}>
        <Cell>{row.source_row}</Cell>
        {result.columns.map(col => {
          const cell = row.cells[col.key]
          const note = [cell?.address, cell?.from_cache ? '已有公式缓存' : null].filter(Boolean).join(' · ')
          return <Cell key={col.key}><span title={note || undefined} className={cell?.value == null ? 'text-muted-foreground' : undefined}>{cellText(cell)}</span></Cell>
        })}
      </TableRow>)}</TableBody>
    </Table>
  </div>
}

type PinTable = (trigger: HTMLButtonElement, selection: FixedTable) => void

function QueryWorkspace({ table, onPin }: { table: PublishedTable; onPin: PinTable }) {
  const [scope, setScope] = useState<TableQuery>(firstPage)
  const [draft, setDraft] = useState(initialFilters)
  const [header, setHeader] = useState<string | null>(null)
  const query = useQuery({ ...read, queryKey: ['knowledge', 'tables', 'query', table.id, scope],
    queryFn: ({ signal }) => api.tableQuery(table.id, scope, signal) })
  const result = query.isFetching || query.isError ? undefined : query.data
  const metadata = noAccess(query.error) ? undefined : query.data
  const editFilter = (index: number, filter: Partial<TableFilter>) =>
    setDraft(previous => previous.map((item, key) => key === index ? { ...item, ...filter } : item))
  const chooseSheet = (sheet: string) => {
    setHeader(null)
    setDraft(initialFilters())
    setScope({ ...firstPage, sheet })
  }
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const filters = draft.filter(item => item.column).map(item => ({ ...item, value: item.operator === 'missing' ? null : item.value ?? '' }))
    const next = { ...firstPage, sheet: scope.sheet ?? result?.scope.sheet, header_row: header === null ? scope.header_row : header === '' ? null : Number(header), filters }
    if (JSON.stringify(next) === JSON.stringify(scope)) void query.refetch()
    else setScope(next)
  }
  const move = (offset: number) => {
    if (result) setScope({ ...result.scope, offset })
  }
  return <>
    {query.isError ? <Failure error={query.error} retry={() => { void query.refetch() }} /> : null}
    <form className="knowledge-table-form" onSubmit={submit}>
      <FieldGroup>
        {table.format === 'xlsx' ? <div className="knowledge-table-format">
          <Field>
            <FieldLabel htmlFor="knowledge-worksheet">工作表</FieldLabel>
            <NativeSelect id="knowledge-worksheet" value={scope.sheet ?? metadata?.scope.sheet ?? ''}
              disabled={!metadata?.sheets.length} onChange={event => chooseSheet(event.target.value)}>
              {metadata?.sheets.map(sheet => <NativeSelectOption key={sheet} value={sheet}>{sheet}</NativeSelectOption>)}
            </NativeSelect>
          </Field>
          <Field>
            <FieldLabel htmlFor="knowledge-table-header">表头行</FieldLabel>
            <Input id="knowledge-table-header" type="number" min={1} max={1048576} value={header ?? metadata?.scope.header_row ?? ''}
              onChange={event => { setHeader(event.target.value); setDraft(initialFilters()) }} />
          </Field>
        </div> : null}
        {draft.map((filter, index) => <div key={index} className="knowledge-table-filter">
          <Field>
            <FieldLabel htmlFor={`knowledge-column-${index}`}>筛选列 {index + 1}</FieldLabel>
            <NativeSelect id={`knowledge-column-${index}`} value={filter.column} onChange={event => editFilter(index, { column: event.target.value })}>
              <NativeSelectOption value="">全部</NativeSelectOption>
              {metadata?.columns.map(col => <NativeSelectOption key={col.key} value={col.key}>{col.label}（{col.key} 列）</NativeSelectOption>)}
            </NativeSelect>
          </Field>
          <Field>
            <FieldLabel htmlFor={`knowledge-operator-${index}`}>条件 {index + 1}</FieldLabel>
            <NativeSelect id={`knowledge-operator-${index}`} value={filter.operator} disabled={!filter.column}
              onChange={event => editFilter(index, { operator: event.target.value === 'missing' ? 'missing' : 'equals' })}>
              <NativeSelectOption value="equals">等于</NativeSelectOption>
              <NativeSelectOption value="missing">缺失</NativeSelectOption>
            </NativeSelect>
          </Field>
          <Field>
            <FieldLabel htmlFor={`knowledge-value-${index}`}>值 {index + 1}</FieldLabel>
            <Input id={`knowledge-value-${index}`} autoComplete="off" maxLength={1000} value={filter.value ?? ''}
              disabled={!filter.column || filter.operator === 'missing'} onChange={event => editFilter(index, { value: event.target.value })} />
          </Field>
        </div>)}
      </FieldGroup>
      <Button type="submit" disabled={query.isFetching}><Search data-icon="inline-start" />查询表格</Button>
    </form>
    {query.isFetching ? <p role="status" className="text-sm text-muted-foreground">正在查询表格…</p> : null}
    {result ? <div className="knowledge-table-grid">
      <Card className="min-w-0" aria-label="查询结果">
        <CardHeader className="knowledge-card-header"><CardTitle>查询结果</CardTitle><span role="status" className="text-sm text-muted-foreground">共 {result.total} 行</span></CardHeader>
        <CardContent className="min-w-0"><TableContents result={result} /></CardContent>
        <CardFooter className="knowledge-footer">
          <Button variant="outline" disabled={!result.scope.offset} onClick={() => move(Math.max(0, result.scope.offset - result.scope.limit))}>上一页</Button>
          <Button variant="outline" disabled={result.scope.offset + result.scope.limit >= result.total} onClick={() => move(result.scope.offset + result.scope.limit)}>下一页</Button>
        </CardFooter>
      </Card>
      <Card className="min-w-0">
        <CardHeader className="knowledge-card-header"><CardTitle className="break-all">{result.table.title}</CardTitle><Badge variant="secondary">已发布</Badge></CardHeader>
        <CardContent><TableFacts result={result} /></CardContent>
        <CardFooter className="knowledge-footer">
          <Button asChild variant="outline"><Link to={`/portal/assets?asset=${table.asset_id}&version=${table.version_id}`}>查看来源版本</Link></Button>
          <Button disabled={!result.rows.length} onClick={event => onPin(event.currentTarget, { target: table.id,
            query: { ...result.scope, expected_sha256: result.result_sha256 } })}>固定此页</Button>
        </CardFooter>
      </Card>
    </div> : null}
  </>
}

export function TableWorkspace({ onPin }: { onPin: PinTable }) {
  const catalog = useQuery({ ...read, queryKey: ['knowledge', 'tables', 'catalog'], queryFn: ({ signal }) => api.publishedTables(signal) })
  const [params, setParams] = useSearchParams()
  const selected = params.get('table')
  const tables = catalog.data ?? []
  const table = selected ? tables.find(item => item.id === selected) : tables[0]
  const visibleTable = catalog.isSuccess && !catalog.isFetching ? table?.id : undefined
  useEffect(() => {
    if (visibleTable) rememberVisit('/portal/knowledge', new URLSearchParams({ view: 'tables', table: visibleTable }))
  }, [visibleTable])
  if (catalog.isError) return <Failure error={catalog.error} retry={() => { void catalog.refetch() }} />
  if (catalog.isFetching && !catalog.data) return <p role="status" className="text-sm text-muted-foreground">正在读取已发布表格…</p>
  if (selected && !table) return <Empty><EmptyHeader><EmptyTitle>上次查看的表格当前不可用</EmptyTitle></EmptyHeader><Button variant="outline" asChild><Link to="/portal/knowledge?view=tables">查看可用表格</Link></Button></Empty>
  if (!table) return <Empty><EmptyHeader><EmptyTitle>没有可查询的已发布表格</EmptyTitle></EmptyHeader></Empty>
  return <div className="knowledge-table-workspace" hidden={catalog.isFetching}>
    <Field>
      <FieldLabel htmlFor="knowledge-published-table">已发布表格</FieldLabel>
      <NativeSelect id="knowledge-published-table" value={table.id} onChange={event => {
        const next = new URLSearchParams(params)
        next.set('table', event.target.value)
        setParams(next, { replace: true })
      }}>
        {tables.map(item => <NativeSelectOption key={item.id} value={item.id}>{item.title} · v{item.version_number}</NativeSelectOption>)}
      </NativeSelect>
    </Field>
    <QueryWorkspace key={table.id} table={table} onPin={onPin} />
  </div>
}

export function FixedTableDelivery({ fixed }: { fixed: FixedTable }) {
  const queryClient = useQueryClient()
  const current = useQuery({ ...read, queryKey: ['knowledge', 'fixed-table', fixed], queryFn: ({ signal }) => api.tableQuery(fixed.target, fixed.query, signal) })
  const download = useMutation({
    mutationFn: (format: 'csv' | 'json') => downloadTable(fixed.target, fixed.query, format),
  })
  const denied = noAccess(current.error) || noAccess(download.error)
  useEffect(() => {
    if (denied) void queryClient.invalidateQueries({ queryKey: ['knowledge', 'tables'] })
  }, [denied, queryClient])
  const retry = () => { download.reset(); void current.refetch() }
  if (current.isFetching) return <p role="status" className="text-sm text-muted-foreground">正在重新核对固定查询…</p>
  if (current.isError || noAccess(download.error)) return <Failure fixed error={current.error ?? download.error} retry={retry} />
  if (!current.data) return null
  return <>
    <h3 className="font-semibold break-all">{current.data.table.title}</h3>
    <p className="text-sm text-muted-foreground">当前清单固定 {current.data.rows.length} 行</p>
    <TableFacts result={current.data} />
    <TableContents result={current.data} />
    {download.isError ? <Failure error={download.error} retry={retry} /> : null}
    <DialogFooter>
      <Button variant="outline" disabled={download.isPending} onClick={() => download.mutate('csv')}><Download data-icon="inline-start" />下载 CSV</Button>
      <Button disabled={download.isPending} onClick={() => download.mutate('json')}>下载查询清单</Button>
    </DialogFooter>
  </>
}
