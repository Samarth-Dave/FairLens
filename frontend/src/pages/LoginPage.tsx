import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { Button } from '../components/ui/Button'
import { Alert } from '../components/ui/Alert'
import { ShieldCheck } from 'lucide-react'

export default function LoginPage() {
  const { user, signInWithGoogle, signInWithEmail, signUpWithEmail, loading } = useAuth()
  const navigate = useNavigate()
  const [mode, setMode] = useState<'login' | 'signup'>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  if (user) return <Navigate to="/app/dashboard" replace />

  const handleGoogle = async () => {
    try {
      setError(null)
      setSubmitting(true)
      await signInWithGoogle()
      navigate('/app/dashboard')
    } catch (e: any) {
      setError(e.message || 'Google sign-in failed')
    } finally {
      setSubmitting(false)
    }
  }

  const handleEmail = async () => {
    try {
      setError(null)
      setSubmitting(true)
      if (mode === 'login') await signInWithEmail(email, password)
      else await signUpWithEmail(email, password)
      navigate('/app/dashboard')
    } catch (e: any) {
      setError(e.message || 'Authentication failed')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="w-14 h-14 bg-gradient-to-br from-indigo-500 to-violet-500 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-xl shadow-indigo-500/40">
            <ShieldCheck size={28} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white">Welcome to FairLens</h1>
          <p className="text-indigo-200/60 text-sm mt-1">AI Bias Detection & Audit Platform</p>
        </div>

        {/* Card */}
        <div className="bg-white rounded-2xl shadow-2xl p-8">
          <div className="flex gap-1 mb-6 bg-slate-100 p-1 rounded-xl">
            <button
              className={`flex-1 text-sm py-2 rounded-lg font-medium transition-colors ${mode === 'login' ? 'bg-white shadow-sm text-slate-900' : 'text-slate-500'}`}
              onClick={() => { setMode('login'); setError(null) }}
            >
              Sign In
            </button>
            <button
              className={`flex-1 text-sm py-2 rounded-lg font-medium transition-colors ${mode === 'signup' ? 'bg-white shadow-sm text-slate-900' : 'text-slate-500'}`}
              onClick={() => { setMode('signup'); setError(null) }}
            >
              Sign Up
            </button>
          </div>

          {error && <Alert variant="error" className="mb-4">{error}</Alert>}

          <div className="space-y-3 mb-4">
            <div>
              <label className="label" htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                className="input"
                placeholder="you@example.com"
                value={email}
                onChange={e => setEmail(e.target.value)}
              />
            </div>
            <div>
              <label className="label" htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                className="input"
                placeholder="••••••••"
                value={password}
                onChange={e => setPassword(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleEmail()}
              />
            </div>
          </div>

          <Button
            onClick={handleEmail}
            loading={submitting}
            className="w-full justify-center"
            id="email-auth-btn"
          >
            {mode === 'login' ? 'Sign In' : 'Create Account'}
          </Button>

          <div className="relative my-5">
            <div className="absolute inset-0 flex items-center"><div className="w-full border-t border-slate-200" /></div>
            <div className="relative flex justify-center"><span className="bg-white px-3 text-xs text-slate-400">or continue with</span></div>
          </div>

          <button
            onClick={handleGoogle}
            disabled={submitting}
            id="google-sign-in-btn"
            className="w-full flex items-center justify-center gap-3 py-2.5 px-4 border border-slate-300 rounded-xl text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors disabled:opacity-50"
          >
            <svg className="w-5 h-5" viewBox="0 0 24 24">
              <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
              <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
              <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
              <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
            </svg>
            Continue with Google
          </button>
        </div>

        <p className="text-center text-xs text-indigo-200/40 mt-6">
          By continuing, you agree to FairLens Terms of Service and Privacy Policy.
        </p>
      </div>
    </div>
  )
}
