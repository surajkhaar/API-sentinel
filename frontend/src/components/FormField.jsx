import React from 'react'

export default function FormField({ label, error, className = '', ...props }) {
  return (
    <label className={`block ${className}`}>
      <div className="mb-2 text-sm font-medium text-slate-200">{label}</div>
      <input
        {...props}
        className={`w-full rounded-2xl border border-white/10 bg-slate-900/80 px-4 py-3 text-slate-100 outline-none transition placeholder:text-slate-500 focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/20 ${props.disabled ? 'opacity-60' : ''}`}
      />
      {error ? <div className="mt-2 text-xs text-rose-400">{error}</div> : null}
    </label>
  )
}
