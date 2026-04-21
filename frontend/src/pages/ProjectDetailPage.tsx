import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useProject } from '../hooks/useProjects'
import { collection, query, where, onSnapshot } from 'firebase/firestore'
import { db } from '../config/firebase'
import { useEffect } from 'react'
import type { Dataset, Audit } from '../types'
import { Card, CardHeader } from '../components/ui/Card'
import { Badge } from '../components/ui/Badge'
import { Spinner } from '../components/ui/Spinner'
import ProgressTracker from '../components/audit/ProgressTracker'
import { Plus, Database, BarChart2, ArrowRight, FolderOpen } from 'lucide-react'

function statusBadge(status: string) {
  if (status === 'completed' || status === 'scanned') return <Badge variant="pass">{status}</Badge>
  if (status === 'failed') return <Badge variant="fail">{status}</Badge>
  if (status === 'running' || status === 'scanning') return <Badge variant="medium">{status}</Badge>
  return <Badge variant="default">{status}</Badge>
}

export default function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { data: project, isLoading } = useProject(id!)
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [audits, setAudits] = useState<Audit[]>([])

  useEffect(() => {
    if (!id) return
    const dsUnsub = onSnapshot(
      query(collection(db, 'datasets'), where('projectId', '==', id)),
      snap => setDatasets(snap.docs.map(d => ({ id: d.id, ...d.data() } as Dataset)))
    )
    const auUnsub = onSnapshot(
      query(collection(db, 'audits'), where('projectId', '==', id)),
      snap => setAudits(snap.docs.map(d => ({ id: d.id, ...d.data() } as Audit)))
    )
    return () => { dsUnsub(); auUnsub() }
  }, [id])

  if (isLoading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>
  if (!project) return <div className="text-slate-500 py-20 text-center">Project not found</div>

  return (
    <div className="space-y-7 max-w-5xl">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm text-slate-500 mb-2">
            <Link to="/app/projects" className="hover:text-primary-600">Projects</Link>
            <span>/</span>
            <span className="text-slate-800 font-medium">{project.name}</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-3">
            <FolderOpen size={24} className="text-indigo-500" />
            {project.name}
          </h1>
          <Badge variant="default" className="mt-2">{project.domain}</Badge>
        </div>
        <Link to={`/app/projects/${id}/new-audit`}>
          <button className="btn-primary" id="new-audit-btn">
            <Plus size={18} /> New Audit
          </button>
        </Link>
      </div>

      {/* Datasets */}
      <Card>
        <CardHeader
          title={<div className="flex items-center gap-2"><Database size={18} className="text-indigo-500" /> Datasets ({datasets.length})</div>}
        />
        {datasets.length === 0 ? (
          <p className="text-sm text-slate-400 text-center py-6">No datasets yet. Start a new audit to upload one.</p>
        ) : (
          <div className="space-y-3">
            {datasets.map(ds => (
              <div key={ds.id} className="flex items-center justify-between p-3 bg-slate-50 rounded-xl border border-slate-200">
                <div className="flex items-center gap-3">
                  <Database size={16} className="text-slate-400" />
                  <div>
                    <p className="text-sm font-medium text-slate-800">{ds.filename}</p>
                    <p className="text-xs text-slate-400">
                      {ds.rowCount ? `${ds.rowCount.toLocaleString()} rows` : `${(ds.sizeBytes / 1024).toFixed(0)} KB`}
                      {ds.labelCol && ` · label: ${ds.labelCol}`}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  {statusBadge(ds.status)}
                  {(ds.status === 'scanning' || ds.status === 'running') && (
                    <div className="w-28">
                      <ProgressTracker status={ds.status as any} progress={ds.progress} />
                    </div>
                  )}
                  {ds.status === 'scanned' && (
                    <Link to={`/app/datasets/${ds.id}/scan`} className="text-xs text-primary-600 hover:underline flex items-center gap-1">
                      View results <ArrowRight size={12} />
                    </Link>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      {/* Audits */}
      <Card>
        <CardHeader
          title={<div className="flex items-center gap-2"><BarChart2 size={18} className="text-violet-500" /> Model Audits ({audits.length})</div>}
        />
        {audits.length === 0 ? (
          <p className="text-sm text-slate-400 text-center py-6">No model audits yet.</p>
        ) : (
          <div className="space-y-3">
            {audits.map(au => (
              <div key={au.id} className="flex items-center justify-between p-3 bg-slate-50 rounded-xl border border-slate-200">
                <div className="flex items-center gap-3">
                  <BarChart2 size={16} className="text-slate-400" />
                  <div>
                    <p className="text-sm font-medium text-slate-800">Audit — {au.sensitiveCols.join(', ')}</p>
                    <p className="text-xs text-slate-400">
                      label: {au.labelCol} · {new Date(au.createdAt).toLocaleDateString()}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  {statusBadge(au.status)}
                  {au.results && (
                    <span className={`text-sm font-bold ${au.results.overallRiskScore >= 60 ? 'text-red-600' : au.results.overallRiskScore >= 30 ? 'text-amber-600' : 'text-emerald-600'}`}>
                      Risk: {au.results.overallRiskScore}/100
                    </span>
                  )}
                  {au.status === 'completed' && (
                    <Link to={`/app/audits/${au.id}`} className="text-xs text-primary-600 hover:underline flex items-center gap-1">
                      View <ArrowRight size={12} />
                    </Link>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}
