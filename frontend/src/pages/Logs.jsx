import React, { useEffect, useMemo, useState } from 'react'
import api from '../api/client'
import Badge from '../components/Badge'
import { TableSkeleton } from '../components/Skeletons'

export default function Logs() {
  const [logs, setLogs] = useState([])
  const [apis, setApis] = useState([])
  const [selectedApiId, setSelectedApiId] = useState('all')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadLogs = async () => {
    try {
      setError('')
      const [logsResponse, apisResponse] = await Promise.all([
        api.get('/monitoring/logs'),
        api.get('/apis'),
      ])
      setLogs(logsResponse.data || [])
      setApis(apisResponse.data || [])
    } catch (requestError) {
      setError(requestError?.response?.data?.detail || 'Unable to load monitoring logs.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadLogs()
    const interval = window.setInterval(loadLogs, 30000)

    return () => {
      window.clearInterval(interval)
    }
  }, [])

  const filteredLogs = useMemo(() => {
    if (selectedApiId === 'all') return logs
    return logs.filter((log) => String(log.api_id) === selectedApiId)
  }, [logs, selectedApiId])

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl">
        <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <h2 className="text-2xl font-semibold text-white">Monitoring Logs</h2>
            <p className="mt-2 text-sm text-slate-400">See request status, response times, and failures in one table.</p>
          </div>
          <label className="block min-w-52">
            <div className="mb-2 text-xs uppercase tracking-[0.25em] text-slate-400">Filter by API</div>
            <select
              value={selectedApiId}
              onChange={(event) => setSelectedApiId(event.target.value)}
              className="w-full rounded-2xl border border-white/10 bg-slate-900/80 px-4 py-3 text-slate-100 outline-none focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/20"
            >
              <option value="all">All APIs</option>
              {apis.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
            </select>
          </label>
        </div>
      </section>

      {error ? <div className="rounded-2xl border border-rose-500/20 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div> : null}

      {loading ? (
        <TableSkeleton rows={5} cols={5} />
      ) : (
        <section className="overflow-hidden rounded-3xl border border-white/10 bg-slate-900/70">
          <div className="grid grid-cols-5 gap-4 border-b border-white/10 px-6 py-4 text-xs uppercase tracking-[0.25em] text-slate-400">
            <div>Status</div>
            <div>Code</div>
            <div>Latency</div>
            <div>Timestamp</div>
            <div>Message</div>
          </div>

          {filteredLogs.length ? (
            <div className="divide-y divide-white/10">
              {filteredLogs.map((log) => (
                <div key={log.id} className="grid grid-cols-5 gap-4 px-6 py-4 text-sm text-slate-200">
                  <div>
                    <Badge tone={log.success ? 'success' : 'danger'}>{log.success ? 'Success' : 'Failed'}</Badge>
                  </div>
                  <div>{log.status_code ?? '—'}</div>
                  <div>{log.response_time ? `${log.response_time} ms` : '—'}</div>
                  <div className="text-slate-400">{new Date(log.checked_at).toLocaleString()}</div>
                  <div className="truncate text-slate-300">{log.error_message || 'No error message'}</div>
                </div>
              ))}
            </div>
          ) : (
            <div className="px-6 py-16 text-center text-slate-400">No logs yet. Monitoring data will appear here automatically.</div>
          )}
        </section>
      )}
    </div>
  )
}
