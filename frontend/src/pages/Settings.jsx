import React from 'react'
import { useAuth } from '../context/AuthContext'

export default function Settings() {
  const { user, logout } = useAuth()

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl">
        <h2 className="text-2xl font-semibold text-white">Profile & Settings</h2>
        <p className="mt-2 text-sm text-slate-400">Manage account preferences, notifications, and session state.</p>
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
          <div className="text-sm uppercase tracking-[0.25em] text-slate-400">Profile</div>
          <div className="mt-4 space-y-2 text-sm text-slate-300">
            <div><span className="text-slate-500">Username:</span> {user?.username || '—'}</div>
            <div><span className="text-slate-500">Email:</span> {user?.email || '—'}</div>
          </div>
          <button onClick={logout} className="mt-6 rounded-2xl bg-white/10 px-4 py-3 text-sm text-white transition hover:bg-white/15">Logout</button>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 space-y-4">
          <div>
            <div className="text-sm uppercase tracking-[0.25em] text-slate-400">Notifications</div>
            <p className="mt-2 text-sm text-slate-300">Placeholder for email and Slack alert preferences.</p>
          </div>
          <div className="rounded-2xl border border-dashed border-white/10 bg-white/5 p-4 text-sm text-slate-400">Theme preference placeholder</div>
        </div>
      </section>
    </div>
  )
}
