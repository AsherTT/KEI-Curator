import { useRef } from 'react'
import type { QueryClient } from '@tanstack/react-query'
import { errorMessage } from '@/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'

export const attemptNames = { queued: '排队中', running: '加工中', succeeded: '加工完成', failed: '加工失败', interrupted: '已中断' }

export function JsonBlock({ value, label }: { value: unknown; label?: string }) {
  return <pre aria-label={label} className="max-h-80 min-w-0 overflow-auto rounded-md border bg-muted/30 p-3 text-xs whitespace-pre-wrap break-all">{JSON.stringify(value, null, 2)}</pre>
}

export function PositionSummary({ value, label }: { value: Record<string, unknown>; label?: string }) {
  const nested = value.location && typeof value.location === 'object' && !Array.isArray(value.location) ? value.location as Record<string, unknown> : null
  const fields = [
    ['sheet', '工作表'], ['cell', '单元格'], ['cells', '单元格'], ['range', '范围'],
    ['page', '页'], ['pages', '页'], ['page_no', '页'], ['block', '块'], ['blocks', '块'], ['self_ref', '块引用'],
    ['split', '数据分组'], ['image', '图片'], ['image_path', '图片'], ['image_id', '图片编号'], ['annotation_id', '标注编号'],
    ['file', '文件'], ['path', '文件'], ['pointer', '指针'], ['json_pointer', '指针'],
  ]
  const positions = fields.flatMap(([key, title]) => {
    const entry = nested?.[key] ?? value[key]
    const items = Array.isArray(entry) ? entry : [entry]
    if (!items.length || items.some(item => typeof item !== 'string' && typeof item !== 'number')) return []
    const text = items.map(String).join('、')
    return text ? [`${title}：${text}`] : []
  })
  return <div className="space-y-2">{positions.length > 0 && <p className="text-sm break-words text-muted-foreground">{positions.join(' · ')}</p>}<details><summary className="cursor-pointer text-sm text-muted-foreground">查看完整定位</summary><div className="mt-2"><JsonBlock value={value} label={label} /></div></details></div>
}

export function ReadError({ error, retry }: { error: unknown; retry?: () => void }) {
  return <Alert variant="destructive"><AlertTitle>读取或操作未完成</AlertTitle><AlertDescription><p>{errorMessage(error)}</p>{retry && <Button variant="outline" size="sm" onClick={retry}>重试读取</Button>}</AlertDescription></Alert>
}

// 同一页面内、相同请求体的失败重试保留同一个键；修改请求才生成新键。
export function useRequestKey() {
  const attempt = useRef<{ body: string; key: string } | null>(null)
  return (body: unknown) => {
    const serialized = JSON.stringify(body)
    if (attempt.current?.body !== serialized) attempt.current = { body: serialized, key: crypto.randomUUID() }
    return attempt.current.key
  }
}

export async function refreshProcessing(client: QueryClient) {
  await Promise.all(['processing-runs', 'processing-run', 'release-state', 'pending-reviews', 'derived-releases', 'catalog', 'versions', 'sources'].map(key => client.invalidateQueries({ queryKey: [key] })))
  client.removeQueries({ queryKey: ['review-content'] })
}

export function objectJson(text: string): Record<string, unknown> {
  const value: unknown = JSON.parse(text)
  if (!value || typeof value !== 'object' || Array.isArray(value) || Object.keys(value).length === 0) throw new Error('需要填写非空 JSON 对象。')
  return value as Record<string, unknown>
}
