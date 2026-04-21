import { useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useProject } from '../hooks/useProjects'
import { useUploadDataset, useScanDataset } from '../hooks/useDataset'
import { useCreateAudit } from '../hooks/useAudit'
import UploadDropzone from '../components/dataset/UploadDropzone'
import { Button } from '../components/ui/Button'
import { Alert } from '../components/ui/Alert'
import { CheckCircle, ChevronRight, Database, BarChart2, Upload } from 'lucide-react'

type Step = 'dataset' | 'model' | 'review'

const STEPS: { key: Step; label: string; icon: React.ElementType }[] = [
  { key: 'dataset', label: 'Upload Dataset', icon: Database },
  { key: 'model', label: 'Upload Model', icon: BarChart2 },
  { key: 'review', label: 'Configure & Run', icon: Upload },
]

export default function NewAuditWizardPage() {
  const { id: projectId } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { data: project } = useProject(projectId!)

  // Step state
  const [step, setStep] = useState<Step>('dataset')
  const [datasetFile, setDatasetFile] = useState<File | null>(null)
  const [modelFile, setModelFile] = useState<File | null>(null)
  const [labelCol, setLabelCol] = useState('')
  const [favorableLabel, setFavorableLabel] = useState('1')
  const [sensitiveCols, setSensitiveCols] = useState('')
  const [datasetId, setDatasetId] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const uploadDataset = useUploadDataset()
  const scanDataset = useScanDataset()
  const createAudit = useCreateAudit()

  const handleDatasetUpload = async () => {
    if (!datasetFile) { setError('Please select a dataset file'); return }
    setError(null)
    const fd = new FormData()
    fd.append('file', datasetFile)
    fd.append('projectId', projectId!)
    if (labelCol) fd.append('labelCol', labelCol)
    if (favorableLabel) fd.append('favorableLabel', favorableLabel)
    try {
      const result = await uploadDataset.mutateAsync(fd)
      setDatasetId(result.id)
      // Trigger scan
      await scanDataset.mutateAsync({ datasetId: result.id, declaredSensitiveCols: [] })
      setStep('model')
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || 'Upload failed')
    }
  }

  const handleAuditCreate = async () => {
    if (!modelFile) { setError('Please select a model file'); return }
    if (!datasetId) { setError('Dataset must be uploaded first'); return }
    if (!labelCol) { setError('Label column is required'); return }
    setError(null)
    const cols = sensitiveCols.split(',').map(s => s.trim()).filter(Boolean)
    if (cols.length === 0) { setError('Enter at least one sensitive column'); return }

    const fd = new FormData()
    fd.append('projectId', projectId!)
    fd.append('datasetId', datasetId)
    fd.append('labelCol', labelCol)
    fd.append('favorableLabel', favorableLabel)
    cols.forEach(c => fd.append('sensitiveCols', c))
    fd.append('modelFile', modelFile)

    try {
      const result = await createAudit.mutateAsync(fd)
      navigate(`/app/audits/${result.auditId}`)
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || 'Audit creation failed')
    }
  }

  const currentIdx = STEPS.findIndex(s => s.key === step)

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Breadcrumb */}
      <div className="text-sm text-slate-500 flex items-center gap-2">
        <Link to={`/app/projects/${projectId}`} className="hover:text-primary-600">{project?.name || 'Project'}</Link>
        <span>/</span>
        <span className="text-slate-800 font-medium">New Audit</span>
      </div>

      <h1 className="text-2xl font-bold text-slate-900">New AI Fairness Audit</h1>

      {/* Stepper */}
      <div className="flex items-center gap-2">
        {STEPS.map(({ key, label, icon: Icon }, i) => (
          <div key={key} className="flex items-center gap-2 flex-1">
            <div className={`flex items-center gap-2 ${i <= currentIdx ? 'text-primary-700' : 'text-slate-400'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 text-sm font-semibold ${
                i < currentIdx ? 'bg-emerald-500 text-white' :
                i === currentIdx ? 'bg-primary-600 text-white' :
                'bg-slate-200 text-slate-500'
              }`}>
                {i < currentIdx ? <CheckCircle size={16} /> : i + 1}
              </div>
              <span className="text-sm font-medium hidden sm:inline">{label}</span>
            </div>
            {i < STEPS.length - 1 && <ChevronRight size={14} className="text-slate-300 ml-auto flex-shrink-0" />}
          </div>
        ))}
      </div>

      {error && <Alert variant="error">{error}</Alert>}

      {/* Step 1: Dataset */}
      {step === 'dataset' && (
        <div className="card p-6 space-y-5">
          <h2 className="font-semibold text-slate-900 text-lg">Upload Dataset</h2>
          <UploadDropzone
            onFileAccepted={setDatasetFile}
            file={datasetFile}
            onRemove={() => setDatasetFile(null)}
            hint="CSV or JSON, up to 50 MB"
          />
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label" htmlFor="label-col">Label Column <span className="text-red-500">*</span></label>
              <input id="label-col" className="input" placeholder="e.g. income, hired, approved" value={labelCol} onChange={e => setLabelCol(e.target.value)} />
            </div>
            <div>
              <label className="label" htmlFor="favorable-label">Favorable Label Value</label>
              <input id="favorable-label" className="input" placeholder="e.g. 1 or >50K" value={favorableLabel} onChange={e => setFavorableLabel(e.target.value)} />
            </div>
          </div>
          <Button onClick={handleDatasetUpload} loading={uploadDataset.isPending || scanDataset.isPending} id="upload-dataset-btn">
            Upload & Start Scan →
          </Button>
        </div>
      )}

      {/* Step 2: Model */}
      {step === 'model' && (
        <div className="card p-6 space-y-5">
          <div className="flex items-center gap-2 text-emerald-700 bg-emerald-50 rounded-xl p-3 text-sm">
            <CheckCircle size={16} /> Dataset uploaded and scan started!
          </div>
          <h2 className="font-semibold text-slate-900 text-lg">Upload Trained Model</h2>
          <UploadDropzone
            onFileAccepted={setModelFile}
            file={modelFile}
            onRemove={() => setModelFile(null)}
            accept={{ 'application/octet-stream': ['.pkl', '.pickle'] }}
            hint=".pkl / .pickle sklearn model, up to 20 MB"
            label="Upload sklearn model (.pkl)"
          />
          <div>
            <label className="label" htmlFor="sensitive-cols">Sensitive Columns <span className="text-red-500">*</span></label>
            <input id="sensitive-cols" className="input" placeholder="e.g. sex, race (comma-separated)" value={sensitiveCols} onChange={e => setSensitiveCols(e.target.value)} />
            <p className="text-xs text-slate-400 mt-1">Enter column names from your dataset that represent protected attributes</p>
          </div>
          <Button onClick={handleAuditCreate} loading={createAudit.isPending} id="launch-audit-btn">
            Launch Audit →
          </Button>
        </div>
      )}
    </div>
  )
}
