import { useProjects } from '../hooks/useProjects'
import { useAuth } from '../hooks/useAuth'
import { Card } from '../components/ui/Card'
import { Badge } from '../components/ui/Badge'
import { Spinner } from '../components/ui/Spinner'
import { Link } from 'react-router-dom'
import { FolderOpen, Plus, ShieldCheck, BarChart3, TrendingUp, ArrowRight } from 'lucide-react'
import { riskScoreLabel } from '../lib/utils'

export default function DashboardPage() {
  const { user } = useAuth()
  const { data: projects, isLoading } = useProjects()

  const name = user?.displayName?.split(' ')[0] || user?.email?.split('@')[0] || 'there'

  return (
    <div className="space-y-8 max-w-6xl">
      {/* Welcome */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Welcome back, {name} 👋</h1>
          <p className="text-slate-500 mt-1">Manage your AI fairness audits and compliance reports</p>
        </div>
        <Link to="/app/projects">
          <button className="btn-primary">
            <Plus size={18} /> New Project
          </button>
        </Link>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-indigo-100 rounded-xl flex items-center justify-center flex-shrink-0">
            <FolderOpen size={22} className="text-indigo-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-slate-900">{projects?.length ?? 0}</p>
            <p className="text-sm text-slate-500">Projects</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-violet-100 rounded-xl flex items-center justify-center flex-shrink-0">
            <BarChart3 size={22} className="text-violet-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-slate-900">0</p>
            <p className="text-sm text-slate-500">Audits completed</p>
          </div>
        </Card>
        <Card className="flex items-center gap-4">
          <div className="w-12 h-12 bg-emerald-100 rounded-xl flex items-center justify-center flex-shrink-0">
            <ShieldCheck size={22} className="text-emerald-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-slate-900">0</p>
            <p className="text-sm text-slate-500">Reports generated</p>
          </div>
        </Card>
      </div>

      {/* Projects */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-slate-900">Recent Projects</h2>
          <Link to="/app/projects" className="text-sm text-primary-600 hover:text-primary-700 font-medium flex items-center gap-1">
            View all <ArrowRight size={14} />
          </Link>
        </div>

        {isLoading ? (
          <div className="flex justify-center py-12"><Spinner size="lg" /></div>
        ) : projects && projects.length > 0 ? (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {projects.slice(0, 6).map(project => (
              <Link key={project.id} to={`/app/projects/${project.id}`}>
                <div className="card-hover p-5 rounded-xl h-full">
                  <div className="flex items-start justify-between mb-3">
                    <div className="w-9 h-9 bg-gradient-to-br from-indigo-100 to-violet-100 rounded-xl flex items-center justify-center">
                      <FolderOpen size={16} className="text-indigo-600" />
                    </div>
                    <Badge variant="default">{project.domain}</Badge>
                  </div>
                  <h3 className="font-semibold text-slate-800 mb-1">{project.name}</h3>
                  <p className="text-xs text-slate-400">
                    {new Date(project.createdAt).toLocaleDateString()}
                  </p>
                </div>
              </Link>
            ))}
          </div>
        ) : (
          <div className="card text-center py-16 rounded-2xl border-dashed border-2 border-slate-200">
            <FolderOpen size={40} className="text-slate-300 mx-auto mb-3" />
            <h3 className="font-medium text-slate-500 mb-1">No projects yet</h3>
            <p className="text-sm text-slate-400 mb-5">Create your first project to start auditing AI models</p>
            <Link to="/app/projects">
              <button className="btn-primary"><Plus size={16} /> Create Project</button>
            </Link>
          </div>
        )}
      </div>

      {/* Quick actions */}
      <div>
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Quick Actions</h2>
        <div className="grid sm:grid-cols-2 gap-4">
          <Link to="/app/llm-audit">
            <div className="card-hover p-5 flex items-center gap-4">
              <div className="w-10 h-10 bg-violet-100 rounded-xl flex items-center justify-center">
                <TrendingUp size={20} className="text-violet-600" />
              </div>
              <div>
                <p className="font-semibold text-slate-800">Run LLM Audit</p>
                <p className="text-sm text-slate-500">Test your LLM for demographic bias with counterfactual prompts</p>
              </div>
              <ArrowRight size={16} className="text-slate-400 ml-auto" />
            </div>
          </Link>
          <Link to="/app/reports">
            <div className="card-hover p-5 flex items-center gap-4">
              <div className="w-10 h-10 bg-emerald-100 rounded-xl flex items-center justify-center">
                <ShieldCheck size={20} className="text-emerald-600" />
              </div>
              <div>
                <p className="font-semibold text-slate-800">Generate Report</p>
                <p className="text-sm text-slate-500">EU AI Act, NYC LL144, EEOC, or Model Card PDF</p>
              </div>
              <ArrowRight size={16} className="text-slate-400 ml-auto" />
            </div>
          </Link>
        </div>
      </div>
    </div>
  )
}
