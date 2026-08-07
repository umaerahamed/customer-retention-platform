"use client"

import { useState } from "react"
import { Card } from "@/components/ui/card"
import { FileText, Download, Search, Filter, MoreHorizontal, ChevronLeft, ChevronRight } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { motion } from "framer-motion"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

const reportsData = [
  { id: "REP-2026-07-26", type: "Evaluation", name: "Champion Model Metrics (v2.1.0)", status: "Ready", size: "12 KB", date: "2 mins ago" },
  { id: "REP-2026-07-25", type: "Segmentation", name: "K-Means Cluster Profiles", status: "Ready", size: "45 KB", date: "1 day ago" },
  { id: "REP-2026-07-24", type: "Drift", name: "Evidently Data Quality Check", status: "Warning", size: "2.1 MB", date: "2 days ago" },
  { id: "REP-2026-07-20", type: "Evaluation", name: "Legacy Model Metrics (v1.9.4)", status: "Archived", size: "11 KB", date: "6 days ago" },
  { id: "REP-2026-07-15", type: "Explainability", name: "Global SHAP Summary", status: "Ready", size: "850 KB", date: "11 days ago" },
]

export default function ReportsPage() {
  const [search, setSearch] = useState("")

  const filteredData = reportsData.filter(r => 
    r.name.toLowerCase().includes(search.toLowerCase()) || 
    r.type.toLowerCase().includes(search.toLowerCase())
  )

  const container = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.05 } }
  }

  const item = {
    hidden: { opacity: 0, y: 10 },
    show: { opacity: 1, y: 0 }
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6 pb-10">
      
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h2 className="text-3xl font-extrabold tracking-tight">Report Center</h2>
          <p className="text-muted-foreground mt-1">Manage, filter, and export ML artifacts and analytical data.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" className="h-9">
            <Filter className="h-4 w-4 mr-2" /> Filter
          </Button>
          <Button className="h-9">
            Generate New
          </Button>
        </div>
      </div>

      <motion.div variants={item}>
        <Card className="shadow-sm border border-muted-foreground/10 overflow-hidden">
          <div className="p-4 border-b bg-muted/10 flex items-center justify-between">
            <div className="relative w-full max-w-sm">
              <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search reports..."
                className="pl-9 bg-background h-9"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <div className="hidden md:flex gap-2">
              <Button variant="ghost" size="sm" className="h-8">Export CSV</Button>
              <Button variant="ghost" size="sm" className="h-8">Export JSON</Button>
            </div>
          </div>
          
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow className="bg-muted/30 hover:bg-muted/30">
                  <TableHead className="w-[120px]">Report ID</TableHead>
                  <TableHead>Name</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Size</TableHead>
                  <TableHead>Created</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredData.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={7} className="h-32 text-center text-muted-foreground">
                      No reports found matching your criteria.
                    </TableCell>
                  </TableRow>
                ) : (
                  filteredData.map((report) => (
                    <TableRow key={report.id} className="group cursor-pointer">
                      <TableCell className="font-mono text-xs text-muted-foreground">{report.id}</TableCell>
                      <TableCell className="font-medium flex items-center gap-2">
                        <FileText className="h-4 w-4 text-primary/70" />
                        {report.name}
                      </TableCell>
                      <TableCell>
                        <Badge variant="outline" className="bg-muted text-xs font-normal">{report.type}</Badge>
                      </TableCell>
                      <TableCell>
                        <Badge 
                          variant="outline" 
                          className={`text-xs font-medium border-0
                            ${report.status === 'Ready' ? 'bg-emerald-500/15 text-emerald-600' : ''}
                            ${report.status === 'Warning' ? 'bg-amber-500/15 text-amber-600' : ''}
                            ${report.status === 'Archived' ? 'bg-muted text-muted-foreground' : ''}
                          `}
                        >
                          {report.status}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-xs text-muted-foreground">{report.size}</TableCell>
                      <TableCell className="text-xs text-muted-foreground">{report.date}</TableCell>
                      <TableCell className="text-right">
                        <DropdownMenu>
                          {/* @ts-expect-error Radix UI asChild typing mismatch in this environment */}
                          <DropdownMenuTrigger asChild>
                            <Button variant="ghost" className="h-8 w-8 p-0 opacity-0 group-hover:opacity-100 transition-opacity">
                              <span className="sr-only">Open menu</span>
                              <MoreHorizontal className="h-4 w-4" />
                            </Button>
                          </DropdownMenuTrigger>
                          <DropdownMenuContent align="end">
                            <DropdownMenuItem className="cursor-pointer">
                              <Download className="h-4 w-4 mr-2" /> Download JSON
                            </DropdownMenuItem>
                            <DropdownMenuItem className="cursor-pointer">
                              <Download className="h-4 w-4 mr-2" /> Download CSV
                            </DropdownMenuItem>
                          </DropdownMenuContent>
                        </DropdownMenu>
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>

          <div className="p-4 border-t bg-muted/5 flex items-center justify-between text-sm text-muted-foreground">
            <div>Showing {filteredData.length} of {reportsData.length} results</div>
            <div className="flex items-center gap-1">
              <Button variant="outline" size="icon" className="h-8 w-8" disabled><ChevronLeft className="h-4 w-4" /></Button>
              <Button variant="outline" size="icon" className="h-8 w-8" disabled><ChevronRight className="h-4 w-4" /></Button>
            </div>
          </div>
        </Card>
      </motion.div>
    </motion.div>
  )
}
