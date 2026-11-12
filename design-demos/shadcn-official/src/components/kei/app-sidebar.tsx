import * as React from "react"
import {
  IconCamera,
  IconChartBar,
  IconDashboard,
  IconDatabase,
  IconFileAi,
  IconFileDescription,
  IconFileWord,
  IconFolder,
  IconHelp,
  IconInnerShadowTop,
  IconListDetails,
  IconReport,
  IconSearch,
  IconSettings,
  IconUsers,
} from "@tabler/icons-react"

import { NavDocuments } from "./nav-documents"
import { NavMain } from "./nav-main"
import { NavSecondary } from "@/components/nav-secondary"
import { NavUser } from "@/components/nav-user"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar"

const data = {
  user: {
    name: "个人空间",
    email: "界面演示",
    avatar: "/avatars/shadcn.jpg",
  },
  navMain: [
    {
      title: "工作台",
      url: "#",
      icon: IconDashboard,
    },
    {
      title: "来源与订阅",
      url: "#",
      icon: IconListDetails,
    },
    {
      title: "获取与更新（规划）",
      url: "#",
      icon: IconChartBar,
    },
    {
      title: "加工与质量（规划）",
      url: "#",
      icon: IconFolder,
    },
    {
      title: "运行保障（规划）",
      url: "#",
      icon: IconUsers,
    },
  ],
  navClouds: [
    {
      title: "Capture",
      icon: IconCamera,
      isActive: true,
      url: "#",
      items: [
        {
          title: "Active Proposals",
          url: "#",
        },
        {
          title: "Archived",
          url: "#",
        },
      ],
    },
    {
      title: "Proposal",
      icon: IconFileDescription,
      url: "#",
      items: [
        {
          title: "Active Proposals",
          url: "#",
        },
        {
          title: "Archived",
          url: "#",
        },
      ],
    },
    {
      title: "Prompts",
      icon: IconFileAi,
      url: "#",
      items: [
        {
          title: "Active Proposals",
          url: "#",
        },
        {
          title: "Archived",
          url: "#",
        },
      ],
    },
  ],
  navSecondary: [
    {
      title: "平台设置（规划）",
      url: "#",
      icon: IconSettings,
    },
    {
      title: "使用说明（示意）",
      url: "#",
      icon: IconHelp,
    },
    {
      title: "搜索（示意）",
      url: "#",
      icon: IconSearch,
    },
  ],
  documents: [
    {
      name: "资产库",
      url: "#",
      icon: IconDatabase,
    },
    {
      name: "知识与数据服务（规划）",
      url: "#",
      icon: IconReport,
    },
    {
      name: "Curator（规划）",
      url: "#",
      icon: IconFileWord,
    },
  ],
}

export function AppSidebar({ ...props }: React.ComponentProps<typeof Sidebar>) {
  return (
    <Sidebar collapsible="offcanvas" {...props}>
      <SidebarHeader>
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton
              asChild
              className="data-[slot=sidebar-menu-button]:p-1.5!"
            >
              <a href="?view=home">
                <IconInnerShadowTop className="size-5!" />
                <span className="text-base font-semibold">KEI-Curator</span>
              </a>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>
      <SidebarContent>
        <NavMain items={data.navMain} />
        <NavDocuments items={data.documents} />
        <NavSecondary items={data.navSecondary} className="mt-auto" />
      </SidebarContent>
      <SidebarFooter>
        <NavUser user={data.user} />
      </SidebarFooter>
    </Sidebar>
  )
}
