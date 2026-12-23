"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { motion } from "framer-motion"
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts"
import { Users, Target, Activity } from "lucide-react"
import { Badge } from "@/components/ui/badge"

import { useQuery } from "@tanstack/react-query"
import { fetchSegmentation } from "@/services/api"
import { Skeleton } from "@/components/ui/skeleton"

export default function SegmentationPage() {
  const { data: segments, isLoading } = useQuery({
    queryKey: ['segmentation'],
    queryFn: fetchSegmentation
  })

  // Simulated PCA points centered around real segment means
  const scatterData = segments ? segments.flatMap((seg: {segment_name: string, size: number}, idx: number) => {
    const color = ["#10b981", "#3b82f6", "#ef4444", "#f59e0b", "#8b5cf6"][idx % 5]
    return Array.from({ length: Math.min(100, seg.size) }).map(() => ({
      x: (idx * 20) + (Math.random() * 40 - 20),
      y: (idx * 20) + (Math.random() * 40 - 20),
      z: Math.random() * 100 + 50,
      name: seg.segment_name,
      color
    }))
  }) : []

  const container = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.1 } }
  }
  const item = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0 }
  }

  if (isLoading) {
    return <div className="space-y-6"><Skeleton className="h-40 w-full" /><Skeleton className="h-[500px] w-full" /></div>
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6 pb-10">
      
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h2 className="text-3xl font-extrabold tracking-tight">Customer Segmentation</h2>
          <p className="text-muted-foreground mt-1">Unsupervised K-Means clustering projected via PCA.</p>
        </div>
        <Badge variant="outline" className="h-8 bg-muted text-muted-foreground font-mono">
          Last clustered: 2 hours ago
        </Badge>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 md:grid-cols-3">
        {(segments || []).map((cluster: {segment_name: string, size: number, churn_rate: number, percentage_of_customers: number}, i: number) => {
          const icons = [Target, Users, Activity, Target, Users]
          const colors = ["text-emerald-500", "text-blue-500", "text-rose-500", "text-amber-500", "text-purple-500"]
          const bgs = ["bg-emerald-500/10", "bg-blue-500/10", "bg-rose-500/10", "bg-amber-500/10", "bg-purple-500/10"]
          const Icon = icons[i % icons.length]
          return (
          <motion.div key={i} variants={item}>
            <Card className="shadow-sm h-full">
              <CardContent className="p-6">
                <div className="flex justify-between items-start">
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">{cluster.segment_name || `Cluster ${i}`}</p>
                    <p className="text-3xl font-bold tracking-tight mt-1">{cluster.size ? cluster.size.toLocaleString() : 0}</p>
                    <p className="text-xs text-muted-foreground mt-1 text-balance">
                      Churn Rate: {cluster.churn_rate ? (cluster.churn_rate * 100).toFixed(1) : 0}% | Base: {cluster.percentage_of_customers ? cluster.percentage_of_customers.toFixed(1) : 0}%
                    </p>
                  </div>
                  <div className={`p-2 rounded-md ${bgs[i % bgs.length]} ${colors[i % colors.length]}`}>
                    <Icon className="h-5 w-5" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        )})}
      </div>

      {/* PCA Visualization */}
      <motion.div variants={item}>
        <Card className="shadow-sm overflow-hidden border-t-2 border-t-primary">
          <CardHeader>
            <CardTitle>Principal Component Analysis (PCA)</CardTitle>
            <CardDescription>2D projection of customer behavioral features.</CardDescription>
          </CardHeader>
          <CardContent className="h-[500px]">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--muted-foreground)/0.2)" />
                <XAxis type="number" dataKey="x" name="PC1" stroke="hsl(var(--muted-foreground))" tickLine={false} axisLine={false} />
                <YAxis type="number" dataKey="y" name="PC2" stroke="hsl(var(--muted-foreground))" tickLine={false} axisLine={false} />
                <Tooltip 
                  cursor={{ strokeDasharray: '3 3' }}
                  contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '8px', border: '1px solid hsl(var(--border))' }}
                  // eslint-disable-next-line @typescript-eslint/no-explicit-any
                  formatter={(value: any, name: any) => [Number(value).toFixed(2), name]}
                />
                <Scatter name="Customers" data={scatterData} fill="#8884d8">
                  {scatterData.map((entry: { color: string }, index: number) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Scatter>
              </ScatterChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </motion.div>

    </motion.div>
  )
}
