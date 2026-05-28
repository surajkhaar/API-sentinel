import React, { useEffect, useMemo, useState } from 'react'
import { ArrowUpRight, AlertTriangle, CheckCircle2, Gauge, Server } from 'lucide-react'
import { Area, AreaChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'
import { CardSkeleton } from '../components/Skeletons'

const fallbackMetrics = [
  { label: 'Total APIs', value: '0', delta: 'No endpoints added yet', icon: Server },
  { label: 'Active APIs', value: '0', delta: 'Monitoring paused', icon: CheckCircle2 },
  { label: 'Failed APIs', value: '0', delta: 'No incidents recorded', icon: AlertTriangle },
  { label: 'Avg latency', value: '0 ms', delta: 'Waiting for checks', icon: Gauge },
]

export default function Dashboard() {
  const { user } = useAuth()
  const [summary, setSummary] = useState(null)
  const [trendData, setTrendData] = useState({ labels: [], response_times: [], failures: [], uptime: [] })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [timeRange, setTimeRange] = useState(14)

  useEffect(() => {
    let mounted = true

    const loadDashboard = async () => {
      try {
        setError('')
        const [summaryResponse, trendsResponse] = await Promise.all([
          api.get('/analytics/summary'),
          api.get('/analytics/trends', { params: { days: timeRange } }),
        ])

        if (!mounted) return

        setSummary(summaryResponse.data)
        setTrendData(trendsResponse.data || { labels: [], response_times: [], failures: [], uptime: [] })
      } catch (dashboardError) {
        if (!mounted) return
        setError(dashboardError?.response?.data?.detail || 'Unable to load dashboard metrics.')
      } finally {
        if (mounted) {
          setLoading(false)
        }
      }
    }

    loadDashboard()
    const interval = window.setInterval(loadDashboard, 30000)
    return () => {
      mounted = false
      window.clearInterval(interval)
    }
  }, [timeRange])

  const metrics = summary
    ? [
        { label: 'Total APIs', value: String(summary.total_monitored_apis), delta: 'Monitored endpoints', icon: Server },
        { label: 'Active APIs', value: String(summary.active_apis), delta: 'Currently enabled', icon: CheckCircle2 },
        { label: 'Failed APIs', value: String(summary.failed_apis), delta: 'Last-check failures', icon: AlertTriangle },
        { label: 'Avg latency', value: `${summary.average_response_time} ms`, delta: `${summary.uptime_percentage}% uptime`, icon: Gauge },
      ]
    : fallbackMetrics

  const chartData = useMemo(
    () =>
      trendData.labels.map((label, index) => ({
        label,
        responseTime: trendData.response_times[index] || 0,
        failures: trendData.failures[index] || 0,
        uptime: trendData.uptime[index] || 0,
      })),
    [trendData],
  )

  return (
    <div className="space-y-6">
      <section className="overflow-hidden rounded-3xl border border-white/10 bg-white/5 p-6 shadow-lg shadow-cyan-950/10 backdrop-blur-xl">
        <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <div className="text-xs uppercase tracking-[0.3em] text-cyan-300/80">Welcome back</div>
            <h2 className="mt-2 text-3xl font-semibold text-white">{user?.full_name || user?.username || 'Operator'}, your API estate is online.</h2>
            <p className="mt-2 max-w-2xl text-sm text-slate-300">
              Monitor uptime, catch failures early, and keep latency under control from one place.
            </p>
          </div>
          <div className="rounded-2xl border border-cyan-400/20 bg-cyan-400/10 px-4 py-3 text-sm text-cyan-100">
            <div className="font-medium">System status: {summary?.failed_apis > 0 ? 'attention needed' : 'healthy'}</div>
            <div className="text-cyan-100/80">{summary ? `${summary.uptime_percentage}% uptime across monitored APIs` : 'Loading analytics...'}</div>
          </div>
        </div>
      </section>

      {error ? <div className="rounded-2xl border border-rose-500/20 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div> : null}

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {loading
          ? Array.from({ length: 4 }).map((_, index) => <CardSkeleton key={index} />)
          : metrics.map((metric) => {
              const Icon = metric.icon
              return (
                <article key={metric.label} className="rounded-3xl border border-white/10 bg-slate-900/70 p-5 backdrop-blur transition hover:-translate-y-0.5 hover:border-white/20">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="text-sm text-slate-400">{metric.label}</p>
                      <div className="mt-2 text-3xl font-semibold text-white">{metric.value}</div>
                    </div>
                    <div className="grid h-11 w-11 place-items-center rounded-2xl bg-white/5 text-cyan-300 ring-1 ring-white/10">
                      <Icon className="h-5 w-5" />
                    </div>
                  </div>
                  <div className="mt-4 flex items-center gap-2 text-sm text-slate-400">
                    <ArrowUpRight className="h-4 w-4 text-emerald-400" />
                    {metric.delta}
                  </div>
                </article>
              )
            })}
      </section>

      <section className="grid gap-4 xl:grid-cols-[1.35fr_0.95fr]">
        <div className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl">
          <div className="flex items-center justify-between gap-4">
            <div>
              <h3 className="text-lg font-semibold text-white">Monitoring trends</h3>
              <p className="text-sm text-slate-400">Response time, uptime, and failures across the selected window.</p>
            </div>
            <label className="rounded-2xl border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-300 ring-1 ring-white/10">
              <select value={timeRange} onChange={(event) => setTimeRange(Number(event.target.value))} className="bg-transparent outline-none">
                <option value={7}>7d</option>
                <option value={14}>14d</option>
                <option value={30}>30d</option>
              </select>
            </label>
          </div>

          <div className="mt-6 h-72 rounded-3xl border border-dashed border-white/10 bg-slate-950/40 p-4">
            {chartData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData}>
                  <defs>
                    <linearGradient id="responseGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#22d3ee" stopOpacity={0.45} />
                      <stop offset="95%" stopColor="#22d3ee" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" />
                  <XAxis dataKey="label" stroke="#94a3b8" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                  <YAxis stroke="#94a3b8" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                  <Tooltip contentStyle={{ background: '#020617', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 16 }} />
                  <Area type="monotone" dataKey="responseTime" stroke="#22d3ee" fill="url(#responseGradient)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="grid h-full place-items-center text-sm text-slate-500">No monitoring logs yet</div>
            )}
          </div>
        </div>

        <div className="space-y-4">
          <div className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl">
            <h3 className="text-lg font-semibold text-white">Quick health summary</h3>
            <div className="mt-6 space-y-4 text-sm text-slate-300">
              <div className="flex items-center justify-between rounded-2xl bg-white/5 px-4 py-3 ring-1 ring-white/10">
                <span>Uptime</span>
                <span className="font-medium text-emerald-300">{summary ? `${summary.uptime_percentage}%` : '—'}</span>
              </div>
              <div className="flex items-center justify-between rounded-2xl bg-white/5 px-4 py-3 ring-1 ring-white/10">
                <span>Checks recorded</span>
                <span className="font-medium text-white">{chartData.length}</span>
              </div>
              <div className="flex items-center justify-between rounded-2xl bg-white/5 px-4 py-3 ring-1 ring-white/10">
                <span>Open alerts</span>
                <span className="font-medium text-amber-300">{summary?.failed_apis || 0}</span>
              </div>
            </div>
          </div>

          <div className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl">
            <div className="mb-2 flex items-center justify-between text-sm text-slate-400">
              <span>Failure trend</span>
              <span>{chartData.reduce((total, point) => total + point.failures, 0)}</span>
            </div>
            <div className="h-36">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <XAxis dataKey="label" hide />
                  <YAxis hide />
                  <Tooltip contentStyle={{ background: '#020617', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 16 }} />
                  <Line type="monotone" dataKey="failures" stroke="#fb7185" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
