import React from 'react'

const toneClasses = {
  success: 'border-emerald-400/20 bg-emerald-400/10 text-emerald-200',
  danger: 'border-rose-400/20 bg-rose-400/10 text-rose-200',
  warning: 'border-amber-400/20 bg-amber-400/10 text-amber-200',
  neutral: 'border-white/10 bg-white/5 text-slate-200',
  info: 'border-cyan-400/20 bg-cyan-400/10 text-cyan-200',
}

export default function Badge({ children, tone = 'neutral' }) {
  return <span className={`inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-medium ${toneClasses[tone] || toneClasses.neutral}`}>{children}</span>
}
