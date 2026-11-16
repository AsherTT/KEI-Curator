import { useQuery } from '@tanstack/react-query';
import { api, errorMessage } from '@/api/client';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Button } from '@/components/ui/button';
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { formatDate } from './format';

export function PublicationHistory({ versionId, number }: { versionId: string; number: number }) {
  const history = useQuery({
    queryKey: ['publication-history', versionId],
    queryFn: () => api.publicationHistory(versionId),
  });

  return (
    <section className="mt-6 flex min-w-0 flex-col gap-3" aria-label={`原件 v${number} 的发布与撤回记录`}>
      <h3 className="text-base font-semibold">原件 v{number} 的发布与撤回记录</h3>
      <p className="text-sm text-muted-foreground">记录保留当时的许可与撤回依据；当前是否允许获取，以最新许可及版本状态为准。</p>
      {history.isPending ? <p role="status" className="text-sm">正在读取发布记录…</p> : null}
      {history.isError ? <Alert variant="destructive"><AlertDescription><p>{errorMessage(history.error)}</p><Button variant="outline" type="button" disabled={history.isFetching} onClick={() => void history.refetch()}>重试读取发布记录</Button></AlertDescription></Alert> : null}
      {history.data?.length === 0 ? <p className="text-sm text-muted-foreground">这个原件版本尚无发布或撤回记录。</p> : null}
      {history.data?.length ? <Table>
        <TableCaption>原件 v{number} 的历史操作，按发生顺序排列</TableCaption>
        <TableHeader><TableRow><TableHead scope="col">操作与时间</TableHead><TableHead scope="col">当时许可与依据</TableHead></TableRow></TableHeader>
        <TableBody>{history.data.map(event => <TableRow key={event.id}>
          <TableCell className="align-top whitespace-normal"><p>{event.action === 'published' ? '发布' : '撤回'}</p><p className="mt-1 text-xs text-muted-foreground">{formatDate(event.created_at)}</p></TableCell>
          <TableCell className="max-w-lg align-top break-words whitespace-normal"><p>{event.license_name || '当时未记录许可名称'}</p>{event.action === 'withdrawn' ? <p className="mt-1 whitespace-pre-wrap">撤回原因：{event.reason || '历史记录未保存原因'}</p> : null}</TableCell>
        </TableRow>)}</TableBody>
      </Table> : null}
    </section>
  );
}
