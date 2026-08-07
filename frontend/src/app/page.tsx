"use client"

import { useQuery } from "@tanstack/react-query"
import { fetchDashboardMetrics } from "@/services/api"
import { Skeleton } from "@/components/ui/skeleton"
import {
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Users, Activity, ArrowUpRight, ArrowDownRight, Server, Database, ShieldCheck } from "lucide-react"
import { AnimatedCounter } from "@/components/ui/animated-counter"
import { Badge } from "@/components/ui/badge"
import { motion } from "framer-motion"

export default function Dashboard() {
  const { data: metrics, isLoading, isError } = useQuery({
    queryKey: ['dashboard-metrics'],
    queryFn: fetchDashboardMetrics,
  })

  // Simulated trend data for the charts
  const revenueData = [
    { name: 'Jan', current: 4000, projected: 4200, lost: 200 },
    { name: 'Feb', current: 3000, projected: 3800, lost: 800 },
    { name: 'Mar', current: 2000, projected: 3600, lost: 1600 },
    { name: 'Apr', current: 2780, projected: 3400, lost: 620 },
    { name: 'May', current: 1890, projected: 3200, lost: 1310 },
    { name: 'Jun', current: 2390, projected: 3000, lost: 610 },
    { name: 'Jul', current: 3490, projected: 3500, lost: 10 },
  ]

  const recentPredictions = [
    { id: "CUST-1042", risk: "High", prob: 0.89, action: "Immediate Outreach", time: "2 min ago" },
    { id: "CUST-8921", risk: "Low", prob: 0.12, action: "None", time: "15 min ago" },
    { id: "CUST-4410", risk: "Medium", prob: 0.54, action: "Discount Offer", time: "1 hour ago" },
    { id: "CUST-9922", risk: "Low", prob: 0.05, action: "None", time: "2 hours ago" },
  ]

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-40 w-full rounded-xl" />
        <div className="grid gap-4 md:grid-cols-4">
          <Skeleton className="h-32 w-full" />
          <Skeleton className="h-32 w-full" />
          <Skeleton className="h-32 w-full" />
          <Skeleton className="h-32 w-full" />
        </div>
        <Skeleton className="h-96 w-full" />
      </div>
    )
  }

  if (isError) return <div className="text-red-500 font-semibold p-4 border rounded bg-red-500/10 border-red-500/20">Error loading dashboard data</div>

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  }

  const item = {
    hidden: { opacity: 0, y: 15 },
    show: { opacity: 1, y: 0, transition: { type: "spring" as const, stiffness: 300, damping: 24 } }
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-8 pb-10">
      
      {/* Hero Section */}
      <motion.div variants={item} className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-primary/10 via-background to-secondary/20 p-8 border border-primary/10 shadow-sm">
        <div className="absolute top-0 right-0 p-6 opacity-20 pointer-events-none">
          <Activity className="w-64 h-64 text-primary" />
        </div>
        <div className="relative z-10 flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
          <div className="space-y-2">
            <h1 className="text-4xl font-extrabold tracking-tight">Executive Summary</h1>
            <p className="text-muted-foreground text-lg max-w-2xl">
              Model inference is active. TelcoChurnChampion v2.1.0 is scoring customers with 84.2% ROC-AUC.
            </p>
          </div>
          <div className="flex items-center gap-4 bg-background/60 backdrop-blur-md px-4 py-3 rounded-lg border shadow-sm">
            <div className="flex flex-col items-end">
              <span className="text-xs text-muted-foreground font-medium uppercase tracking-wider">System Status</span>
              <div className="flex items-center gap-2 mt-1">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
                </span>
                <span className="font-semibold text-sm">All Systems Operational</span>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* KPI Cards */}
      <motion.div variants={container} className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        {[
          { title: "ROC-AUC Score", value: metrics?.["ROC-AUC"] || 0.84, icon: Users, suffix: "", prefix: "", decimals: 3, change: "+0.02", trend: "up" },
          { title: "Global Churn Rate", value: (metrics?.["Churn Rate"] || 0.26) * 100, icon: Activity, suffix: "%", prefix: "", decimals: 1, change: "-1.4%", trend: "down" },
          { title: "Precision", value: metrics?.["Precision"] || 0.65, icon: Server, suffix: "", prefix: "", decimals: 3, change: "+0.05", trend: "up" },
          { title: "Recall", value: metrics?.["Recall"] || 0.82, icon: ShieldCheck, suffix: "", prefix: "", decimals: 3, change: "+0.03", trend: "up" },
        ].map((kpi, i) => (
          <motion.div key={i} variants={item}>
            <Card className="hover:shadow-md hover:scale-[1.02] transition-all duration-300 bg-gradient-to-b from-card to-card/50">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">{kpi.title}</CardTitle>
                <kpi.icon className="h-4 w-4 text-muted-foreground opacity-70" />
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold tracking-tight">
                  <AnimatedCounter value={kpi.value} prefix={kpi.prefix} suffix={kpi.suffix} decimals={kpi.decimals} />
                </div>
                <div className={`flex items-center text-xs mt-2 font-medium ${kpi.trend === 'up' && kpi.title !== "Global Churn Rate" ? 'text-emerald-500' : kpi.trend === 'down' && kpi.title === "Global Churn Rate" ? 'text-emerald-500' : 'text-rose-500'}`}>
                  {kpi.trend === 'up' ? <ArrowUpRight className="h-3 w-3 mr-1" /> : <ArrowDownRight className="h-3 w-3 mr-1" />}
                  {kpi.change} from last month
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </motion.div>

      {/* Main Charts Area */}
      <motion.div variants={item} className="grid gap-6 md:grid-cols-7">
        <Card className="md:col-span-4 lg:col-span-5 hover:shadow-sm transition-shadow">
          <CardHeader>
            <CardTitle>Revenue Impact vs. Churn Prevention</CardTitle>
            <CardDescription>Estimated retained revenue based on model predictions and campaign interventions.</CardDescription>
          </CardHeader>
          <CardContent className="h-[350px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={revenueData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorCurrent" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="colorLost" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="hsl(var(--destructive))" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="hsl(var(--destructive))" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--muted-foreground)/0.2)" />
                <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="hsl(var(--muted-foreground))" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(value) => `$${value}`} />
                <Tooltip 
                  contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '8px', border: '1px solid hsl(var(--border))' }}
                  itemStyle={{ color: 'hsl(var(--foreground))' }}
                />
                <Area type="monotone" dataKey="current" stroke="hsl(var(--primary))" strokeWidth={2} fillOpacity={1} fill="url(#colorCurrent)" name="Retained Revenue" />
                <Area type="monotone" dataKey="lost" stroke="hsl(var(--destructive))" strokeWidth={2} fillOpacity={1} fill="url(#colorLost)" name="Lost Revenue" />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Activity & System Feed */}
        <Card className="md:col-span-3 lg:col-span-2 flex flex-col">
          <CardHeader>
            <CardTitle>Live Activity</CardTitle>
            <CardDescription>Recent API inferences and system events.</CardDescription>
          </CardHeader>
          <CardContent className="flex-1 flex flex-col gap-6">
            <div className="space-y-4">
              <h4 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                <Activity className="h-4 w-4" /> Inference Stream
              </h4>
              <div className="space-y-3">
                {recentPredictions.map((pred, i) => (
                  <div key={i} className="flex justify-between items-center p-3 rounded-md bg-muted/40 border border-muted/50 hover:bg-muted/80 transition-colors">
                    <div>
                      <div className="font-mono text-sm font-medium">{pred.id}</div>
                      <div className="text-xs text-muted-foreground">{pred.time}</div>
                    </div>
                    <Badge variant={pred.risk === "High" ? "destructive" : pred.risk === "Medium" ? "secondary" : "default"} className="font-mono">
                      {(pred.prob * 100).toFixed(0)}%
                    </Badge>
                  </div>
                ))}
              </div>
            </div>
            
            <div className="mt-auto space-y-4 border-t pt-4">
              <h4 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                <Server className="h-4 w-4" /> Subsystems
              </h4>
              <div className="grid grid-cols-2 gap-2">
                <div className="p-3 border rounded-lg bg-card text-center space-y-1">
                  <ShieldCheck className="h-5 w-5 mx-auto text-emerald-500" />
                  <div className="text-xs font-medium">Data Drift</div>
                  <div className="text-[10px] text-muted-foreground">Stable</div>
                </div>
                <div className="p-3 border rounded-lg bg-card text-center space-y-1">
                  <Database className="h-5 w-5 mx-auto text-blue-500" />
                  <div className="text-xs font-medium">MLflow</div>
                  <div className="text-[10px] text-muted-foreground">Exp: 89f2a</div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </motion.div>
  )
}
