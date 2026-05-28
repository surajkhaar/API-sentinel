import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Sparkles } from 'lucide-react'
import FormField from '../components/FormField'
import { useAuth } from '../context/AuthContext'

const initialState = {
  username: '',
  full_name: '',
  email: '',
  password: '',
}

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

export default function Register() {
  const navigate = useNavigate()
  const { register } = useAuth()
  const [form, setForm] = useState(initialState)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const submit = async (event) => {
    event.preventDefault()
    setError('')
    setSuccess('')

    if (!form.username.trim() || !form.email.trim() || !form.password.trim()) {
      setError('Username, email, and password are required.')
      return
    }

    if (form.password.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }

    setLoading(true)
    try {
      await register(form)
      setSuccess('Account created. Redirecting to dashboard...')
      navigate('/dashboard', { replace: true })
    } catch (registerError) {
      setError(getErrorMessage(registerError, 'Unable to create account.'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 grid place-items-center px-4">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,rgba(16,185,129,0.14),transparent_28%),radial-gradient(circle_at_bottom_right,rgba(14,165,233,0.12),transparent_30%)]" />
      <div className="relative w-full max-w-md rounded-3xl border border-white/10 bg-white/5 p-8 shadow-2xl shadow-emerald-950/20 backdrop-blur-xl">
        <div className="mb-8 flex items-center gap-3">
          <div className="grid h-12 w-12 place-items-center rounded-2xl bg-emerald-500/15 ring-1 ring-emerald-400/20 text-emerald-300">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm uppercase tracking-[0.26em] text-slate-400">API Sentinel</div>
            <h1 className="text-2xl font-semibold text-white">Create account</h1>
          </div>
        </div>

        {error ? <div className="mb-4 rounded-2xl border border-rose-500/20 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div> : null}
        {success ? <div className="mb-4 rounded-2xl border border-emerald-500/20 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-200">{success}</div> : null}

        <form className="space-y-4" onSubmit={submit}>
          <FormField
            label="Username"
            placeholder="sentinelops"
            value={form.username}
            onChange={(event) => setForm((current) => ({ ...current, username: event.target.value }))}
          />
          <FormField
            label="Full name"
            placeholder="Avery Chen"
            value={form.full_name}
            onChange={(event) => setForm((current) => ({ ...current, full_name: event.target.value }))}
          />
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
            placeholder="At least 8 characters"
            value={form.password}
            onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))}
          />

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-2xl bg-emerald-400 px-4 py-3 font-medium text-slate-950 transition hover:bg-emerald-300 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? 'Creating account...' : 'Create account'}
          </button>
        </form>

        <div className="mt-6 text-sm text-slate-400">
          Already have an account? <Link to="/login" className="text-cyan-300 hover:text-cyan-200">Sign in</Link>
        </div>
      </div>
    </div>
  )
}
