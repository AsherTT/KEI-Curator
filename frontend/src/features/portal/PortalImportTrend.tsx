import { useEffect, useId, useRef, useState } from 'react'
import type { CatalogItem } from '@/api/client'

function smoothPath(points: number[][]) {
  return points.map((point, index) => {
    if (!index) return `M ${point[0]} ${point[1]}`
    const previous = points[index - 1]
    const before = points[index - 2] ?? previous
    const after = points[index + 1] ?? point
    // Keep both control points inside this segment's data range. A Bézier
    // stays in their convex hull, so a zero-count run cannot dip below zero.
    const minimum = Math.min(previous[1], point[1])
    const maximum = Math.max(previous[1], point[1])
    const clamp = (value: number) => Math.min(maximum, Math.max(minimum, value))
    return `C ${previous[0] + (point[0] - previous[0]) / 3} ${clamp(previous[1] + (point[1] - before[1]) / 6)} ${point[0] - (point[0] - previous[0]) / 3} ${clamp(point[1] - (after[1] - previous[1]) / 6)} ${point[0]} ${point[1]}`
  }).join(' ')
}

export function PortalImportTrend({ items }: { items: CatalogItem[] }) {
  const container = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState({ width: 800, height: 162 })
  const gradientId = useId()
  useEffect(() => {
    if (!container.current) return
    const observer = new ResizeObserver(([entry]) => setSize({ width: entry.contentRect.width, height: entry.contentRect.height }))
    observer.observe(container.current)
    return () => observer.disconnect()
  }, [])
  const today = new Date()
  const dates = Array.from({ length: 7 }, (_, index) => new Date(today.getFullYear(), today.getMonth(), today.getDate() - 6 + index))
  const key = (date: Date) => `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`
  const counts = dates.map(date => items.filter(item => item.latest_version && key(new Date(item.latest_version.acquired_at)) === key(date)).length)
  const available = dates.map(date => items.filter(item => item.latest_version && item.deliverable_version && key(new Date(item.latest_version.acquired_at)) === key(date)).length)
  const maximum = Math.max(4, Math.ceil(Math.max(...counts) / 4) * 4)
  const left = 30, right = Math.max(left + 1, size.width - 12), top = 16, bottom = Math.max(top + 1, size.height - 30)
  const coordinates = (values: number[]) => values.map((value, index) => [left + index * (right - left) / 6, bottom - value / maximum * (bottom - top)])
  const points = coordinates(counts)
  const line = smoothPath(points)
  return <div ref={container} className="portal-chart" role="img" aria-label={`最近七日，当前读取的${items.length}份资料按导入日期统计：${dates.map((date, index) => `${date.getMonth() + 1}月${date.getDate()}日${counts[index]}份`).join('，')}`}>
    <svg width="100%" height="100%" viewBox={`0 0 ${size.width} ${size.height}`} aria-hidden="true">
      <defs><linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="var(--portal-accent-strong)" stopOpacity="0.08" /><stop offset="1" stopColor="var(--portal-accent-strong)" stopOpacity="0" /></linearGradient></defs>
      {Array.from({ length: 5 }, (_, index) => { const y = bottom - index / 4 * (bottom - top); return <g key={index}><line x1={left} x2={right} y1={y} y2={y} stroke="#e8ecf0" /><text x={left - 8} y={y + 4} textAnchor="end">{maximum * index / 4}</text></g> })}
      <path d={`${line} L ${right} ${bottom} L ${left} ${bottom} Z`} fill={`url(#${gradientId})`} />
      <path d={smoothPath(coordinates(available))} fill="none" stroke="var(--portal-chart-secondary)" strokeWidth="1.6" strokeDasharray="6 4" />
      <path d={line} fill="none" stroke="var(--portal-accent-strong)" strokeWidth="2.5" />
      {points.map(([x, y], index) => <g key={index}><circle cx={x} cy={y} r="2.5" fill="var(--portal-accent-strong)" stroke="#fff" strokeWidth="2" /><text x={x} y={size.height - 6} textAnchor={index === points.length - 1 ? "end" : "middle"}>{dates[index].getMonth() + 1}/{dates[index].getDate()}</text></g>)}
    </svg>
  </div>
}
