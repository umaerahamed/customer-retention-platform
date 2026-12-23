"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Activity, Server, Cpu, Database, Globe, RefreshCcw, ShieldCheck, AlertCircle } from "lucide-react"
import { Button } from "@/components/ui/button"
import { motion } from "framer-motion"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from "recharts"
import { AnimatedCounter } from "@/components/ui/animated-counter"
import { Badge } from "@/components/ui/badge"

// Mock timeseries data
const generateTimeseries = (base: number, variance: number) => {
  return Array.from({ length: 24 }).map((_, i) => ({
    time: `${i}:00`,
    value: Math.max(0, base + (Math.random() * variance - variance / 2))
  }))
}
const latencyData = generateTimeseries(120, 50)
const throughputData = generateTimeseries(45, 15)

import { useQuery } from "@tanstack/react-query"
import { fetchMonitoring } from "@/services/api"
import { Skeleton } from "@/components/ui/skeleton"

export default function MonitoringPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['monitoring'],
    queryFn: fetchMonitoring,
    refetchInterval: 5000,
  })

  const container = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.1 } }
  }
  const item = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0, transition: { type: "spring" as const, stiffness: 300 } }
  }

  if (isLoading) {
    return <div className="space-y-6"><Skeleton className="h-40 w-full" /><Skeleton className="h-64 w-full" /></div>
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6 pb-10">
      
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 border-b pb-6">
        <div>
          <h2 className="text-3xl font-extrabold tracking-tight">System Monitoring</h2>
          <div className="flex items-center gap-2 mt-2 flex-wrap">
            <Badge variant="outline" className="bg-emerald-500/10 text-emerald-500 border-emerald-500/20">
              <span className="w-2 h-2 rounded-full bg-emerald-500 mr-2 animate-pulse" />
              API {data?.health?.status === 'healthy' ? 'Healthy' : 'Down'}
            </Badge>
            <Badge variant="outline" className="bg-muted">
              Model: {data?.model?.model_version || "v2.1.0"}
            </Badge>
            <Badge variant="outline" className="bg-muted">
              Global Drift: {data?.drift?.metrics ? Math.round(data.drift.metrics[0]?.result?.dataset_drift_score * 100 || 0) : '0'}%
            </Badge>
            <span className="text-sm text-muted-foreground ml-2 hidden sm:inline-block">Datadog APM & Evidently Tracking</span>
          </div>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" className="h-9">
            <RefreshCcw className="h-4 w-4 mr-2" /> Refresh
          </Button>
          <Button variant="outline" size="sm" className="h-9">
            <Server className="h-4 w-4 mr-2" /> MLflow Server
          </Button>
        </div>
      </div>

      {/* Top Telemetry Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {[
          { title: "Avg API Latency", value: 118, suffix: "ms", icon: Activity, color: "text-blue-500" },
          { title: "Throughput", value: 42.4, suffix: " req/s", icon: Globe, color: "text-emerald-500", decimals: 1 },
          { title: "CPU Usage", value: 34, suffix: "%", icon: Cpu, color: "text-amber-500" },
          { title: "Memory (RAM)", value: 2.1, suffix: " GB", icon: Database, color: "text-indigo-500", decimals: 1 },
        ].map((metric, i) => (
          <motion.div key={i} variants={item}>
            <Card className="shadow-sm hover:shadow-md transition-shadow">
              <CardContent className="p-6">
                <div className="flex justify-between items-start">
                  <div className="space-y-1">
                    <p className="text-sm font-medium text-muted-foreground">{metric.title}</p>
                    <p className="text-3xl font-bold tracking-tight">
                      <AnimatedCounter value={metric.value} suffix={metric.suffix} decimals={metric.decimals} duration={1} />
                    </p>
                  </div>
                  <div className={`p-2 bg-muted rounded-md ${metric.color}`}>
                    <metric.icon className="h-5 w-5" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid gap-6 md:grid-cols-2">
        <motion.div variants={item}>
          <Card className="shadow-sm border-t-2 border-t-blue-500">
            <CardHeader className="pb-4">
              <CardTitle className="text-sm font-semibold">P95 Inference Latency (24h)</CardTitle>
            </CardHeader>
            <CardContent className="h-[250px] pt-0">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={latencyData}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--muted-foreground)/0.2)" />
                  <XAxis dataKey="time" hide />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={10} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '6px' }} />
                  <Line type="monotone" dataKey="value" stroke="#3b82f6" strokeWidth={2} dot={false} animationDuration={1500} />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div variants={item}>
          <Card className="shadow-sm border-t-2 border-t-emerald-500">
            <CardHeader className="pb-4">
              <CardTitle className="text-sm font-semibold">API Throughput (req/sec)</CardTitle>
            </CardHeader>
            <CardContent className="h-[250px] pt-0">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={throughputData}>
                  <defs>
                    <linearGradient id="colorTp" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--muted-foreground)/0.2)" />
                  <XAxis dataKey="time" hide />
                  <YAxis stroke="hsl(var(--muted-foreground))" fontSize={10} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '6px' }} />
                  <Area type="monotone" dataKey="value" stroke="#10b981" strokeWidth={2} fillOpacity={1} fill="url(#colorTp)" animationDuration={1500} />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Health Status Modules */}
      <div className="grid gap-6 md:grid-cols-3">
        <motion.div variants={item} className="col-span-2">
          <Card className="h-full shadow-sm">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-primary" /> Data Drift Monitor (Evidently)
              </CardTitle>
              <CardDescription>Continuous monitoring of incoming inference distributions against training baseline.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {['tenure', 'MonthlyCharges', 'Contract', 'PaymentMethod'].map((feat, i) => (
                  <div key={i} className="p-3 border rounded bg-muted/20">
                    <div className="text-xs font-semibold truncate" title={feat}>{feat}</div>
                    <div className="mt-2 flex items-center justify-between">
                      <div className="text-xs text-muted-foreground">Dist. Score</div>
                      <Badge variant="outline" className="bg-emerald-500/10 text-emerald-600 border-emerald-500/20 text-[10px] px-1.5 py-0">Stable</Badge>
                    </div>
                  </div>
                ))}
              </div>
              <Button variant="link" className="px-0 mt-2 h-auto text-xs text-primary">View Full Drift Report →</Button>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div variants={item}>
          <Card className="h-full shadow-sm bg-muted/10">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <AlertCircle className="h-4 w-4" /> System Alerts
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-start gap-3 text-sm p-3 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-700 dark:text-amber-400">
                <AlertCircle className="h-4 w-4 mt-0.5 shrink-0" />
                <div>
                  <div className="font-semibold">Memory Spike Detected</div>
                  <div className="text-xs opacity-80 mt-1">Pod 03 experienced 85% mem usage during batch scoring 2 hours ago.</div>
                </div>
              </div>
              <div className="flex items-start gap-3 text-sm p-3 rounded-md bg-background border">
                <ShieldCheck className="h-4 w-4 mt-0.5 shrink-0 text-emerald-500" />
                <div>
                  <div className="font-semibold">Model Reloaded</div>
                  <div className="text-xs text-muted-foreground mt-1">TelcoChurnChampion synced from DVC.</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

    </motion.div>
  )
}
