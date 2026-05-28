import React from 'react'

export function CardSkeleton() {
  return <div className="h-28 animate-pulse rounded-3xl border border-white/10 bg-white/5" />
}

export function TableSkeleton({ rows = 4, cols = 5 }) {
  return (
    <div className="overflow-hidden rounded-3xl border border-white/10 bg-slate-900/70">
      <div className="grid gap-4 border-b border-white/10 px-6 py-4" style={{ gridTemplateColumns: `repeat(${cols}, minmax(0, 1fr))` }}>
        {Array.from({ length: cols }).map((_, index) => <div key={index} className="h-4 animate-pulse rounded bg-white/10" />)}
      </div>
      <div className="space-y-4 px-6 py-5">
        {Array.from({ length: rows }).map((_, rowIndex) => (
          <div key={rowIndex} className="grid gap-4" style={{ gridTemplateColumns: `repeat(${cols}, minmax(0, 1fr))` }}>
            {Array.from({ length: cols }).map((_, colIndex) => <div key={colIndex} className="h-4 animate-pulse rounded bg-white/5" />)}
          </div>
        ))}
      </div>
    </div>
  )
}
