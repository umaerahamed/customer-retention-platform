import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Activity } from "lucide-react"

export default function EvaluationPage() {
  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Model Evaluation</h2>
        <p className="text-muted-foreground">Performance metrics for the active champion model.</p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card className="h-[400px]">
          <CardHeader>
            <CardTitle>ROC Curve</CardTitle>
            <CardDescription>Receiver Operating Characteristic (AUC: 0.842)</CardDescription>
          </CardHeader>
          <CardContent className="h-full flex items-center justify-center bg-muted/20 border-t border-dashed">
            <p className="text-muted-foreground font-medium flex items-center gap-2">
              <Activity className="h-5 w-5" />
              Awaiting FastAPI Integration
            </p>
          </CardContent>
        </Card>

        <Card className="h-[400px]">
          <CardHeader>
            <CardTitle>Precision-Recall Curve</CardTitle>
            <CardDescription>Evaluating trade-offs between precision and recall.</CardDescription>
          </CardHeader>
          <CardContent className="h-full flex items-center justify-center bg-muted/20 border-t border-dashed">
            <p className="text-muted-foreground font-medium flex items-center gap-2">
              <Activity className="h-5 w-5" />
              Awaiting FastAPI Integration
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
