import { IconInfoCircle } from "@tabler/icons-react"
import data from "./data.json"
const counts = { all: data.length, available: data.filter(item => item.status === "已发布").length, review: data.filter(item => item.status === "待核对").length, isolated: data.filter(item => item.status === "已隔离").length }

import { Badge } from "@/components/ui/badge"
import {
  Card,
  CardAction,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

export function SectionCards() {
  return (
    <div className="grid grid-cols-1 gap-4 px-4 *:data-[slot=card]:bg-gradient-to-t *:data-[slot=card]:from-primary/5 *:data-[slot=card]:to-card *:data-[slot=card]:shadow-xs lg:px-6 @xl/main:grid-cols-2 @5xl/main:grid-cols-4 dark:*:data-[slot=card]:bg-card">
      <Card className="@container/card">
        <CardHeader>
          <CardDescription>资产总数</CardDescription>
          <CardTitle className="text-2xl font-semibold tabular-nums @[250px]/card:text-3xl">
            {counts.all}
          </CardTitle>
          <CardAction>
            <Badge variant="outline">
              <IconInfoCircle />
              示例
            </Badge>
          </CardAction>
        </CardHeader>
        <CardFooter className="flex-col items-start gap-1.5 text-sm">
          <div className="line-clamp-1 flex gap-2 font-medium">
            文本、表格与图片 <IconInfoCircle className="size-4" />
          </div>
          <div className="text-muted-foreground">
            统计仅来自合成样例，未连接真实业务数据
          </div>
        </CardFooter>
      </Card>
      <Card className="@container/card">
        <CardHeader>
          <CardDescription>可用版本</CardDescription>
          <CardTitle className="text-2xl font-semibold tabular-nums @[250px]/card:text-3xl">
            {counts.available}
          </CardTitle>
          <CardAction>
            <Badge variant="outline">
              <IconInfoCircle />
              示例
            </Badge>
          </CardAction>
        </CardHeader>
        <CardFooter className="flex-col items-start gap-1.5 text-sm">
          <div className="line-clamp-1 flex gap-2 font-medium">
            已发布的示例资产 <IconInfoCircle className="size-4" />
          </div>
          <div className="text-muted-foreground">
            实际交付需质量与许可依据
          </div>
        </CardFooter>
      </Card>
      <Card className="@container/card">
        <CardHeader>
          <CardDescription>待人工核对</CardDescription>
          <CardTitle className="text-2xl font-semibold tabular-nums @[250px]/card:text-3xl">
            {counts.review}
          </CardTitle>
          <CardAction>
            <Badge variant="outline">
              <IconInfoCircle />
              示例
            </Badge>
          </CardAction>
        </CardHeader>
        <CardFooter className="flex-col items-start gap-1.5 text-sm">
          <div className="line-clamp-1 flex gap-2 font-medium">
            保留来源与版本 <IconInfoCircle className="size-4" />
          </div>
          <div className="text-muted-foreground">示例中的待核对记录</div>
        </CardFooter>
      </Card>
      <Card className="@container/card">
        <CardHeader>
          <CardDescription>已隔离</CardDescription>
          <CardTitle className="text-2xl font-semibold tabular-nums @[250px]/card:text-3xl">
            {counts.isolated}
          </CardTitle>
          <CardAction>
            <Badge variant="outline">
              <IconInfoCircle />
              示例
            </Badge>
          </CardAction>
        </CardHeader>
        <CardFooter className="flex-col items-start gap-1.5 text-sm">
          <div className="line-clamp-1 flex gap-2 font-medium">
            定位问题后再处理 <IconInfoCircle className="size-4" />
          </div>
          <div className="text-muted-foreground">坏批次不覆盖旧可用版本</div>
        </CardFooter>
      </Card>
    </div>
  )
}
