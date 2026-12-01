import type { CuratorEvidence, TableResult } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

const badges = { document: '文档引用', table: '表格查询', dataset: 'COCO 标注' }

function TablePreview({ result }: { result: TableResult }) {
  return <div className="overflow-x-auto rounded-md border" tabIndex={0} role="region" aria-label="固定表格源行">
    <table className="w-full min-w-max border-collapse text-start text-sm">
      <caption className="sr-only">固定查询页</caption>
      <thead className="bg-muted">
        <tr><th scope="col" className="px-3 py-2 text-start">源行</th>{result.columns.map(column => <th scope="col" key={column.key} className="px-3 py-2 text-start">{column.label}</th>)}</tr>
      </thead>
      <tbody>
        {result.rows.map(row => <tr key={row.source_row} className="border-t">
          <th scope="row" className="px-3 py-2 text-start font-medium">{row.source_row}</th>
          {result.columns.map(column => <td className="max-w-64 px-3 py-2 align-top [overflow-wrap:anywhere]" key={column.key}>{row.cells[column.key]?.value ?? '缺值'}</td>)}
        </tr>)}
      </tbody>
    </table>
  </div>
}

export function EvidenceCard({ evidence }: { evidence: CuratorEvidence }) {
  const asset = evidence.kind === 'document' ? evidence.citation
    : evidence.kind === 'table' ? evidence.result.table : evidence.result.dataset
  const quality = evidence.kind === 'dataset' ? evidence.result.dataset.quality.scope
    : evidence.kind === 'table' ? evidence.result.table.original_quality.scope
      : evidence.citation.original_quality.scope
  const published = asset.published_at.slice(0, 10)

  return <Card className="min-w-0 gap-4 [overflow-wrap:anywhere]">
    <CardHeader className="gap-1">
      <Badge variant="secondary" className="w-fit">{badges[evidence.kind]}</Badge>
      <CardTitle className="leading-snug">{asset.title}</CardTitle>
      <CardDescription>固定版本 v{asset.version_number} · 发布于 {published}</CardDescription>
    </CardHeader>
    <CardContent className="flex min-w-0 flex-col gap-3 text-sm">
      <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1">
        <dt className="text-muted-foreground">来源</dt><dd>{asset.source_name}</dd>
        <dt className="text-muted-foreground">许可</dt><dd>{asset.license_name}{asset.usage_notes && ` · ${asset.usage_notes}`}</dd>
        <dt className="text-muted-foreground">质量范围</dt><dd>{quality}</dd>
      </dl>
      {evidence.kind === 'document' && <blockquote className="border-s-2 ps-3">
        <p>{evidence.citation.excerpt}</p>
        <footer className="mt-1 text-xs text-muted-foreground">
          {evidence.citation.location.page && `第 ${evidence.citation.location.page} 页 · `}
          {evidence.citation.location.text_ref && `${evidence.citation.location.text_ref} · `}
          字符 {evidence.citation.location.char_start}–{evidence.citation.location.char_end}
        </footer>
      </blockquote>}
      {evidence.kind === 'table' && <>
        <p className="text-muted-foreground">
          {evidence.result.scope.sheet && `工作表 ${evidence.result.scope.sheet} · `}
          {evidence.result.context.declared?.period && `声明期间 ${evidence.result.context.declared.period} · `}
          本页 {evidence.result.rows.length} 行 / 匹配 {evidence.result.total} 行
        </p>
        <TablePreview result={evidence.result} />
        {!!evidence.missing_rows?.length && <p>必需字段缺值行 {evidence.missing_rows.join('、')}</p>}
      </>}
      {evidence.kind === 'dataset' && <>
        <p className="text-muted-foreground">
          {evidence.result.scope.category || '全部类别'} · {evidence.result.scope.split || '全部划分'} · {evidence.result.total} 个匹配成员
        </p>
        <ul className="flex max-w-full list-disc flex-col gap-1 ps-4">
          {evidence.result.members.map(member => <li key={member.id}>{member.path} · {member.source.pointer}</li>)}
        </ul>
      </>}
      <details className="text-xs text-muted-foreground">
        <summary className="w-fit cursor-pointer">版本标识与摘要</summary>
        <p className="mt-1">{asset.version_id}</p>
        <p>SHA-256 {evidence.kind === 'document' ? evidence.citation.input_sha256 : evidence.result.result_sha256}</p>
      </details>
    </CardContent>
  </Card>
}
