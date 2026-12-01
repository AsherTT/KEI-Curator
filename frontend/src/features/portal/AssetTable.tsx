import type { CatalogItem } from '@/api/client'
import { DeliverySummary } from '@/features/catalog/DeliverySummary'
import { FileImage, FileSpreadsheet, FileText } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { formatDate, statusNames } from '@/features/catalog/format'
import '@/features/catalog/asset-workspace.css'

export const kindNames = { text: '文本', table: '表格', image: '图片' } as const
const kindIcons = { text: FileText, table: FileSpreadsheet, image: FileImage }

export function AssetTable({ items, onOpen, selectedId, disabled = false }: { items: CatalogItem[]; onOpen: (item: CatalogItem) => void; selectedId?: string; disabled?: boolean }) {
  return <div className="assets-table-wrap">
    <Table aria-label="资料列表" className="assets-table">
      <colgroup><col className="assets-name-col" /><col className="assets-kind-col" /><col className="assets-state-col" /><col className="assets-version-col" /><col className="assets-source-col" /><col className="assets-date-col" /></colgroup>
      <TableHeader><TableRow>
        <TableHead>资产名称</TableHead><TableHead>类型</TableHead><TableHead>最新原件</TableHead>
        <TableHead>已发布交付</TableHead><TableHead>来源与许可</TableHead><TableHead>登记 / 导入时间</TableHead>
      </TableRow></TableHeader>
      <TableBody>{items.map(item => {
        const Icon = kindIcons[item.asset.kind]
        return <TableRow key={item.asset.id} data-state={selectedId === item.asset.id ? 'selected' : undefined} onClick={event => { if (!disabled) { event.currentTarget.querySelector('button')?.focus(); onOpen(item) } }} className="assets-row">
        <TableCell>
          <Button variant="ghost" className="assets-file-button" aria-label={`查看${item.asset.name}`} aria-expanded={selectedId === item.asset.id} disabled={disabled} onClick={event => { event.stopPropagation(); onOpen(item) }}><Icon data-icon="inline-start" /><span className="assets-file-text"><span title={item.asset.name}>{item.asset.name}</span><small title={item.latest_version?.original_filename}>{item.latest_version?.original_filename ?? '尚未导入文件'}</small></span></Button>
        </TableCell>
        <TableCell>{kindNames[item.asset.kind]}</TableCell>
        <TableCell><Badge variant={item.latest_version?.status === 'quarantined' ? 'destructive' : 'outline'}>{item.latest_version ? statusNames[item.latest_version.status] : '待导入'}</Badge></TableCell>
        <TableCell><DeliverySummary item={item} /></TableCell>
        <TableCell><p className="assets-truncate" title={item.source.name}>{item.source.name}</p><p className="assets-secondary assets-truncate" title={item.source.license_name ?? undefined}>{item.source.license_name || '许可待确认'}</p></TableCell>
        <TableCell className="assets-date">{formatDate(item.latest_version?.acquired_at ?? item.asset.created_at)}</TableCell>
      </TableRow>})}</TableBody>
    </Table>
  </div>
}
