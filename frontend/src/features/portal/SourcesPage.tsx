import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { SourceManagerContent } from '@/features/catalog/SourceManager'

export function SourcesPage() {
  return <div className="flex flex-col gap-6 p-4 lg:p-6"><Alert><AlertTitle>来源登记与许可管理已接入</AlertTitle><AlertDescription>订阅周期、上游更新检查及自动获取仍在后续建设范围内。</AlertDescription></Alert><SourceManagerContent /></div>
}
