"use client"

import { zodResolver } from "@hookform/resolvers/zod"
import { useForm } from "react-hook-form"
import * as z from "zod"
import { useMutation } from "@tanstack/react-query"
import { predictChurn } from "@/services/api"
import { Button } from "@/components/ui/button"
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { CheckCircle2, AlertTriangle, Loader2, Zap, TrendingUp, TrendingDown, DollarSign } from "lucide-react"
import { motion, AnimatePresence } from "framer-motion"
import { PieChart, Pie, Cell, ResponsiveContainer } from "recharts"
import { AnimatedCounter } from "@/components/ui/animated-counter"

const formSchema = z.object({
  gender: z.string().min(1, { message: "Please select a gender" }),
  seniorCitizen: z.string().min(1, { message: "Please select senior citizen status" }),
  tenure: z.coerce.number().min(0).max(100),
  monthlyCharges: z.coerce.number().min(0).max(1000),
  contract: z.string().min(1, { message: "Please select a contract type" }),
})

export default function PredictionPage() {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      gender: "",
      seniorCitizen: "",
      tenure: 12,
      monthlyCharges: 29.85,
      contract: "",
    },
  })

  const mutation = useMutation({
    mutationFn: predictChurn,
  })

  function onSubmit(values: z.infer<typeof formSchema>) {
    mutation.mutate(values)
  }

  // Animation variants
  const containerVars = {
    hidden: { opacity: 0, scale: 0.95 },
    show: { opacity: 1, scale: 1, transition: { staggerChildren: 0.1, duration: 0.3 } }
  }
  const itemVars = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0, transition: { type: "spring" as const, stiffness: 300 } }
  }

  const gaugeData = mutation.data ? [
    { name: "Risk", value: mutation.data.probability * 100, color: mutation.data.probability > 0.7 ? "hsl(var(--destructive))" : mutation.data.probability > 0.4 ? "hsl(var(--amber-500))" : "hsl(var(--emerald-500))" },
    { name: "Safe", value: 100 - (mutation.data.probability * 100), color: "hsl(var(--muted))" }
  ] : []

  return (
    <div className="h-full flex flex-col md:flex-row gap-6 md:gap-10 max-w-[1400px] mx-auto pb-10">
      
      {/* Left Panel: Customer Information */}
      <div className="w-full md:w-5/12 lg:w-1/3 flex flex-col space-y-6">
        <div>
          <h2 className="text-3xl font-extrabold tracking-tight">New Prediction</h2>
          <p className="text-muted-foreground mt-1">Configure customer profile to simulate retention risk.</p>
        </div>

        <Card className="flex-1 shadow-sm border-primary/10">
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <Zap className="h-5 w-5 text-primary" /> Profile Parameters
            </CardTitle>
            <CardDescription>Input features for the active Pipeline.</CardDescription>
          </CardHeader>
          <CardContent>
            <Form {...form}>
              <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-5">
                <div className="space-y-4">
                  <div className="p-4 rounded-lg bg-muted/30 border space-y-4">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">Demographics</h4>
                    <div className="grid grid-cols-2 gap-4">
                      <FormField
                        control={form.control}
                        name="gender"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>Gender</FormLabel>
                            <Select onValueChange={field.onChange} defaultValue={field.value}>
                              <FormControl>
                                <SelectTrigger className="bg-background"><SelectValue placeholder="Select..." /></SelectTrigger>
                              </FormControl>
                              <SelectContent>
                                <SelectItem value="Male">Male</SelectItem>
                                <SelectItem value="Female">Female</SelectItem>
                              </SelectContent>
                            </Select>
                            <FormMessage />
                          </FormItem>
                        )}
                      />
                      <FormField
                        control={form.control}
                        name="seniorCitizen"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>Senior</FormLabel>
                            <Select onValueChange={field.onChange} defaultValue={field.value}>
                              <FormControl>
                                <SelectTrigger className="bg-background"><SelectValue placeholder="Select..." /></SelectTrigger>
                              </FormControl>
                              <SelectContent>
                                <SelectItem value="1">Yes</SelectItem>
                                <SelectItem value="0">No</SelectItem>
                              </SelectContent>
                            </Select>
                            <FormMessage />
                          </FormItem>
                        )}
                      />
                    </div>
                  </div>

                  <div className="p-4 rounded-lg bg-muted/30 border space-y-4">
                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">Account & Services</h4>
                    <div className="grid grid-cols-2 gap-4">
                      <FormField
                        control={form.control}
                        name="tenure"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>Tenure (Mos)</FormLabel>
                            <FormControl><Input type="number" className="bg-background" {...field} /></FormControl>
                            <FormMessage />
                          </FormItem>
                        )}
                      />
                      <FormField
                        control={form.control}
                        name="monthlyCharges"
                        render={({ field }) => (
                          <FormItem>
                            <FormLabel>Monthly ($)</FormLabel>
                            <FormControl><Input type="number" step="0.01" className="bg-background" {...field} /></FormControl>
                            <FormMessage />
                          </FormItem>
                        )}
                      />
                    </div>
                    <FormField
                      control={form.control}
                      name="contract"
                      render={({ field }) => (
                        <FormItem>
                          <FormLabel>Contract Type</FormLabel>
                          <Select onValueChange={field.onChange} defaultValue={field.value}>
                            <FormControl>
                              <SelectTrigger className="bg-background"><SelectValue placeholder="Select type" /></SelectTrigger>
                            </FormControl>
                            <SelectContent>
                              <SelectItem value="Month-to-month">Month-to-month</SelectItem>
                              <SelectItem value="One year">One year</SelectItem>
                              <SelectItem value="Two year">Two year</SelectItem>
                            </SelectContent>
                          </Select>
                          <FormMessage />
                        </FormItem>
                      )}
                    />
                  </div>
                </div>

                <Button type="submit" className="w-full h-11 text-base font-semibold shadow-md hover:shadow-lg transition-all" disabled={mutation.isPending}>
                  {mutation.isPending ? (
                    <>
                      <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                      Computing Inference...
                    </>
                  ) : (
                    "Run Prediction Model"
                  )}
                </Button>
              </form>
            </Form>
          </CardContent>
        </Card>
      </div>

      {/* Right Panel: Results */}
      <div className="w-full md:w-7/12 lg:w-2/3">
        <AnimatePresence mode="wait">
          {!mutation.data && !mutation.isPending && (
            <motion.div 
              key="demo"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="h-full flex flex-col items-center justify-center space-y-6"
            >
              <Card className="w-full max-w-sm shadow-sm border-t-4 border-t-muted">
                <CardContent className="pt-8 pb-8 flex flex-col items-center text-center">
                  <div className="h-[120px] w-full relative opacity-50 grayscale">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={[{ value: 89, color: "hsl(var(--destructive))" }, { value: 11, color: "hsl(var(--muted))" }]}
                          cx="50%" cy="100%" startAngle={180} endAngle={0} innerRadius={60} outerRadius={80} dataKey="value" stroke="none"
                        >
                          <Cell fill="hsl(var(--destructive))" />
                          <Cell fill="hsl(var(--muted))" />
                        </Pie>
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="absolute bottom-0 left-0 right-0 flex justify-center">
                      <span className="text-3xl font-black">89%</span>
                    </div>
                  </div>
                  <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mt-4">Demo Risk Gauge</div>
                  <p className="text-sm text-muted-foreground mt-4 px-4">
                    Submit the form on the left to securely trigger the FastAPI scoring endpoint.
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          )}
          
          {mutation.isPending && (
            <motion.div 
              key="loading"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, filter: "blur(5px)" }}
              className="h-full flex flex-col items-center justify-center space-y-6 border rounded-2xl bg-muted/5 shadow-inner"
            >
              <div className="relative">
                <div className="absolute inset-0 bg-primary/20 rounded-full blur-xl animate-pulse"></div>
                <Loader2 className="h-12 w-12 text-primary animate-spin relative z-10" />
              </div>
              <p className="text-lg font-medium text-muted-foreground animate-pulse">Connecting to ML Pipeline...</p>
            </motion.div>
          )}

          {mutation.data && !mutation.isPending && (
            <motion.div 
              key="results"
              variants={containerVars}
              initial="hidden"
              animate="show"
              className="space-y-6"
            >
              {/* Top Metrics Row */}
              <div className="grid grid-cols-2 lg:grid-cols-3 gap-4">
                <motion.div variants={itemVars}>
                  <Card className="h-full bg-gradient-to-br from-card to-card/50 shadow-sm border-t-4 border-t-primary">
                    <CardContent className="pt-6 pb-6 flex flex-col items-center justify-center text-center">
                      <div className="h-[120px] w-full relative">
                        <ResponsiveContainer width="100%" height="100%">
                          <PieChart>
                            <Pie
                              data={gaugeData}
                              cx="50%"
                              cy="100%"
                              startAngle={180}
                              endAngle={0}
                              innerRadius={60}
                              outerRadius={80}
                              paddingAngle={0}
                              dataKey="value"
                              stroke="none"
                            >
                              {gaugeData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.color} />
                              ))}
                            </Pie>
                          </PieChart>
                        </ResponsiveContainer>
                        <div className="absolute bottom-0 left-0 right-0 flex justify-center">
                          <span className="text-3xl font-black">
                            <AnimatedCounter value={mutation.data.probability * 100} decimals={1} suffix="%" duration={1} />
                          </span>
                        </div>
                      </div>
                      <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mt-4">Churn Probability</div>
                    </CardContent>
                  </Card>
                </motion.div>

                <motion.div variants={itemVars}>
                  <Card className="h-full flex flex-col justify-center items-center shadow-sm">
                    <CardContent className="pt-6 pb-6 text-center space-y-4">
                      <div className={`h-16 w-16 mx-auto rounded-full flex items-center justify-center
                        ${mutation.data.predicted_class === 'Churn' ? 'bg-destructive/15 text-destructive' : 'bg-emerald-500/15 text-emerald-500'}
                      `}>
                        {mutation.data.predicted_class === 'Churn' && <AlertTriangle className="h-8 w-8" />}
                        {mutation.data.predicted_class !== 'Churn' && <CheckCircle2 className="h-8 w-8" />}
                      </div>
                      <div>
                        <div className="text-2xl font-bold">{mutation.data.predicted_class === 'Churn' ? 'High Risk' : 'Low Risk'}</div>
                        <div className="text-xs font-medium text-muted-foreground mt-1">{(mutation.data.confidence_score * 100).toFixed(1)}% Confidence Score</div>
                        <div className="text-xs font-medium text-primary mt-1">Segment: {mutation.data.customer_segment}</div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>

                <motion.div variants={itemVars} className="col-span-2 lg:col-span-1">
                  <Card className="h-full bg-emerald-500/10 border-emerald-500/20 shadow-sm">
                    <CardContent className="pt-6 pb-6 flex flex-col justify-center h-full space-y-3">
                      <div className="text-xs font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400">Est. Revenue Saved</div>
                      <div className="text-4xl font-extrabold text-emerald-700 dark:text-emerald-300">
                        <AnimatedCounter value={Number(form.getValues().monthlyCharges) * 12} prefix="$" decimals={0} duration={2} />
                      </div>
                      <p className="text-xs font-medium text-emerald-600/70 dark:text-emerald-400/70 leading-tight">Projected Annual CLV if successfully retained today.</p>
                    </CardContent>
                  </Card>
                </motion.div>
              </div>

              {/* Bottom Row */}
              <div className="grid md:grid-cols-2 gap-6">
                <motion.div variants={itemVars} className="h-full">
                  <Card className="h-full shadow-sm">
                    <CardHeader className="pb-3">
                      <CardTitle className="text-base flex items-center gap-2">
                        <Zap className="h-4 w-4 text-primary" /> SHAP Feature Impact
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        <div className="space-y-2">
                          <div className="text-xs font-semibold text-muted-foreground uppercase flex items-center gap-1">
                            <TrendingUp className="h-3 w-3 text-destructive" /> Driving Risk Up
                          </div>
                          {mutation.data.top_factors.filter((f: {type: string}) => f.type === 'positive').map((f: {name: string, impact: number}, i: number) => (
                            <div key={i} className="flex justify-between items-center text-sm p-2 rounded bg-destructive/10 border border-destructive/20 text-destructive font-medium">
                              <span>{f.name}</span>
                              <span>+{f.impact.toFixed(3)}</span>
                            </div>
                          ))}
                        </div>
                        <div className="space-y-2">
                          <div className="text-xs font-semibold text-muted-foreground uppercase flex items-center gap-1">
                            <TrendingDown className="h-3 w-3 text-emerald-500" /> Driving Risk Down
                          </div>
                          {mutation.data.top_factors.filter((f: {type: string}) => f.type === 'negative').map((f: {name: string, impact: number}, i: number) => (
                            <div key={i} className="flex justify-between items-center text-sm p-2 rounded bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 font-medium">
                              <span>{f.name}</span>
                              <span>{f.impact.toFixed(3)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>

                <motion.div variants={itemVars} className="h-full">
                  <Card className="h-full shadow-sm border-l-4 border-l-blue-500">
                    <CardHeader className="pb-3">
                      <CardTitle className="text-base flex items-center gap-2">
                        <Lightbulb className="h-4 w-4 text-blue-500" /> Retention Engine
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-muted-foreground leading-relaxed">
                        {mutation.data.recommendation}
                      </p>
                      <div className="mt-6 flex flex-col gap-2">
                        <Button variant="default" className="w-full justify-start bg-blue-600 hover:bg-blue-700 text-white">
                          <DollarSign className="mr-2 h-4 w-4" /> Apply 20% Discount Auth
                        </Button>
                        <Button variant="outline" className="w-full justify-start">
                          Schedule Success Manager Call
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              </div>

            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}

// Inline Icon to save imports if missing
function Lightbulb(props: React.SVGProps<SVGSVGElement>) {
  return (
    <svg
      {...props}
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1.3.5 2.6 1.5 3.5.8.8 1.3 1.5 1.5 2.5" />
      <path d="M9 18h6" />
      <path d="M10 22h4" />
    </svg>
  )
}
