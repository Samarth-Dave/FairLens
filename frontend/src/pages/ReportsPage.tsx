import { useEffect, useState } from 'react'
import { collection, query, where, onSnapshot, orderBy } from 'firebase/firestore'
import { db } from '../config/firebase'
import { useAuth } from '../hooks/useAuth'
import type { Report } from '../types'
import { Card, CardHeader } from '../components/ui/Card'
import { Badge } from '../components/ui/Badge'
import { Spinner } from '../components/ui/Spinner'
import { FileText, Download, ExternalLink } from 'lucide-react'

const STANDARD_LABELS: Record<string, string> = {
  eu_ai_act: 'EU AI Act',
  nyc_ll144: 'NYC LL144',
  eeoc: 'EEOC',
  model_card: 'Model Card',
}

export default function ReportsPage() {
  const { user } = useAuth()
  const [reports, setReports] = useState<Report[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!user) return
    const unsub = onSnapshot(
      query(collection(db, 'reports'), where('ownerId', '==', user.uid)),
      snap => {
        setReports(snap.docs.map(d => ({ id: d.id, ...d.data() } as Report)))
        setLoading(false)
      }
    )
    return unsub
  }, [user])

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-3">
          <FileText size={22} className="text-emerald-500" />
          Compliance Reports
        </h1>
        <p className="text-slate-500 text-sm mt-1">
          EU AI Act, NYC LL144, EEOC, and Model Card PDFs generated from your audits
        </p>
      </div>

      {reports.length === 0 ? (
        <div className="card text-center py-20 border-dashed border-2 border-slate-200 rounded-2xl">
          <FileText size={40} className="text-slate-300 mx-auto mb-3" />
          <h3 className="font-medium text-slate-500 mb-1">No reports yet</h3>
          <p className="text-sm text-slate-400">Complete a model audit and generate a compliance report from the audit page</p>
        </div>
      ) : (
        <div className="space-y-3">
          {reports.map(report => (
            <div key={report.id} className="card p-5 flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="w-10 h-10 bg-emerald-100 rounded-xl flex items-center justify-center flex-shrink-0">
                  <FileText size={18} className="text-emerald-600" />
                </div>
                <div>
                  <div className="flex items-center gap-2 mb-0.5">
                    <p className="font-semibold text-slate-800">{STANDARD_LABELS[report.standard] || report.standard}</p>
                    <Badge variant="default">{report.standard}</Badge>
                  </div>
                  <p className="text-xs text-slate-400">
                    Audit: {report.auditId.slice(0, 8)}... · Generated {new Date(report.createdAt).toLocaleDateString()}
                  </p>
                </div>
              </div>
              {report.signedUrl ? (
                <a href={report.signedUrl} target="_blank" rel="noopener noreferrer" id={`download-report-${report.id}`}>
                  <button className="btn-secondary flex items-center gap-2 text-sm">
                    <Download size={15} /> Download PDF
                  </button>
                </a>
              ) : (
                <span className="text-xs text-slate-400">URL expired</span>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
