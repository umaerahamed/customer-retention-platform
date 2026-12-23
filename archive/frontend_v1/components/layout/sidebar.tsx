"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/lib/utils"
import {
  LayoutDashboard,
  Users,
  PieChart,
  Activity,
  Lightbulb,
  Briefcase,
  FileText,
  Settings,
  Server
} from "lucide-react"

const navigation = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Prediction", href: "/prediction", icon: Users },
  { name: "Segmentation", href: "/segmentation", icon: PieChart },
  { name: "Model Evaluation", href: "/evaluation", icon: Activity },
  { name: "Explainability", href: "/explainability", icon: Lightbulb },
  { name: "Business Insights", href: "/insights", icon: Briefcase },
  { name: "Reports", href: "/reports", icon: FileText },
  { name: "System Monitoring", href: "/monitoring", icon: Server },
  { name: "Settings", href: "/settings", icon: Settings },
]

export function Sidebar() {
  const pathname = usePathname()

  return (
    <div className="flex h-full w-64 flex-col border-r bg-card text-card-foreground shadow-sm transition-all duration-300">
      <div className="flex h-14 items-center border-b px-4 lg:h-[60px] lg:px-6">
        <Link href="/" className="flex items-center gap-2 font-semibold">
          <div className="h-6 w-6 rounded-sm bg-primary flex items-center justify-center">
            <span className="text-primary-foreground text-xs font-bold">TC</span>
          </div>
          <span className="text-lg">Telco Churn ML</span>
        </Link>
      </div>
      <div className="flex-1 overflow-y-auto py-4">
        <nav className="grid items-start px-2 text-sm font-medium lg:px-4">
          <div className="mb-2 px-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Platform
          </div>
          {navigation.map((item) => {
            const isActive = pathname === item.href
            return (
              <Link
                key={item.name}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2 text-muted-foreground transition-all hover:text-primary",
                  isActive && "bg-muted text-primary font-medium"
                )}
              >
                <item.icon className="h-4 w-4" />
                {item.name}
              </Link>
            )
          })}
        </nav>
      </div>
      <div className="mt-auto border-t p-4">
        <div className="flex items-center gap-3 rounded-lg px-3 py-2 text-xs text-muted-foreground">
          <div className="h-2 w-2 rounded-full bg-green-500"></div>
          Services Online
        </div>
      </div>
    </div>
  )
}
