import React, { useEffect, useMemo, useState } from 'react'
import { ArrowDownAZ, ArrowUpZA, Edit3, Filter, Plus, Power, RefreshCcw, Search, Trash2 } from 'lucide-react'
import api from '../api/client'
import Badge from '../components/Badge'
import Modal from '../components/Modal'
import FormField from '../components/FormField'
import { TableSkeleton } from '../components/Skeletons'

const emptyForm = {
  name: '',
  url: '',
  request_method: 'GET',
  expected_status_code: 200,
  monitoring_interval: 60,
  is_active: true,
}

export default function ApiManagement() {
  const [apis, setApis] = useState([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [editingApi, setEditingApi] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [activeFilter, setActiveFilter] = useState('all')
  const [sortBy, setSortBy] = useState('created_at')
  const [sortOrder, setSortOrder] = useState('desc')

  const loadApis = async () => {
    try {
      setLoading(true)
      setError('')
      const response = await api.get('/apis', {
        params: {
          search: search || undefined,
          status: statusFilter === 'all' ? undefined : statusFilter,
          is_active: activeFilter === 'all' ? undefined : activeFilter === 'true',
          sort_by: sortBy,
          sort_order: sortOrder,
        },
      })
      setApis(response.data || [])
    } catch (requestError) {
      setError(requestError?.response?.data?.detail || 'Unable to load monitored APIs.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    const handle = window.setTimeout(() => {
      loadApis()
    }, 250)

    return () => window.clearTimeout(handle)
  }, [search, statusFilter, activeFilter, sortBy, sortOrder])

  const openCreateModal = () => {
    setEditingApi(null)
    setForm(emptyForm)
    setIsModalOpen(true)
  }

  const openEditModal = (apiItem) => {
    setEditingApi(apiItem)
    setForm({
      name: apiItem.name,
      url: apiItem.url,
      request_method: apiItem.request_method,
      expected_status_code: apiItem.expected_status_code ?? 200,
      monitoring_interval: apiItem.monitoring_interval,
      is_active: apiItem.is_active,
    })
    setIsModalOpen(true)
  }

  const closeModal = () => {
    setIsModalOpen(false)
    setEditingApi(null)
    setForm(emptyForm)
  }

  const submitForm = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    setSuccess('')

    const payload = {
      ...form,
      monitoring_interval: Number(form.monitoring_interval),
      expected_status_code: Number(form.expected_status_code),
      request_method: form.request_method.toUpperCase(),
    }

    try {
      if (editingApi) {
        const response = await api.put(`/apis/${editingApi.id}`, payload)
        setApis((current) => current.map((item) => (item.id === editingApi.id ? response.data : item)))
        setSuccess('API endpoint updated successfully.')
      } else {
        await api.post('/apis', payload)
        setSuccess('API endpoint added successfully.')
        closeModal()
        await loadApis()
        return
      }
      closeModal()
    } catch (requestError) {
      setError(requestError?.response?.data?.detail || 'Unable to save API endpoint.')
    } finally {
      setSaving(false)
    }
  }

  const toggleApi = async (apiItem) => {
    try {
      const response = await api.patch(`/apis/${apiItem.id}/toggle`)
      setApis((current) => current.map((item) => (item.id === apiItem.id ? response.data : item)))
    } catch (requestError) {
      setError(requestError?.response?.data?.detail || 'Unable to toggle monitoring state.')
    }
  }

  const deleteApi = async (apiItem) => {
    if (!window.confirm(`Delete ${apiItem.name}?`)) {
      return
    }

    try {
      await api.delete(`/apis/${apiItem.id}`)
      setApis((current) => current.filter((item) => item.id !== apiItem.id))
      setSuccess('API endpoint deleted.')
    } catch (requestError) {
      setError(requestError?.response?.data?.detail || 'Unable to delete API endpoint.')
    }
  }

  const metrics = useMemo(() => {
    const total = apis.length
    const active = apis.filter((item) => item.is_active).length
    const failed = apis.filter((item) => item.latest_success === false).length
    const avgResponse = apis.length
      ? Math.round(apis.reduce((sum, item) => sum + Number(item.latest_response_time || 0), 0) / apis.length)
      : 0

    return [
      { label: 'Total APIs', value: total },
      { label: 'Active APIs', value: active },
      { label: 'Failed APIs', value: failed },
      { label: 'Average response', value: `${avgResponse} ms` },
    ]
  }, [apis])

  const statusButtons = ['all', 'healthy', 'warning', 'critical', 'inactive']

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl">
        <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
          <div>
            <h2 className="text-2xl font-semibold text-white">API Management</h2>
            <p className="mt-2 text-sm text-slate-400">Add, edit, and monitor endpoints from a single workspace.</p>
          </div>
          <button
            onClick={openCreateModal}
            className="inline-flex items-center gap-2 rounded-2xl bg-cyan-400 px-4 py-3 text-sm font-medium text-slate-950 transition hover:bg-cyan-300"
          >
            <Plus className="h-4 w-4" />
            Add API
          </button>
        </div>
      </section>

      {error ? <div className="rounded-2xl border border-rose-500/20 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div> : null}
      {success ? <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-200">{success}</div> : null}

      <section className="rounded-3xl border border-white/10 bg-slate-900/70 p-4">
        <div className="grid gap-3 xl:grid-cols-[1.2fr_repeat(4,minmax(0,1fr))]">
          <label className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 px-4 py-3 xl:col-span-1">
            <Search className="h-4 w-4 text-slate-400" />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search by name or URL"
              className="w-full bg-transparent text-sm text-slate-100 outline-none placeholder:text-slate-500"
            />
          </label>

          <label className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
            <div className="mb-2 flex items-center gap-2 text-xs uppercase tracking-[0.25em] text-slate-400"><Filter className="h-3.5 w-3.5" /> Health</div>
            <select value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)} className="w-full bg-transparent text-sm text-white outline-none">
              {statusButtons.map((status) => <option key={status} value={status}>{status === 'all' ? 'All states' : status}</option>)}
            </select>
          </label>

          <label className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
            <div className="mb-2 text-xs uppercase tracking-[0.25em] text-slate-400">Active</div>
            <select value={activeFilter} onChange={(event) => setActiveFilter(event.target.value)} className="w-full bg-transparent text-sm text-white outline-none">
              <option value="all">All</option>
              <option value="true">Active only</option>
              <option value="false">Inactive only</option>
            </select>
          </label>

          <label className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
            <div className="mb-2 flex items-center gap-2 text-xs uppercase tracking-[0.25em] text-slate-400">Sort by</div>
            <select value={sortBy} onChange={(event) => setSortBy(event.target.value)} className="w-full bg-transparent text-sm text-white outline-none">
              <option value="created_at">Newest</option>
              <option value="response_time">Response time</option>
              <option value="failures">Failures</option>
              <option value="status">Status</option>
            </select>
          </label>

          <button
            onClick={() => setSortOrder((current) => (current === 'asc' ? 'desc' : 'asc'))}
            className="flex items-center justify-center gap-2 rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-200 transition hover:bg-white/10"
          >
            {sortOrder === 'asc' ? <ArrowUpZA className="h-4 w-4" /> : <ArrowDownAZ className="h-4 w-4" />}
            {sortOrder === 'asc' ? 'Ascending' : 'Descending'}
          </button>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => (
          <article key={metric.label} className="rounded-3xl border border-white/10 bg-slate-900/70 p-5 transition hover:-translate-y-0.5 hover:border-white/20">
            <div className="text-sm text-slate-400">{metric.label}</div>
            <div className="mt-2 text-3xl font-semibold text-white">{metric.value}</div>
          </article>
        ))}
      </section>

      {loading ? (
        <TableSkeleton rows={5} cols={6} />
      ) : (
        <section className="overflow-hidden rounded-3xl border border-white/10 bg-slate-900/70">
          <div className="grid grid-cols-6 gap-4 border-b border-white/10 px-6 py-4 text-xs uppercase tracking-[0.25em] text-slate-400">
            <div>API Name</div>
            <div>URL</div>
            <div>Status</div>
            <div>Response</div>
            <div>Interval</div>
            <div>Actions</div>
          </div>

          {apis.length ? (
            <div className="divide-y divide-white/10">
              {apis.map((apiItem) => (
                <div key={apiItem.id} className="grid grid-cols-6 gap-4 px-6 py-4 text-sm text-slate-200">
                  <div>
                    <div className="font-medium text-white">{apiItem.name}</div>
                    <div className="mt-1 text-xs uppercase tracking-[0.25em] text-slate-500">{apiItem.request_method}</div>
                  </div>
                  <div className="truncate text-slate-300">{apiItem.url}</div>
                  <div className="flex items-center gap-2">
                    <Badge tone={apiItem.is_active ? 'success' : 'neutral'}>{apiItem.is_active ? 'Active' : 'Inactive'}</Badge>
                    <Badge tone={apiItem.health_state === 'critical' ? 'danger' : apiItem.health_state === 'warning' ? 'warning' : apiItem.health_state === 'healthy' ? 'success' : 'neutral'}>
                      {(apiItem.health_state || 'pending').replace('_', ' ')}
                    </Badge>
                  </div>
                  <div>{apiItem.latest_response_time ? `${apiItem.latest_response_time} ms` : '—'}</div>
                  <div>{apiItem.monitoring_interval}s</div>
                  <div className="flex flex-wrap gap-2">
                    <button onClick={() => openEditModal(apiItem)} className="rounded-xl border border-white/10 bg-white/5 p-2 text-slate-300 transition hover:bg-white/10">
                      <Edit3 className="h-4 w-4" />
                    </button>
                    <button onClick={() => toggleApi(apiItem)} className="rounded-xl border border-white/10 bg-white/5 p-2 text-slate-300 transition hover:bg-white/10">
                      <Power className="h-4 w-4" />
                    </button>
                    <button onClick={() => deleteApi(apiItem)} className="rounded-xl border border-white/10 bg-white/5 p-2 text-rose-300 transition hover:bg-rose-500/10">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="px-6 py-16 text-center text-slate-400">
              No APIs yet. Add one to start monitoring.
            </div>
          )}
        </section>
      )}

      <Modal open={isModalOpen} title={editingApi ? 'Edit API Endpoint' : 'Add API Endpoint'} onClose={closeModal} size="lg">
        <form className="space-y-4" onSubmit={submitForm}>
          <div className="grid gap-4 md:grid-cols-2">
            <FormField label="API Name" value={form.name} onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))} placeholder="Billing API" />
            <FormField label="Endpoint URL" type="url" value={form.url} onChange={(event) => setForm((current) => ({ ...current, url: event.target.value }))} placeholder="https://api.example.com/health" />
            <FormField
              label="Expected Status Code"
              type="number"
              min="100"
              max="599"
              step="1"
              value={form.expected_status_code}
              onChange={(event) => setForm((current) => ({ ...current, expected_status_code: event.target.value }))}
              placeholder="200"
            />
            <label className="block">
              <div className="mb-2 text-sm font-medium text-slate-200">Request Method</div>
              <select
                value={form.request_method}
                onChange={(event) => setForm((current) => ({ ...current, request_method: event.target.value }))}
                className="w-full rounded-2xl border border-white/10 bg-slate-900/80 px-4 py-3 text-slate-100 outline-none focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/20"
              >
                {['GET', 'POST', 'PUT', 'PATCH', 'DELETE'].map((method) => <option key={method} value={method}>{method}</option>)}
              </select>
            </label>
            <FormField
              label="Monitoring Interval (seconds)"
              type="number"
              min="10"
              step="5"
              value={form.monitoring_interval}
              onChange={(event) => setForm((current) => ({ ...current, monitoring_interval: event.target.value }))}
            />
          </div>

          <label className="flex items-center justify-between rounded-2xl border border-white/10 bg-white/5 px-4 py-3">
            <div>
              <div className="text-sm font-medium text-white">Enable monitoring</div>
              <div className="text-xs text-slate-400">Toggle active checks for this endpoint.</div>
            </div>
            <input
              type="checkbox"
              checked={form.is_active}
              onChange={(event) => setForm((current) => ({ ...current, is_active: event.target.checked }))}
              className="h-5 w-5 rounded border-white/20 bg-slate-900 text-cyan-400"
            />
          </label>

          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={closeModal} className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-200 transition hover:bg-white/10">
              Cancel
            </button>
            <button disabled={saving} type="submit" className="inline-flex items-center gap-2 rounded-2xl bg-cyan-400 px-4 py-3 text-sm font-medium text-slate-950 transition hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-60">
              <RefreshCcw className="h-4 w-4" />
              {saving ? 'Saving...' : editingApi ? 'Update API' : 'Add API'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
