import { Activity, AlertTriangle } from 'lucide-react'
import { Card, CardHeader } from '../components/ui/Card'
import { Alert } from '../components/ui/Alert'

export default function MonitoringPage() {
  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-3">
          <Activity size={22} className="text-blue-500" />
          Continuous Monitoring
        </h1>
        <p className="text-slate-500 text-sm mt-1">
          Real-time model performance and fairness drift monitoring
        </p>
      </div>

      <Alert variant="info" title="Coming in MVP v1.1">
        Continuous monitoring with Population Stability Index (PSI), Jensen-Shannon divergence alerts,
        and Firestore change-stream powered dashboard will be available in the next version.
        <br /><br />
        <strong>Planned features:</strong>
        <ul className="mt-2 space-y-1 text-sm list-disc list-inside">
          <li>PSI-based distribution drift detection per sensitive group</li>
          <li>Automated weekly fairness re-audits with comparison to baseline</li>
          <li>Email/Slack alerts when DI ratio drops below threshold</li>
          <li>Time-series charts of fairness metric evolution</li>
          <li>Webhook integrations for CI/CD pipelines</li>
        </ul>
      </Alert>

      <div className="grid sm:grid-cols-2 gap-5 opacity-50 pointer-events-none select-none">
        {[
          { title: 'Selection Rate Drift', desc: 'Track how selection rates change over time across demographic groups' },
          { title: 'Distribution PSI', desc: 'Population Stability Index for early detection of data drift' },
          { title: 'Fairness Metric Alerts', desc: 'Get notified when metrics exceed compliance thresholds' },
          { title: 'Automated Re-Audits', desc: 'Schedule periodic re-runs of complete fairness audits' },
        ].map(c => (
          <Card key={c.title}>
            <CardHeader title={c.title} subtitle={c.desc} />
            <div className="h-32 bg-slate-100 rounded-xl flex items-center justify-center">
              <div className="text-center">
                <AlertTriangle size={24} className="text-slate-300 mx-auto mb-1" />
                <p className="text-xs text-slate-400">Post-MVP</p>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
