"use client"

import { Search, Bell, User } from "lucide-react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { ThemeToggle } from "@/components/theme-toggle"
import { usePathname } from "next/navigation"

export function Topbar() {
  const pathname = usePathname()
  
  // Format pathname to title
  const title = pathname === "/" 
    ? "Dashboard" 
    : pathname.slice(1).charAt(0).toUpperCase() + pathname.slice(2).replace(/-/g, ' ')

  return (
    <header className="flex h-14 items-center gap-4 border-b bg-background px-4 lg:h-[60px] lg:px-6 shadow-sm z-10">
      <div className="flex-1">
        <h1 className="text-lg font-semibold md:text-xl tracking-tight">{title}</h1>
      </div>
      <div className="flex items-center gap-4">
        <form className="hidden md:flex relative">
          <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
          <Input
            type="search"
            placeholder="Search customers..."
            className="w-full appearance-none bg-background pl-8 shadow-none md:w-2/3 lg:w-[300px] h-9"
          />
        </form>
        <ThemeToggle />
        <Button variant="ghost" size="icon" className="h-9 w-9 relative">
          <Bell className="h-4 w-4" />
          <span className="absolute top-1.5 right-1.5 h-2 w-2 rounded-full bg-destructive"></span>
          <span className="sr-only">Toggle notifications</span>
        </Button>
        <Button variant="outline" size="icon" className="h-9 w-9 overflow-hidden rounded-full border">
          <User className="h-4 w-4" />
        </Button>
      </div>
    </header>
  )
}
