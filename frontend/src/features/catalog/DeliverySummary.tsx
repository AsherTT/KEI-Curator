import { Link } from 'react-router'
import type { CatalogItem } from '@/api/client'

export function DeliverySummary({ item }: { item: CatalogItem }) {
  if (!item.source.approved_for_use || !item.source.license_name?.trim()) return <>来源许可受限</>
  const original = item.deliverable_version
  const derived = item.derived_delivery
  if (!original && !derived) return <>暂无已发布交付</>
  return <span className="inline-flex flex-col items-start gap-1">
    {original && <span>原件 v{original.number}</span>}
    {derived && <Link className="underline" onClick={event => event.stopPropagation()} to={derived.citation_id
      ? `/portal/knowledge?citation=${derived.citation_id}`
      : `/portal/quality?asset=${item.asset.id}&version=${derived.version_id}&release=${derived.release_id}`}>
      {derived.citation_id ? '查看已发布引用' : '查看派生发布'} · v{derived.version_number}
    </Link>}
  </span>
}
