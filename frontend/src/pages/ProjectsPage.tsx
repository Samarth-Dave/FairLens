import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useProjects, useCreateProject, useDeleteProject } from '../hooks/useProjects'
import { Modal } from '../components/ui/Modal'
import { Button } from '../components/ui/Button'
import { Badge } from '../components/ui/Badge'
import { Spinner } from '../components/ui/Spinner'
import { Alert } from '../components/ui/Alert'
import { FolderOpen, Plus, Trash2, ArrowRight, Globe } from 'lucide-react'
import type { Domain } from '../types'

const DOMAINS: Domain[] = ['hiring', 'healthcare', 'finance', 'education', 'other']

export default function ProjectsPage() {
  const { data: projects, isLoading } = useProjects()
  const createProject = useCreateProject()
  const deleteProject = useDeleteProject()

  const [showCreate, setShowCreate] = useState(false)
  const [name, setName] = useState('')
  const [domain, setDomain] = useState<Domain>('hiring')
  const [formError, setFormError] = useState<string | null>(null)

  const handleCreate = async () => {
    if (!name.trim()) { setFormError('Project name is required'); return }
    try {
      await createProject.mutateAsync({ name: name.trim(), domain })
      setShowCreate(false)
      setName('')
      setDomain('hiring')
      setFormError(null)
    } catch (e: any) {
      setFormError(e.message || 'Failed to create project')
    }
  }

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this project?')) return
    await deleteProject.mutateAsync(id)
  }

  return (
    <div className="space-y-6 max-w-5xl">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Projects</h1>
          <p className="text-slate-500 text-sm mt-1">Organize your AI fairness audits by project</p>
        </div>
        <Button onClick={() => setShowCreate(true)} id="create-project-btn">
          <Plus size={18} /> New Project
        </Button>
      </div>

      {/* Grid */}
      {isLoading ? (
        <div className="flex justify-center py-20"><Spinner size="lg" /></div>
      ) : projects && projects.length > 0 ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {projects.map(project => (
            <div key={project.id} className="card-hover rounded-xl p-5 flex flex-col gap-3">
              <div className="flex items-start justify-between">
                <div className="w-10 h-10 bg-gradient-to-br from-indigo-100 to-violet-100 rounded-xl flex items-center justify-center">
                  <FolderOpen size={18} className="text-indigo-600" />
                </div>
                <button
                  onClick={() => handleDelete(project.id)}
                  className="p-1.5 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 transition-colors"
                  title="Delete project"
                >
                  <Trash2 size={15} />
                </button>
              </div>

              <div className="flex-1">
                <h3 className="font-semibold text-slate-800 mb-1">{project.name}</h3>
                <div className="flex items-center gap-2">
                  <Badge variant="default">{project.domain}</Badge>
                  <span className="text-xs text-slate-400">
                    {new Date(project.createdAt).toLocaleDateString()}
                  </span>
                </div>
              </div>

              <Link to={`/app/projects/${project.id}`} className="flex items-center gap-1.5 text-sm text-primary-600 hover:text-primary-700 font-medium mt-1">
                Open project <ArrowRight size={14} />
              </Link>
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-20 rounded-2xl border-dashed border-2 border-slate-200">
          <Globe size={44} className="text-slate-300 mx-auto mb-3" />
          <h3 className="font-medium text-slate-500 mb-1">No projects yet</h3>
          <p className="text-sm text-slate-400 mb-6">Create a project to organize your datasets and audits</p>
          <Button onClick={() => setShowCreate(true)}>
            <Plus size={16} /> Create Your First Project
          </Button>
        </div>
      )}

      {/* Create modal */}
      <Modal open={showCreate} onClose={() => setShowCreate(false)} title="Create Project">
        {formError && <Alert variant="error" className="mb-4">{formError}</Alert>}
        <div className="space-y-4">
          <div>
            <label className="label" htmlFor="project-name">Project Name</label>
            <input
              id="project-name"
              className="input"
              placeholder="e.g. Resume Screening Model v2"
              value={name}
              onChange={e => setName(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleCreate()}
            />
          </div>
          <div>
            <label className="label" htmlFor="project-domain">Domain</label>
            <select id="project-domain" className="input" value={domain} onChange={e => setDomain(e.target.value as Domain)}>
              {DOMAINS.map(d => <option key={d} value={d}>{d.charAt(0).toUpperCase() + d.slice(1)}</option>)}
            </select>
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="secondary" onClick={() => setShowCreate(false)}>Cancel</Button>
            <Button onClick={handleCreate} loading={createProject.isPending} id="confirm-create-project">
              Create Project
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
