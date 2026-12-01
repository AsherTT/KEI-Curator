import { useMutation, useQuery } from '@tanstack/react-query'
import { Download } from 'lucide-react'
import { api, type ReleaseRead, type VersionRead } from '@/api/client'
import { Button } from '@/components/ui/button'
import { WorkbenchError, shanghaiDate, VersionLink } from './shared'

export function Delivery({ assetId, allowed }: { assetId: string; allowed: boolean }) {
  const catalog = useQuery({
    queryKey: ['catalog', { asset_id: assetId, limit: 1 }],
    queryFn: ({ signal }) => api.catalog({ asset_id: assetId, limit: 1 }, signal),
  })
  const releases = useQuery({
    queryKey: ['derived-releases', assetId],
    queryFn: ({ signal }) => api.derivedReleases(assetId, signal),
  })
  const original = catalog.data?.items[0]?.deliverable_version
  const derived = releases.data?.find(item => item.download_allowed)
  const download = useMutation({
    mutationFn: (item: VersionRead | ReleaseRead) => 'zip_sha256' in item ? api.downloadDerived(item) : api.download(item),
  })
  return <section className="subscription-section" aria-label="最近可交付版本">
    <h3>最近可交付版本</h3>
    {!allowed ? <p className="text-sm text-muted-foreground">来源许可当前不允许获取已发布版本。</p> : <dl className="subscription-facts">
      <div><dt>原件</dt><dd>{catalog.isPending ? '正在读取…' : catalog.isError ? '读取失败' : original ? `v${original.number} · ${original.original_filename}` : '暂无已发布原件'}</dd></div>
      <div><dt>派生包</dt><dd>{releases.isPending ? '正在读取…' : releases.isError ? '读取失败' : derived ? `${shanghaiDate(derived.published_at)} 发布` : '暂无可获取派生包'}</dd></div>
    </dl>}
    {(catalog.isError || releases.isError) && <WorkbenchError error={catalog.error ?? releases.error} retry={() => { void catalog.refetch(); void releases.refetch() }} />}
    {download.isError && <WorkbenchError error={download.error} title="获取文件未完成" />}
    {download.isSuccess && <p role="status" className="text-sm">文件已核验并交给浏览器保存。</p>}
    <div className="flex flex-wrap gap-2">
      {allowed && original?.download_allowed && <Button size="sm" variant="outline" disabled={download.isPending} onClick={() => download.mutate(original)}><Download data-icon="inline-start" />获取原件 v{original.number}</Button>}
      {allowed && derived && <Button size="sm" variant="outline" disabled={download.isPending} onClick={() => download.mutate(derived)}>获取派生包</Button>}
      <VersionLink assetId={assetId} versionId={original?.id} label={original ? '查看可交付原件' : '查看资产与版本'} />
    </div>
  </section>
}
