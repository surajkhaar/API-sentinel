import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ShieldAlert } from 'lucide-react'
import FormField from '../components/FormField'
import { useAuth } from '../context/AuthContext'

const initialState = { email: '', password: '' }

function getErrorMessage(error, fallback) {
  const detail = error?.response?.data?.detail

  if (typeof detail === 'string' && detail.trim()) {
    return detail
  }

  if (Array.isArray(detail) && detail.length) {
    return detail
      .map((item) => (typeof item?.msg === 'string' ? item.msg : 'Validation error'))
      .join('; ')
  }

  if (error?.message === 'Network Error') {
    return 'Cannot reach API server. Check backend URL or CORS settings.'
  }

  return fallback
}

export default function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [form, setForm] = useState(initialState)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async (event) => {
    event.preventDefault()
    setError('')

    if (!form.email.trim() || !form.password.trim()) {
      setError('Email and password are required.')
      return
    }

    setLoading(true)
    try {
      await login(form)
      navigate('/dashboard', { replace: true })
    } catch (loginError) {
      setError(getErrorMessage(loginError, 'Unable to sign in.'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 grid place-items-center px-4">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,rgba(34,211,238,0.16),transparent_28%),radial-gradient(circle_at_bottom_right,rgba(99,102,241,0.12),transparent_30%)]" />
      <div className="relative w-full max-w-md rounded-3xl border border-white/10 bg-white/5 p-8 shadow-2xl shadow-cyan-950/20 backdrop-blur-xl">
        <div className="mb-8 flex items-center gap-3">
          <div className="grid h-12 w-12 place-items-center rounded-2xl bg-cyan-500/15 ring-1 ring-cyan-400/20 text-cyan-300">
            <ShieldAlert className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm uppercase tracking-[0.26em] text-slate-400">API Sentinel</div>
            <h1 className="text-2xl font-semibold text-white">Sign in</h1>
          </div>
        </div>

        {error ? <div className="mb-4 rounded-2xl border border-rose-500/20 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div> : null}

        <form className="space-y-4" onSubmit={submit}>
          <FormField
            label="Email"
            type="email"
            placeholder="you@company.com"
            value={form.email}
            onChange={(event) => setForm((current) => ({ ...current, email: event.target.value }))}
          />
          <FormField
            label="Password"
            type="password"
            placeholder="••••••••"
            value={form.password}
            onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))}
          />

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-2xl bg-cyan-400 px-4 py-3 font-medium text-slate-950 transition hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? 'Signing in...' : 'Sign in'}
          </button>
        </form>

        <div className="mt-6 text-sm text-slate-400">
          No account yet? <Link to="/register" className="text-cyan-300 hover:text-cyan-200">Create one</Link>
        </div>
      </div>
    </div>
  )
}
