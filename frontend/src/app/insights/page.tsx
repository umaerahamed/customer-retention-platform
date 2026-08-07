"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { motion } from "framer-motion"
import { Users, DollarSign, Target, TrendingDown, BarChart3 } from "lucide-react"
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"
import { AnimatedCounter } from "@/components/ui/animated-counter"
import { Badge } from "@/components/ui/badge"

const retentionTrend = [
  { month: "Jan", retained: 92.1 },
  { month: "Feb", retained: 91.5 },
  { month: "Mar", retained: 90.8 },
  { month: "Apr", retained: 91.2 },
  { month: "May", retained: 89.4 },
  { month: "Jun", retained: 88.9 },
  { month: "Jul", retained: 91.8 },
]

export default function InsightsPage() {
  const container = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.1 } }
  }
  const item = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0 }
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6 pb-10">
      
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 border-b pb-6">
        <div>
          <h2 className="text-3xl font-extrabold tracking-tight">Business Insights</h2>
          <p className="text-muted-foreground mt-1">Translating predictive ML signals into actionable financial metrics.</p>
        </div>
        <Badge className="bg-primary/10 text-primary border-primary/20">Executive View</Badge>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        <motion.div variants={item}>
          <Card className="h-full bg-gradient-to-br from-destructive/10 to-card shadow-sm border-destructive/20">
            <CardContent className="p-6">
              <div className="flex justify-between items-start">
                <div>
                  <p className="text-sm font-semibold uppercase tracking-wider text-destructive">Total Revenue at Risk</p>
                  <p className="text-4xl font-extrabold text-foreground mt-2">
                    <AnimatedCounter value={342500} prefix="$" />
                  </p>
                </div>
                <div className="p-3 bg-destructive/20 text-destructive rounded-xl">
                  <DollarSign className="h-6 w-6" />
                </div>
              </div>
              <p className="text-xs text-muted-foreground mt-4 leading-relaxed">
                Projected MRR lost in the next 30 days if no retention interventions occur.
              </p>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div variants={item}>
          <Card className="h-full bg-gradient-to-br from-amber-500/10 to-card shadow-sm border-amber-500/20">
            <CardContent className="p-6">
              <div className="flex justify-between items-start">
                <div>
                  <p className="text-sm font-semibold uppercase tracking-wider text-amber-600 dark:text-amber-500">Likely to Churn</p>
                  <p className="text-4xl font-extrabold text-foreground mt-2">
                    <AnimatedCounter value={1428} />
                  </p>
                </div>
                <div className="p-3 bg-amber-500/20 text-amber-600 dark:text-amber-500 rounded-xl">
                  <Users className="h-6 w-6" />
                </div>
              </div>
              <p className="text-xs text-muted-foreground mt-4 leading-relaxed">
                Customers identified by the model with a churn probability {">"} 70%.
              </p>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div variants={item}>
          <Card className="h-full bg-gradient-to-br from-primary/10 to-card shadow-sm border-primary/20">
            <CardContent className="p-6">
              <div className="flex justify-between items-start">
                <div>
                  <p className="text-sm font-semibold uppercase tracking-wider text-primary">Top Risky Segment</p>
                  <p className="text-2xl font-extrabold text-foreground mt-2">
                    Month-to-Month
                  </p>
                  <p className="text-lg font-bold text-foreground">Fiber Users</p>
                </div>
                <div className="p-3 bg-primary/20 text-primary rounded-xl">
                  <Target className="h-6 w-6" />
                </div>
              </div>
              <p className="text-xs text-muted-foreground mt-2 leading-relaxed">
                This demographic accounts for 62% of the total revenue at risk.
              </p>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <motion.div variants={item}>
          <Card className="h-full shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><BarChart3 className="h-5 w-5 text-primary" /> Monthly Retention Trend</CardTitle>
            </CardHeader>
            <CardContent className="h-[250px]">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={retentionTrend}>
                  <defs>
                    <linearGradient id="colorRt" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="hsl(var(--muted-foreground)/0.2)" />
                  <XAxis dataKey="month" stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis domain={[80, 100]} stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} tickFormatter={(val) => `${val}%`} />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '8px' }} />
                  <Area type="monotone" dataKey="retained" stroke="#3b82f6" strokeWidth={3} fillOpacity={1} fill="url(#colorRt)" />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div variants={item}>
          <Card className="h-full shadow-sm">
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><TrendingDown className="h-5 w-5 text-emerald-500" /> Suggested Campaigns</CardTitle>
              <CardDescription>AI-generated retention strategies for targeted segments.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="p-4 rounded-lg border bg-emerald-500/5">
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="font-semibold text-emerald-600 dark:text-emerald-400">Lock-in Discount Offer</h4>
                      <p className="text-sm text-muted-foreground mt-1">Target: Month-to-month users with tenure &gt; 6 mos.</p>
                    </div>
                    <Badge variant="outline" className="text-emerald-500 border-emerald-500/30 bg-emerald-500/10">High Impact</Badge>
                  </div>
                  <div className="mt-3 text-sm font-medium">Est. Savings: $45,000 / mo</div>
                </div>
                
                <div className="p-4 rounded-lg border bg-blue-500/5">
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="font-semibold text-blue-600 dark:text-blue-400">Free Tech Support Add-on</h4>
                      <p className="text-sm text-muted-foreground mt-1">Target: Fiber optic users experiencing issues.</p>
                    </div>
                    <Badge variant="outline" className="text-blue-500 border-blue-500/30 bg-blue-500/10">Medium Impact</Badge>
                  </div>
                  <div className="mt-3 text-sm font-medium">Est. Savings: $12,500 / mo</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </motion.div>
  )
}
