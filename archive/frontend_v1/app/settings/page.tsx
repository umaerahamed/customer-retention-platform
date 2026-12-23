import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Settings } from "lucide-react"
import { Button } from "@/components/ui/button"

export default function SettingsPage() {
  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500 max-w-4xl mx-auto">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Platform Settings</h2>
        <p className="text-muted-foreground">Manage your API connections, themes, and notification preferences.</p>
      </div>

      <div className="grid gap-6">
        <Card>
          <CardHeader>
            <CardTitle>API Configuration</CardTitle>
            <CardDescription>Configure connection strings for the FastAPI backend.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex justify-between items-center p-4 border rounded-lg bg-muted/20">
              <div>
                <h4 className="font-semibold text-sm">FastAPI Endpoint</h4>
                <p className="text-xs text-muted-foreground mt-1">Currently pointing to local development server.</p>
              </div>
              <div className="text-sm font-mono bg-background px-3 py-1 rounded border">
                http://localhost:8000/api/v1
              </div>
            </div>
            <Button variant="outline">Update Connection</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>User Preferences</CardTitle>
            <CardDescription>Manage your visual and UI preferences.</CardDescription>
          </CardHeader>
          <CardContent className="h-40 flex items-center justify-center bg-muted/20 border-t border-dashed">
            <p className="text-muted-foreground font-medium flex items-center gap-2">
              <Settings className="h-5 w-5" />
              Settings Form coming in later phases.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
