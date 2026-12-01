import { useSearchParams } from 'react-router'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { SourceManagerContent } from '@/features/catalog/SourceManager'
import { SubscriptionsWorkspace } from '@/features/subscriptions/SubscriptionWorkspace'

export function SourcesPage() {
  const [params, setParams] = useSearchParams()
  const view = params.get('view') === 'registry' ? 'registry' : 'subscriptions'
  return <Tabs value={view} className="subscription-workspace" onValueChange={value => {
    const next = new URLSearchParams(params)
    if (value === 'registry') next.set('view', 'registry')
    else next.delete('view')
    setParams(next)
  }}>
    <TabsList aria-label="订阅与来源登记">
      <TabsTrigger value="subscriptions">订阅</TabsTrigger>
      <TabsTrigger value="registry">来源登记与许可</TabsTrigger>
    </TabsList>
    <TabsContent value="subscriptions" className="flex min-w-0 flex-col gap-4"><SubscriptionsWorkspace /></TabsContent>
    <TabsContent value="registry"><SourceManagerContent /></TabsContent>
  </Tabs>
}
