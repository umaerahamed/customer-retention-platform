"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { motion } from "framer-motion"
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts"
import { TrendingUp, AlignLeft } from "lucide-react"

import { useQuery } from "@tanstack/react-query"
import { fetchExplainability } from "@/services/api"
import { Skeleton } from "@/components/ui/skeleton"

const waterfallData = [
  { name: "Base Value", start: 0, end: 0.25, color: "hsl(var(--muted-foreground))" },
  { name: "Contract_Month", start: 0.25, end: 0.55, color: "hsl(var(--destructive))" },
  { name: "Tenure=2", start: 0.55, end: 0.70, color: "hsl(var(--destructive))" },
  { name: "TechSupport_No", start: 0.70, end: 0.82, color: "hsl(var(--destructive))" },
  { name: "Internet_Fiber", start: 0.82, end: 0.89, color: "hsl(var(--destructive))" },
]

export default function ExplainabilityPage() {
  const { data: rawShapData, isLoading } = useQuery({
    queryKey: ['explainability'],
    queryFn: fetchExplainability
  })

  const featureImportance = (rawShapData || [])
    .map((item: {shap_value: number, feature: string}) => ({
      ...item,
      value: Math.abs(item.shap_value),
      color: item.shap_value > 0 ? "hsl(var(--destructive))" : "hsl(var(--emerald-500))"
    }))
    .sort((a: {value: number}, b: {value: number}) => b.value - a.value)
    .slice(0, 15) // Top 15

  const container = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.1 } }
  }
  const item = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0 }
  }

  if (isLoading) {
    return <div className="space-y-6"><Skeleton className="h-64 w-full" /><Skeleton className="h-96 w-full" /></div>
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6 pb-10">
      <div>
        <h2 className="text-3xl font-extrabold tracking-tight">Model Explainability</h2>
        <p className="text-muted-foreground mt-1">Global and local feature attributions via SHAP (SHapley Additive exPlanations).</p>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        
        {/* Feature Importance (Global) */}
        <motion.div variants={item} className="lg:col-span-2">
          <Card className="h-full shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><AlignLeft className="h-5 w-5 text-primary" /> Global Feature Importance</CardTitle>
              <CardDescription>Average absolute SHAP values across the entire validation dataset.</CardDescription>
            </CardHeader>
            <CardContent className="h-[450px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={featureImportance} layout="vertical" margin={{ top: 5, right: 30, left: 60, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="hsl(var(--muted-foreground)/0.2)" />
                  <XAxis type="number" stroke="hsl(var(--muted-foreground))" tickLine={false} axisLine={false} />
                  <YAxis type="category" dataKey="name" stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '8px', border: '1px solid hsl(var(--border))' }}
                    // eslint-disable-next-line @typescript-eslint/no-explicit-any
                    formatter={(value: any) => [Number(value).toFixed(3), 'Mean |SHAP|']}
                  />
                  <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                    {featureImportance.map((entry: {color: string}, index: number) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>

        {/* Local Waterfall Mock */}
        <motion.div variants={item}>
          <Card className="h-full shadow-sm border-l-4 border-l-amber-500">
            <CardHeader>
              <CardTitle>Local Waterfall (Demo)</CardTitle>
              <CardDescription>How a single high-risk prediction was constructed.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="text-xs text-muted-foreground uppercase tracking-wider font-semibold border-b pb-2">
                  Sample ID: CUST-9921
                </div>
                {waterfallData.map((node, i) => (
                  <div key={i} className="flex justify-between items-center text-sm p-2 rounded border bg-card">
                    <span className="font-medium">{node.name}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-muted-foreground">{(node.end - node.start).toFixed(2)}</span>
                      <TrendingUp className="h-4 w-4 text-destructive" />
                    </div>
                  </div>
                ))}
                <div className="pt-4 mt-4 border-t flex justify-between items-center text-lg font-bold">
                  <span>Final Risk</span>
                  <span className="text-destructive">89%</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

    </motion.div>
  )
}
