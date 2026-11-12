import type { CatalogItem } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { formatDate, statusNames } from '@/features/catalog/format'

export const kindNames = { text: '文本', table: '表格', image: '图片' } as const

export function AssetTable({ items, onOpen }: { items: CatalogItem[]; onOpen: (item: CatalogItem) => void }) {
  return <div className="overflow-hidden rounded-lg border">
    <Table aria-label="资料列表">
      <TableHeader><TableRow>
        <TableHead>资产名称</TableHead><TableHead>类型</TableHead><TableHead>最新状态</TableHead>
        <TableHead>可获取版本</TableHead><TableHead>来源与许可</TableHead><TableHead>登记 / 导入时间</TableHead>
      </TableRow></TableHeader>
      <TableBody>{items.map(item => <TableRow key={item.asset.id}>
        <TableCell className="max-w-72 whitespace-normal">
          <Button variant="link" className="h-auto max-w-full justify-start p-0 text-left whitespace-normal" aria-label={`查看${item.asset.name}`} onClick={() => onOpen(item)}>{item.asset.name}</Button>
          <p className="mt-1 text-xs break-all text-muted-foreground">{item.latest_version?.original_filename ?? '尚未导入文件'}</p>
        </TableCell>
        <TableCell>{kindNames[item.asset.kind]}</TableCell>
        <TableCell><Badge variant={item.latest_version?.status === 'quarantined' ? 'destructive' : 'outline'}>{item.latest_version ? statusNames[item.latest_version.status] : '待导入'}</Badge></TableCell>
        <TableCell>{item.deliverable_version ? `v${item.deliverable_version.number}` : '暂无'}</TableCell>
        <TableCell className="max-w-56 whitespace-normal"><p>{item.source.name}</p><p className="mt-1 text-xs text-muted-foreground">{item.source.license_name || '许可待确认'}</p></TableCell>
        <TableCell>{formatDate(item.latest_version?.acquired_at ?? item.asset.created_at)}</TableCell>
      </TableRow>)}</TableBody>
    </Table>
  </div>
}
